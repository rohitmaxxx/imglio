import json
import datetime
from typing import Optional

import psycopg2
import psycopg2.extras

from models.analytics import AnalyticsEvent

_database_url: Optional[str] = None


def init_db(database_url: str):
    global _database_url
    _database_url = database_url
    conn = psycopg2.connect(_database_url)
    try:
        cur = conn.cursor()
        cur.execute(
            """
        CREATE TABLE IF NOT EXISTS events (
            id SERIAL PRIMARY KEY,
            ts TEXT,
            ip TEXT,
            path TEXT,
            method TEXT,
            user_email TEXT,
            user_name TEXT,
            user_agent TEXT,
            event_type TEXT,
            details TEXT
        )
        """
        )
        conn.commit()
    finally:
        conn.close()


def log_event(event: AnalyticsEvent):
    """Insert an event record into the analytics DB.

    This function is intentionally synchronous and lightweight; callers that
    don't want to block should call it via an executor (eg.
    `loop.run_in_executor`).
    """
    global _database_url
    if not _database_url:
        raise RuntimeError("analytics.init_db() must be called before log_event()")

    ts = datetime.datetime.utcnow().isoformat() + "Z"
    conn = psycopg2.connect(_database_url)
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO events (ts, ip, path, method, user_email, user_name, user_agent, event_type, details) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (ts, event.ip, event.path, event.method, event.user_email, event.user_name, event.user_agent, event.event_type, json.dumps(event.details or {})),
        )
        conn.commit()
    finally:
        conn.close()
