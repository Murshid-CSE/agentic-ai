"""Visitor-scoped evidence storage for the public portfolio."""

import os
from contextvars import ContextVar
from hashlib import sha256

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

visitor = ContextVar("verifyflow_visitor")


def connect():
    return psycopg.connect(os.environ["VERIFYFLOW_DATABASE_URL"], row_factory=dict_row,
                           connect_timeout=12)


def owner():
    return sha256(visitor.get().encode()).hexdigest()


def save_investigation(request, result, db_path=None):
    with connect() as conn:
        row = conn.execute(
            """INSERT INTO portfolio_investigations(visitor, request_id, payment, result)
               VALUES (%s, %s, %s, %s) RETURNING id""",
            (owner(), request.request_id, Jsonb(request.model_dump(mode="json")),
             Jsonb(result.model_dump(mode="json"))),
        ).fetchone()
        return row["id"]


def summary(row):
    result = row["result"]
    return {**{k: v for k, v in row["payment"].items() if not k.startswith("_")}, "investigation_id": row["id"],
            "created_at": row["created_at"], "completed_at": row["created_at"],
            **{k: result[k] for k in ("final_action", "risk_score", "risk_level", "adaptations")}}


def list_cases(limit=50):
    with connect() as conn:
        rows = conn.execute(
            """SELECT id, payment, result, created_at FROM portfolio_investigations
               WHERE visitor=%s ORDER BY id DESC LIMIT %s""", (owner(), limit))
        return [summary(row) for row in rows]


def read_case(case_id):
    if isinstance(case_id, int):
        with connect() as conn:
            return conn.execute(
                """SELECT id, payment, result, created_at FROM portfolio_investigations
                   WHERE visitor=%s AND id=%s""", (owner(), case_id)
            ).fetchone()
    with connect() as conn:
        return conn.execute(
            """SELECT id, payment, result, created_at FROM portfolio_investigations
               WHERE visitor=%s AND request_id=%s ORDER BY id DESC LIMIT 1""",
            (owner(), str(case_id)),
        ).fetchone()


def get_case(case_id):
    row = read_case(case_id)
    if row:
        return {**summary(row), **row["result"], "id": row["id"],
                "tools_used": row["result"]["evidence"]}


def get_case_trace(case_id):
    row = read_case(case_id)
    return row["result"]["trace"] if row else []


def get_case_evidence(case_id):
    row = read_case(case_id)
    calls = row["result"]["evidence"] if row else []
    return {"investigation_id": row["id"] if row else None, "tool_calls": calls,
            "evidence_items": [{"tool_name": call["tool_name"], "key": key, "value": value,
                                "confidence": call["confidence"], "timestamp": row["created_at"]}
                               for call in calls for key, value in call["evidence"].items()]}

def save_once(request, compute, key, fingerprint):
    from .retry import KeyConflict
    visitor_id = owner()
    with connect() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (visitor_id + key,))
        prior = conn.execute(
            """SELECT id, payment, result FROM portfolio_investigations
               WHERE visitor=%s AND payment->>'_retry_key'=%s LIMIT 1""", (visitor_id, key)
        ).fetchone()
        if prior:
            if prior["payment"]["_fingerprint"] != fingerprint:
                raise KeyConflict()
            return {**prior["result"], "investigation_id": prior["id"]}
        result = compute()
        payment = request.model_dump(mode="json")
        payment.update(_retry_key=key, _fingerprint=fingerprint)
        row = conn.execute(
            """INSERT INTO portfolio_investigations(visitor, request_id, payment, result)
               VALUES (%s, %s, %s, %s) RETURNING id""",
            (visitor_id, request.request_id, Jsonb(payment), Jsonb(result.model_dump(mode="json"))),
        ).fetchone()
        result.investigation_id = row["id"]
        return result
