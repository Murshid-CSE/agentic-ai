"""Same-origin entry point for the hosted React application."""
import os

from fastapi import FastAPI

if not os.environ.get("VERIFYFLOW_DATABASE_URL"):
    raise RuntimeError("The hosted service requires its private PostgreSQL ledger")

from verifyflow.backend.app.main import app as verification_api

app = FastAPI()
app.mount("/api", verification_api)
