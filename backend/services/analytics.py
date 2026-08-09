import datetime
import json
from typing import Optional

import psycopg2
from psycopg2.pool import SimpleConnectionPool

from models.analytics import AnalyticsEvent

_pool: Optional[SimpleConnectionPool] = None


def init_db(database_url: str):
    global _pool
    _pool = SimpleConnectionPool(1, 10, dsn=database_url)
    conn = _pool.getconn()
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
        _pool.putconn(conn)


def log_event(event: AnalyticsEvent):
    """Insert an event record into the analytics DB.

    This function is intentionally synchronous and lightweight; callers that
    don't want to block should call it via an executor (eg.
    `loop.run_in_executor`).
    """
    global _pool
    if not _pool:
        raise RuntimeError("analytics.init_db() must be called before log_event()")

    ts = datetime.datetime.utcnow().isoformat() + "Z"
    conn = _pool.getconn()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO events (ts, ip, path, method, user_email, user_name, user_agent, event_type, details) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (ts, event.ip, event.path, event.method, event.user_email, event.user_name, event.user_agent, event.event_type, json.dumps(event.details or {})),
        )
        conn.commit()
    finally:
        _pool.putconn(conn)
