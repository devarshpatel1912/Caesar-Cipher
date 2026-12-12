"""
Database layer for Caesar Cipher Web Application
Uses SQLite for persistent storage of operations history.
"""

import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.environ.get("DATABASE_DIR", os.path.join(BASE_DIR, "database"))
DB_PATH = os.path.join(DB_DIR, "history.db")


@contextmanager
def get_db_connection():
    """Create and yield a configured SQLite database connection, ensuring it is closed."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=15.0)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """Initialize database tables if they do not exist."""
    os.makedirs(DB_DIR, exist_ok=True)
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_message TEXT NOT NULL,
                result_message TEXT NOT NULL,
                operation_type TEXT NOT NULL CHECK(operation_type IN ('encrypt', 'decrypt')),
                shift_key INTEGER NOT NULL CHECK(shift_key >= 1 AND shift_key <= 25),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_history_created_at ON history(created_at DESC)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_history_operation ON history(operation_type)")
        conn.commit()


def add_history_entry(original_message: str, result_message: str, operation_type: str, shift_key: int) -> int:
    """Insert a new cipher operation record into history."""
    if operation_type not in ('encrypt', 'decrypt'):
        raise ValueError("Invalid operation type. Must be 'encrypt' or 'decrypt'.")
    if not (1 <= shift_key <= 25):
        raise ValueError("Shift key must be between 1 and 25.")

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO history (original_message, result_message, operation_type, shift_key, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (original_message, result_message, operation_type, shift_key, now))
        conn.commit()
        return cursor.lastrowid


def get_history_records(search_query: str = None, filter_type: str = "all", limit: int = None, offset: int = 0) -> list[dict]:
    """Retrieve history records with optional search filter and limit."""
    query = "SELECT id, original_message, result_message, operation_type, shift_key, created_at FROM history WHERE 1=1"
    params = []

    if filter_type in ('encrypt', 'decrypt'):
        query += " AND operation_type = ?"
        params.append(filter_type)

    if search_query and search_query.strip():
        search = f"%{search_query.strip()}%"
        query += " AND (original_message LIKE ? OR result_message LIKE ? OR CAST(shift_key AS TEXT) LIKE ?)"
        params.extend([search, search, search])

    query += " ORDER BY id DESC"

    if limit is not None:
        query += " LIMIT ? OFFSET ?"
        params.extend([limit, offset])

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        results = []
        for row in rows:
            results.append({
                "id": row["id"],
                "original_message": row["original_message"],
                "result_message": row["result_message"],
                "operation_type": row["operation_type"],
                "shift_key": row["shift_key"],
                "created_at": row["created_at"],
                "time_display": row["created_at"].split(" ")[1][:5] if " " in row["created_at"] else row["created_at"]
            })
        return results


def delete_history_entry(record_id: int) -> bool:
    """Delete a specific history record by ID."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM history WHERE id = ?", (record_id,))
        conn.commit()
        return cursor.rowcount > 0


def clear_all_history() -> int:
    """Clear all records from the history table."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM history")
        conn.commit()
        return cursor.rowcount


def get_history_stats() -> dict:
    """Get count stats for history items."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM history")
        total = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM history WHERE operation_type = 'encrypt'")
        encrypt_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM history WHERE operation_type = 'decrypt'")
        decrypt_count = cursor.fetchone()[0]
        return {
            "total": total,
            "encrypt_count": encrypt_count,
            "decrypt_count": decrypt_count
        }
