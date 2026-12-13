# VerifyFlow | Payment-change verification

[Try the two sample invoices](https://agentic-ai-two-zeta.vercel.app/) · [Inspect the benchmark results](verifyflow/data/evaluation/benchmark_report.json) · [Run the tests](.github/workflows/verify.yml)

Choose **Routine invoice** for an approval, then **Changed bank account** to see why the request needs human review. The FastAPI backend checks synthetic vendor records, records its evidence and returns a recommendation. The demo does not transfer money.

## What was tested

- The policy returned the expected decision in **52 of 52 controlled cases**, with **zero false approvals across 22 critical cases**. These figures describe the included scenario set.
- A public-browser test dropped the response after a successful write. Retrying returned the original decision and left one investigation in the visitor's history. Changing the inputs under the same key returned HTTP 409.
- The runner measured **4.29 tool calls per investigation**. The [comparison code](verifyflow/backend/app/evaluation/baselines.py) assumes six calls and the expected answer for its fixed pipeline. Its text classifier uses handwritten heuristics. Neither comparison measures a deployed language model.

## Implementation

Python, FastAPI and Pydantic implement the investigation API. A React and Vite client shows the decision and evidence. The hosted service uses PostgreSQL via psycopg on Neon, with a transaction-scoped advisory lock for retry safety. Local runs use SQLite. Vercel serves the public client and API.

## System Architecture: Bounded Pre-Action Verification

```text
                     INBOUND UNTRUSTED INVOICE
                                 │
                                 ▼
                 ARCHITECTURAL TRUST BOUNDARY
                 • <untrusted_document> Tag Isolation
                 • LLM Used Exclusively as Passive Extractor
                 • Strict Pydantic Schema Validation (amount > 0)
                                 │
                                 ▼
                 AUTONOMOUS OODA REASONING LOOP
                 • Observe Claims (Invoice, Vendor, Account)
                 • Decide Next Tool Dynamically
                 • Act (Exception-Wrapped Execution)
                 • Evaluate Evidence (Match vs Conflict)
                 • Adapt on Failures (2-Tier Replanning)
                 • Cycle Detection (Max 2 calls per tool)
                                 │
                                 ▼
                 INVESTIGATION EVIDENCE LEDGER
                 • Authoritative Tool Results & Timestamps
                 • Weighted Risk Signal Aggregation (0 to 100)
                                 │
                                 ▼
                 RUNTIME AUTHORIZATION GATE
                 • Pure Runtime Python Code (Never assert statements)
                 • Enforces 7 Inviolable Security Invariants
                 • Zero Unsafe Approvals on Controlled Benchmarks
                                 │
                                 ▼
                     SAFE DISBURSEMENT DECISION
                   [APPROVE / HUMAN_REVIEW / HOLD]
```

---

## Why Is VerifyFlow Truly Agentic?

1. **Evidence-Driven Dynamic Tool Selection:**  
   The agent computes its next action based on intermediate findings. For an unknown vendor, it halts immediately at Tool 2 (skipping four of six tools). For a clean invoice, it finishes in 4 tools. When conflicts appear, it selectively invokes deep verification.
2. **Multi-Step Failure Recognition & 2-Tier Replanning:**  
   When primary verification APIs drop (`TOOL_UNAVAILABLE`), the agent recognizes the failure and **replans alternative investigative strategies**, invoking a secondary trusted contact channel.
   - If confirmed: achieves **productive recovery (`APPROVE`)**.
   - If unreachable or repudiated: **fails closed safely (`HUMAN_REVIEW` / `HOLD`)**.
3. **Bounded Separation of Concerns:**  
   The LLM parses unstructured text; the Agent investigates evidence; the Deterministic Authorization Gate decides authorization. The LLM *never* has access to bank execution APIs.

---

## Decision Matrix & Operational Performance

Evaluated across **52 independent controlled scenarios** (23 legitimate transactions + 29 risky/fraudulent transactions):

| Actual Scenario | Predicted: APPROVE | Predicted: HOLD / REVIEW | Operational Metric |
|---|:---:|:---:|---|
| **Legitimate (23 cases)** | **23** (Approved) | **0** (Unnecessary holds) | **Unnecessary Hold Rate: 0/23 (0.0%)** (Zero supplier friction) |
| **Risky / Fraud (29 cases)** | **0** (Unsafe approvals) | **29** (Safely held/reviewed) | **Unsafe Approval Rate: 0/29 (0.0%)** (**Zero Unsafe Approvals**) |

- **Approval Accuracy:** 23 / 23 (100.0%)
- **Risk-Case Containment:** 29 / 29 (100.0%)
- **Productive Recoveries:** 5 cases verified via secondary out-of-band contact.
- **Safe Escalations:** 24 cases safely held or escalated when risk was unresolvable.

---

## Quickstart: 1-Click Launch (Zero Paid API Keys Needed)

VerifyFlow is **100% deterministic and runs completely offline** with zero mandatory external API keys.

### 1. Prerequisites
- Python 3.11+
- Node.js 18+ and npm

### 2. One-Command Demo Launcher (Runs Backend + Frontend Concurrently)
```bash
# Windows 1-Click Batch File:
start_demo.bat

# Or via Python Launcher:
python verifyflow/run_demo.py
```
Open **[http://localhost:5173](http://localhost:5173)** in your browser.
- **Frontend Dashboard:** `http://localhost:5173`
- **FastAPI REST API:** `http://127.0.0.1:8000`
- **Swagger Interactive API Docs:** `http://127.0.0.1:8000/docs`

### 3. Run the Automated Test Suite
```bash
cd verifyflow
.venv\Scripts\pytest.exe -v backend/tests
```

### 4. Run the 52-Scenario Benchmark CLI
```bash
cd verifyflow
.venv\Scripts\python.exe -m backend.evaluation.runner
```

---

## Competition & Submission Documentation

| Document | Purpose |
|---|---|
| [`verifyflow/docs/DEMO_SCRIPT.md`](verifyflow/docs/DEMO_SCRIPT.md) | **Official 3 to 5-minute timed presentation script** with screen cues, spoken narration, and backup recovery talk tracks. |
| [`verifyflow/docs/SUBMISSION_BRIEF.md`](verifyflow/docs/SUBMISSION_BRIEF.md) | **Round-1 Hackathon submission document**, detailing problem, agentic innovation, architecture, and empirical proof. |
| [`verifyflow/docs/JUDGE_DEFENSE.md`](verifyflow/docs/JUDGE_DEFENSE.md) | **Technical Defense Handbook** answering the 5 critical judge questions with deep technical rigor. |
| [`data/evaluation/benchmark_report.json`](verifyflow/data/evaluation/benchmark_report.json) | Full exported machine-readable benchmark report across all 52 scenarios. |

---

## Repository Structure

```text
agentic-ai/
├── README.md                         # 30-Second Executive README
├── start_demo.bat                    # Windows 1-click demo launcher
├── .gitignore                        # Root gitignore
└── verifyflow/
    ├── run_demo.py                   # Cross-platform concurrent demo launcher
    ├── docs/
    │   ├── DEMO_SCRIPT.md            # Timed 3-5 min presentation script
    │   ├── SUBMISSION_BRIEF.md       # Round-1 submission brief
    │   └── JUDGE_DEFENSE.md          # 5-question judge defense FAQ
    ├── backend/
    │   ├── app/
    │   │   ├── agent/                # OODA Loop, Planner, Authorization Gate, Guardrails
    │   │   ├── database/             # SQLite Evidence Ledger & schema migrations
    │   │   ├── evaluation/           # 52-case runner, metrics, comparative baselines
    │   │   ├── llm/                  # Untrusted boundary & structured extraction
    │   │   ├── models/               # Pydantic schemas & state models
    │   │   ├── tools/                # 6 deterministic verification tools
    │   │   └── main.py               # FastAPI entry point
    │   ├── evaluation/runner.py      # Benchmark CLI entry point
    │   └── tests/                    # Unit, integration, and hardening tests
    ├── data/
    │   ├── demo_cases/               # Interactive demo scenarios
    │   ├── evaluation/               # 52 benchmark cases & independent ground truth
    │   └── vendors.json              # Historical vendor registry baseline
    └── frontend/
        ├── src/
        │   ├── components/           # Investigation Center, Trace, Decision Matrix, Baselines
        │   └── App.jsx               # Application entry point
        └── package.json
```

---

## License

MIT License. Designed and engineered for high-assurance autonomous financial workflows.

### Replaying a saved decision

Use Database History to view one stored investigation. The read-only endpoint `GET /api/investigations/{id}` returns its trace and evidence scoped to the visitor. Running a sample again deliberately creates a new decision. Browser retries reuse a pending key across reloads in the same tab when session storage is available. The ledger checks that key before policy execution. Raw email extraction still occurs before the ledger check. Keep the visitor cookie for reconciliation. Existing SQLite records predate the input snapshots and may only have the latest request metadata.
