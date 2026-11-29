import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from .config import settings

def get_db_path() -> str:
    path = settings.DATABASE_PATH
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    return path

@contextmanager
def get_db_connection():
    db_path = get_db_path()
    conn = sqlite3.connect(db_path, timeout=10.0, isolation_level=None)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA busy_timeout = 5000;")
        conn.execute("PRAGMA synchronous = NORMAL;")
        yield conn
    finally:
        conn.close()

def init_db():
    from .security import get_password_hash

    with get_db_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            # 1. Services table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                active BOOLEAN NOT NULL DEFAULT 1
            );
            """)

            # 2. StaffUsers table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS staff_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """)

            # 3. Counters table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS counters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                service_id INTEGER NOT NULL REFERENCES services(id),
                operator_id INTEGER REFERENCES staff_users(id),
                status TEXT NOT NULL DEFAULT 'CLOSED'
            );
            """)

            # 4. Tickets table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service_id INTEGER NOT NULL REFERENCES services(id),
                counter_id INTEGER REFERENCES counters(id),
                token_number TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'WAITING',
                joined_at TEXT NOT NULL,
                called_at TEXT,
                completed_at TEXT,
                private_reference_hash TEXT NOT NULL UNIQUE
            );
            """)

            # Indexes
            conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_tickets_service_status_joined 
            ON tickets(service_id, status, joined_at);
            """)
            conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_tickets_private_ref 
            ON tickets(private_reference_hash);
            """)
            conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_counters_service 
            ON counters(service_id);
            """)

            # Seed initial services if table is empty
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as count FROM services")
            if cursor.fetchone()["count"] == 0:
                conn.execute("INSERT INTO services (name, active) VALUES (?, 1);", ("Document Verification",))
                conn.execute("INSERT INTO services (name, active) VALUES (?, 1);", ("Fee Submission",))

            # Seed default staff users if empty
            cursor.execute("SELECT COUNT(*) as count FROM staff_users")
            if cursor.fetchone()["count"] == 0:
                now = datetime.now(timezone.utc).isoformat()
                admin_hash = get_password_hash("admin123")
                op_hash = get_password_hash("operator123")
                conn.execute(
                    "INSERT INTO staff_users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?);",
                    ("admin", admin_hash, "admin", now)
                )
                conn.execute(
                    "INSERT INTO staff_users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?);",
                    ("operator1", op_hash, "operator", now)
                )
                conn.execute(
                    "INSERT INTO staff_users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?);",
                    ("operator2", op_hash, "operator", now)
                )

            # Seed default counters if empty
            cursor.execute("SELECT COUNT(*) as count FROM counters")
            if cursor.fetchone()["count"] == 0:
                conn.execute(
                    "INSERT INTO counters (name, service_id, status) VALUES (?, 1, 'CLOSED');",
                    ("Counter 1 - Verification",)
                )
                conn.execute(
                    "INSERT INTO counters (name, service_id, status) VALUES (?, 1, 'CLOSED');",
                    ("Counter 2 - Verification",)
                )
                conn.execute(
                    "INSERT INTO counters (name, service_id, status) VALUES (?, 2, 'CLOSED');",
                    ("Counter 3 - Accounts",)
                )

            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise
