"""Illustrative demo-request endpoint.

Run locally with:
    pip install -r requirements.txt
    uvicorn examples.lead_intake_api:app --reload

This example uses SQLite only to demonstrate an atomic lead + outbox write.
It is not Cynbit production code and does not imply Cynbit uses SQLite.
For production, add an edge/application request-body limit, rate limiting,
retention controls, secrets/configuration management, and a durable outbox worker.
"""

from __future__ import annotations

import json
import os
import sqlite3
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, closing
from pathlib import Path
from typing import Annotated, Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict, EmailStr, Field


DATABASE_PATH = Path(os.getenv("DEMO_DATABASE_PATH", "./demo_leads.sqlite3"))


class DemoRequest(BaseModel):
    """Validated public input; never trust browser-side validation alone."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    product: Literal["studio", "tenantease", "revio"]
    fullName: Annotated[str, Field(min_length=2, max_length=100)]
    workEmail: EmailStr
    company: Annotated[str, Field(min_length=1, max_length=120)]
    message: Annotated[str, Field(min_length=1, max_length=2000)]


def connect() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH, timeout=5)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    with closing(connect()) as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS demo_leads (
                request_id TEXT PRIMARY KEY,
                product TEXT NOT NULL,
                full_name TEXT NOT NULL,
                work_email TEXT NOT NULL,
                company TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS outbox_events (
                event_id TEXT PRIMARY KEY,
                event_type TEXT NOT NULL,
                aggregate_id TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                processed_at TEXT
            );
            """
        )
        db.commit()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    initialize_database()
    yield


app = FastAPI(
    title="Example Demo Request API",
    version="1.0.0",
    lifespan=lifespan,
)


@app.post("/api/v1/demo-requests", status_code=status.HTTP_202_ACCEPTED)
def create_demo_request(payload: DemoRequest) -> dict[str, str]:
    """Persist the lead and notification event in one SQLite transaction."""

    request_id = uuid4().hex
    event_id = uuid4().hex

    try:
        with closing(connect()) as db:
            # The lead and outbox row commit together. A worker can deliver the
            # notification later and mark the outbox row processed.
            with db:
                db.execute(
                    """
                    INSERT INTO demo_leads (
                        request_id, product, full_name, work_email, company, message
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        request_id,
                        payload.product,
                        payload.fullName,
                        str(payload.workEmail),
                        payload.company,
                        payload.message,
                    ),
                )
                db.execute(
                    """
                    INSERT INTO outbox_events (
                        event_id, event_type, aggregate_id, payload_json
                    ) VALUES (?, ?, ?, ?)
                    """,
                    (
                        event_id,
                        "demo_request.created",
                        request_id,
                        json.dumps({"requestId": request_id}),
                    ),
                )
    except sqlite3.Error as exc:
        # Do not return SQL details or submitted form fields to the client.
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The request could not be accepted right now.",
        ) from exc

    return {"requestId": request_id, "status": "accepted"}
