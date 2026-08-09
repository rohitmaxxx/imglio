"""One-off data migration: copy rows from the legacy SQLite analytics.db into PostgreSQL.

Usage:
    python scripts/migrate_sqlite_to_postgres.py [--sqlite-path data/analytics.db]

Reads the target Postgres connection from the DATABASE_URL env var (same
variable the app itself uses). Safe to re-run: existing row ids are skipped
via ON CONFLICT DO NOTHING.
"""

import argparse
import os
import sqlite3
import sys

import psycopg2

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.config import settings  # noqa: E402


def migrate(sqlite_path: str, database_url: str):
    if not os.path.exists(sqlite_path):
        print(f"No SQLite database found at {sqlite_path} — nothing to migrate.")
        return

    sconn = sqlite3.connect(sqlite_path)
    sconn.row_factory = sqlite3.Row
    scur = sconn.cursor()
    scur.execute("SELECT id, ts, ip, path, method, user_email, user_name, user_agent, event_type, details FROM events ORDER BY id")
    rows = scur.fetchall()
    sconn.close()

    if not rows:
        print("SQLite events table is empty — nothing to migrate.")
        return

    pconn = psycopg2.connect(dsn=database_url)
    try:
        pcur = pconn.cursor()
        pcur.execute(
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
        pcur.executemany(
            """
            INSERT INTO events (id, ts, ip, path, method, user_email, user_name, user_agent, event_type, details)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (id) DO NOTHING
            """,
            [tuple(row) for row in rows],
        )
        # Keep the SERIAL sequence ahead of any explicitly-inserted ids.
        pcur.execute("SELECT setval(pg_get_serial_sequence('events', 'id'), COALESCE((SELECT MAX(id) FROM events), 1))")
        pconn.commit()
        pcur.execute("SELECT COUNT(*) FROM events")
        total = pcur.fetchone()[0]
    finally:
        pconn.close()

    print(f"Migrated {len(rows)} row(s) from {sqlite_path}. events table now has {total} row(s) in Postgres.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sqlite-path", default=os.path.join("data", "analytics.db"), help="Path to the legacy analytics.db")
    args = parser.parse_args()
    migrate(args.sqlite_path, settings.DATABASE_URL)
