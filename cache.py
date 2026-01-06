"""
Simple sqlite-backed cache for prompt -> response mapping.
"""

import os
import sqlite3
import time
from typing import Optional

DB_PATH = os.getenv("CACHE_DB", "cache.db")
TABLE_SCHEMA = """
CREATE TABLE IF NOT EXISTS cache (
    key TEXT PRIMARY KEY,
    response TEXT NOT NULL,
    created_at INTEGER NOT NULL
);
"""


def _get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return conn


# Initialize DB / table
_conn = _get_conn()
_conn.execute(TABLE_SCHEMA)
_conn.commit()


def get_cached_response(key: str) -> Optional[str]:
    """Return cached response for key or None."""
    cur = _conn.cursor()
    cur.execute("SELECT response FROM cache WHERE key = ?", (key,))
    row = cur.fetchone()
    return row[0] if row else None


def set_cached_response(key: str, response: str) -> None:
    """Store response in cache with current timestamp."""
    now = int(time.time())
    cur = _conn.cursor()
    cur.execute(
        "INSERT OR REPLACE INTO cache (key, response, created_at) VALUES (?, ?, ?)",
        (key, response, now),
    )
    _conn.commit()
