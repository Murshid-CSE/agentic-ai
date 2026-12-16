# Build a payment-risk decision service

## What you will build

A reviewer selects a synthetic payment, the server gathers evidence, and the interface shows an approval or a hold with reasons. An approval is an application decision and does not transfer funds. Start with one known vendor and one changed account, then add failure recovery. Write down the expected safety outcome before implementing each scenario.

## Architecture and code map

```text
React case selector → same-origin API → validated PaymentRequest
    → planner → synthetic verification tools → weighted signals → authorization gate
    → visitor-scoped investigation record → decision, evidence and trace
```

Read `verifyflow/frontend/src/App.jsx` for screen state and `services/api.js` for request/retry behavior. In `verifyflow/backend/app/main.py`, follow `POST /investigate` to the agent and persistence. `POST /investigate/raw` converts an unstructured request to the same structured path. Open `verifyflow/data/vendors.json` to see the source used by the demo tools, then trace the tool, planner and evaluator in `backend/app`.

## Build it in stages

1. Model the request and response with Pydantic. Include a request identifier, vendor, amount and payment destination. Keep validation at the API boundary so server behavior is independent of the form. Reject malformed values before looking up data.
2. Load vendor fixtures. Write small tools for identity, domain and payment destination checks. A tool result should say whether it succeeded and what evidence it observed. Missing evidence and a verified mismatch deserve separate statuses.
3. Implement a bounded investigation. Choose a check, run it, record evidence, reconsider the next step. Use a secondary trusted verification path when the primary tool is unavailable. If trustworthy proof is missing, hold for review. A time or step budget prevents indefinite loops.
4. Convert evidence to risk signals and apply the deterministic authorization gate. For example, a known vendor with a matching account can pass. An account changed without independent verification should go to review even if the email looks legitimate. Natural-language parsing produces draft fields. The policy consumes checked evidence and determines the decision.
5. Save the decision and display it. Show the conclusion at the top and expose the trace and evidence underneath so a reviewer can explain the outcome. Disable duplicate clicks while waiting and preserve a safe retry path for a lost response.
6. Add the benchmark dashboard after the decision path works. Store expected outcomes independently from the implementation and compare them with resulting actions, including how often legitimate requests are held and risky requests are approved.

## Persistence and retries

Local SQLite setup in `database/db.py` separates snapshots, payment requests, investigations, tool calls, evidence, risk signals and trace entries. A payment feeds an investigation, which owns the resulting tool calls and trace. Hosted PostgreSQL uses `portfolio_investigations` with visitor hash, request ID, payment JSONB, result JSONB, primary ID and creation time. Browser sessions keep history separate. Queries filter by visitor even when given an investigation ID.

For each user action, generate one idempotency key. Preserve it through retries. The server fingerprints the normalized input and holds a transaction-scoped advisory lock for the visitor/key while reading or inserting. Same key and same input returns the saved decision. Same key and different input fails with HTTP 409. Test by allowing the first POST to reach the server and dropping its response, then assert exactly one saved row after retry. Avoid recording raw credentials or real bank details in demos.

## Develop and deploy

Install Python and Node.js. From the repository root run `python verifyflow/run_demo.py` (or use `start_demo.bat` on Windows). The client runs at port 5173 and FastAPI at 8000 with interactive API docs at `/docs`. Run Python tests from `verifyflow` with the launcher-created virtual environment and `python -m pytest -q backend/tests`. In `verifyflow/frontend`, use `npm ci`, `npm run lint`, and `npm run build`.

On Vercel the root configuration builds the Vite UI with `VITE_HOSTED_API=true`. Rewrites forward `/api/*` to `api/index.py`. Provision the hosted table in PostgreSQL before switching traffic and store the scoped connection as `VERIFYFLOW_DATABASE_URL` in deployment secrets. Keep a restorable backup and verify it on an isolated database. Build and test a preview before merging. The free UptimeRobot monitor checks the page every five minutes. Exercise the decision endpoint with synthetic inputs to verify backend behavior separately.

## Test, troubleshoot and improve

| Symptom | First check |
|---|---|
| Page loads but decision fails | Inspect the POST status and Vercel function logs. Confirm the rewrite and database connectivity. |
| Retry creates a duplicate | Compare the outgoing keys, fingerprints and transaction boundaries. |
| Old results appear in another session | Check how the visitor is issued and how case queries filter by owner. |
| A risky case is approved | Follow the evidence and rule order before adjusting scoring. Add an independent fixture that captures the missed risk. |

Run tool, policy, persistence and endpoint tests for each new feature, then the browser check in this folder. Try adding a missing-invoice signal in a local branch. Write the fixture and expected outcome first, expose it as evidence, add the policy change, then check that routine payments still pass. Learn to evaluate policy outcomes with a confusion matrix rather than treating the benchmark as evidence of real-world fraud accuracy.

## Live verification

On 16 December 2026, after at least 15 minutes without visits from the test session, the public browser received APPROVE for the routine invoice and HUMAN_REVIEW for changed bank details. Dropping the first response caused a retry with the original key. Both bodies matched, the session recorded one row for the retried investigation, and reusing the key with changed input returned 409.
