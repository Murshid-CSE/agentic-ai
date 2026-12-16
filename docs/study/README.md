# VerifyFlow engineering stack

[Start the step-by-step build guide](BUILD-GUIDE.md)

[Live payment demo](https://agentic-ai-two-zeta.vercel.app/) · [Source](https://github.com/Murshid-CSE/agentic-ai)

| Area | Implementation |
|---|---|
| Languages and UI | Python, JavaScript/JSX, SQL and CSS. React, Vite and Lucide React. |
| API and validation | FastAPI, Pydantic, Uvicorn for local serving, HTTPX for HTTP clients and tests. Natural-language extraction has a deterministic fallback and optional Ollama or OpenAI-compatible adapters. |
| Persistence | PostgreSQL on Neon in the hosted app, psycopg driver, SQLite for local persistence. |
| Decision procedure | A bounded observe-decide-act-evaluate loop chooses checks for vendor identity, domain and bank account. Weighted signals feed a deterministic authorization policy. Failure handling can request a secondary verification. |
| Retry semantics | A visitor-scoped idempotency key and a SHA-256 input fingerprint identify repeat requests. A PostgreSQL transaction-scoped advisory lock serializes competing writes for a key. An identical retry returns the saved result. A conflicting payload returns HTTP 409. |
| Testing and delivery | pytest, FastAPI TestClient, GitHub Actions, npm, Vite and Vercel. Playwright with Edge exercised the public workflow. |
| Evidence | 52/52 expected decisions on a controlled dataset, including zero false approvals on 22 critical cases. In the live lost-response test the retry produced one investigation. |

## Browser release check

This check submits two synthetic decisions on the live demo. Use Node.js, Microsoft Edge and Playwright. From the repository root run `npm install --no-save --package-lock=false playwright`, then `node docs/study/check-live.cjs`.
