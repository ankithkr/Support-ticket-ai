import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "support_tickets.csv"
DB_PATH = BASE_DIR / "tickets.db"

TABLE_NAME = "tickets"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def load_csv_to_sqlite() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"CSV file not found at: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    df.columns = [
        "ticket_id",
        "created_at",
        "category",
        "priority",
        "status",
        "response_time_hrs",
        "resolution_time_hrs",
        "agent_id",
        "customer_rating",
        "issue_summary",
    ]

    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["response_time_hrs"] = pd.to_numeric(df["response_time_hrs"], errors="coerce")
    df["resolution_time_hrs"] = pd.to_numeric(df["resolution_time_hrs"], errors="coerce")
    df["customer_rating"] = pd.to_numeric(df["customer_rating"], errors="coerce")

    conn = get_connection()

    try:
        df.to_sql(TABLE_NAME, conn, if_exists="replace", index=False)

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_tickets_status
            ON tickets(status);
            """
        )

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_tickets_priority
            ON tickets(priority);
            """
        )

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_tickets_agent
            ON tickets(agent_id);
            """
        )

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_tickets_created_at
            ON tickets(created_at);
            """
        )

        conn.commit()

    finally:
        conn.close()


def execute_select_query(sql: str) -> list[dict]:
    conn = get_connection()

    try:
        cursor = conn.execute(sql)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    finally:
        conn.close()


def get_table_schema() -> str:
    conn = get_connection()

    try:
        cursor = conn.execute(f"PRAGMA table_info({TABLE_NAME});")
        columns = cursor.fetchall()

        schema_lines = []
        for col in columns:
            schema_lines.append(f"{col['name']} {col['type']}")

        return "\n".join(schema_lines)

    finally:
        conn.close()


def get_basic_stats() -> dict:
    conn = get_connection()

    try:
        total = conn.execute("SELECT COUNT(*) AS count FROM tickets").fetchone()["count"]

        by_status = conn.execute(
            """
            SELECT status, COUNT(*) AS count
            FROM tickets
            GROUP BY status
            ORDER BY count DESC;
            """
        ).fetchall()

        by_priority = conn.execute(
            """
            SELECT priority, COUNT(*) AS count
            FROM tickets
            GROUP BY priority
            ORDER BY count DESC;
            """
        ).fetchall()

        avg_rating_by_agent = conn.execute(
            """
            SELECT agent_id, ROUND(AVG(customer_rating), 2) AS avg_rating
            FROM tickets
            WHERE customer_rating IS NOT NULL
            GROUP BY agent_id
            ORDER BY avg_rating ASC;
            """
        ).fetchall()

        return {
            "total_tickets": total,
            "tickets_by_status": [dict(row) for row in by_status],
            "tickets_by_priority": [dict(row) for row in by_priority],
            "avg_rating_by_agent": [dict(row) for row in avg_rating_by_agent],
        }

    finally:
        conn.close()