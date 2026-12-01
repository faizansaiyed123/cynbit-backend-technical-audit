# Cynbit Backend Technical Audit

A passive, evidence-led backend assessment of Cynbit's publicly accessible website and advertised product workflows, prepared for the Backend Developer Intern technical assessment.

The report separates directly observed public-page and candidate-supplied browser evidence from published product claims, conditional risks, recommendations, and controls that could not be verified without authorization.

## Deliverables

- [`report.md`](report.md) — backend technical audit, API/request evidence summary, categorized security and performance findings, recommended architecture, proposed API contract, implementation guidance, limitations, and references.
- [`examples/lead_intake_api.py`](examples/lead_intake_api.py) — illustrative FastAPI demo-request endpoint with server-side validation and an atomic lead/outbox write.
- [`examples/cashfree_webhook.ts`](examples/cashfree_webhook.ts) — illustrative Express/TypeScript Cashfree webhook boundary using the official SDK signature-verification method and raw request body.

## Evidence and safety boundaries

- The website review is limited to publicly accessible pages.
- Browser Network/DOM observations in the report are attributed to the candidate-supplied capture; they are not presented as independently reproduced requests.
- No login, form submission, payment attempt, fuzzing, exploitation, enumeration, load test, or access to private systems was performed.
- No private API, production database, authentication design, or deployed backend stack is claimed as discovered.
- The code samples are proposed patterns, not Cynbit production code. The FastAPI sample uses SQLite solely to remain runnable as a small local demonstration. The Cashfree sample delegates durable event validation, deduplication, and queuing to an adapter that must be implemented for the integrating application's schema.

## Run the FastAPI example locally

Use Python 3.10 or newer.

```bash
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
uvicorn examples.lead_intake_api:app --reload
```

Open <http://127.0.0.1:8000/docs> to inspect the proposed endpoint. The local SQLite database is created as `demo_leads.sqlite3` in the working directory. It is ignored by Git.

## Cashfree example integration note

The TypeScript file is an integration boundary, not a complete payment application. Mount its router before any general JSON body parser so that the exact raw request body is available for signature verification. Pin and test the Cashfree SDK version in the host application. Implement `VerifiedWebhookStore.persistOnce` with schema validation, a durable uniqueness constraint for the selected provider event/payment identity, and an outbox or equivalent durable queue handoff. Confirm the order/payment state server-side before provisioning access.
