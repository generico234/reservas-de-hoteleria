import sqlite3
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DATABASE_PATH


def get_connection():
    """Get a SQLite database connection with foreign keys enabled and row factory."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def query_one(query, params=()):
    """Execute a query and return a single row as a dict."""
    with get_connection() as conn:
        cur = conn.execute(query, params)
        row = cur.fetchone()
        return dict(row) if row else None


def query_all(query, params=()):
    """Execute a query and return all rows as a list of dicts."""
    with get_connection() as conn:
        cur = conn.execute(query, params)
        return [dict(row) for row in cur.fetchall()]


def execute(query, params=()):
    """Execute an INSERT/UPDATE/DELETE query and return the last row ID."""
    with get_connection() as conn:
        cur = conn.execute(query, params)
        conn.commit()
        return cur.lastrowid


def execute_many(query, params_list):
    """Execute many queries and return the last row ID."""
    with get_connection() as conn:
        cur = conn.executemany(query, params_list)
        conn.commit()
        return cur.lastrowid