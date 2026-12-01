/**
 * Illustrative Cashfree webhook boundary for Express + TypeScript.
 *
 * Install the current Cashfree Node SDK and Express in the host project.
 * Pin the SDK version and verify the method signature against that version.
 * Mount this router BEFORE any express.json() middleware.
 *
 * The persistence adapter is injected so the example does not pretend to know
 * Cynbit's (or any merchant's) event schema/database. Its implementation must
 * validate the exact event schema, deduplicate durably and enqueue processing.
 */

import express, { Request, Response, Router } from "express";
import { Cashfree, CFEnvironment } from "cashfree-pg";

export interface VerifiedWebhookStore {
  /**
   * Validate the verified event against the configured Cashfree event schema,
   * then persist it under a UNIQUE provider event/payment identity and enqueue
   * processing (ideally in the same transaction through an outbox).
   *
   * A duplicate must be treated as already accepted. Throw if durable storage
   * is unavailable so the route returns 503 and the provider can retry.
   */
  persistOnce(input: { event: unknown; rawBody: Buffer }): Promise<void>;
}

const clientId = process.env.CASHFREE_CLIENT_ID;
const clientSecret = process.env.CASHFREE_CLIENT_SECRET;

if (!clientId || !clientSecret) {
  throw new Error("Cashfree credentials must be configured server-side");
}

const environment =
  process.env.CASHFREE_ENV === "PRODUCTION"
    ? CFEnvironment.PRODUCTION
    : CFEnvironment.SANDBOX;

const cashfree = new Cashfree(environment, clientId, clientSecret);

export function buildCashfreeWebhookRouter(
  store: VerifiedWebhookStore,
): Router {
  const router = express.Router();

  router.post(
    "/",
    express.raw({ type: "application/json", limit: "256kb" }),
    async (req: Request, res: Response): Promise<void> => {
      if (!Buffer.isBuffer(req.body)) {
        res.status(400).send("Expected raw request body");
        return;
      }

      const signature = req.header("x-webhook-signature");
      const timestamp = req.header("x-webhook-timestamp");

      if (!signature || !timestamp) {
        res.status(400).send("Missing webhook signature headers");
        return;
      }

      const rawBody = req.body as Buffer;
      const rawBodyText = rawBody.toString("utf8");

      // Verify exactly the raw body received, before parsing JSON.
      try {
        cashfree.PGVerifyWebhookSignature(signature, rawBodyText, timestamp);
      } catch {
        res.status(401).send("Invalid webhook signature");
        return;
      }

      let event: unknown;
      try {
        event = JSON.parse(rawBodyText) as unknown;
      } catch {
        res.status(400).send("Invalid JSON payload");
        return;
      }

      try {
        await store.persistOnce({ event, rawBody });
      } catch {
        // Do not acknowledge the event until durable acceptance succeeds.
        res.status(503).send("Webhook temporarily unavailable");
        return;
      }

      // The event is durably accepted. A worker performs idempotent business
      // state transitions and provisioning outside this request handler.
      res.sendStatus(200);
    },
  );

  return router;
}

/**
 * Mounting example (supply your actual repository implementation):
 *
 * app.use(
 *   "/api/v1/webhooks/cashfree",
 *   buildCashfreeWebhookRouter(verifiedWebhookStore),
 * );
 * app.use(express.json({ limit: "64kb" }));
 */
