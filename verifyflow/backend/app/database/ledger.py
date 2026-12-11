"""Use SQLite locally and the durable private ledger in the hosted service."""
import os

if os.environ.get("VERIFYFLOW_DATABASE_URL"):
    from .hosted import get_case, get_case_evidence, get_case_trace, list_cases, save_investigation, save_once
else:
    from .db import get_case, get_case_evidence, get_case_trace, list_cases, save_investigation, save_once
