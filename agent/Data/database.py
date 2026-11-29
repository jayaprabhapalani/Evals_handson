"""
database.py
-----------
Query helpers that replace the in-memory dict.
All functions return plain dicts/lists so the rest of your
agent code doesn't need to know about SQL.

Usage:
    from database import get_user, get_user_purchases, search_items, ...
"""

import sqlite3
from typing import Optional

import os as _os
DB_PATH = _os.path.join(_os.path.dirname(__file__), "store.db")


def _conn() -> sqlite3.Connection:
    """Return a row-factory connection (rows behave like dicts)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ── User queries ──────────────────────────────────────────────────────────────

def get_user(username: str) -> Optional[dict]:
    """Fetch a single user by username (e.g. 'user1001')."""
    with _conn() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
    return dict(row) if row else None


def get_user_by_id(user_id: str) -> Optional[dict]:
    """Fetch a single user by UUID."""
    with _conn() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
    return dict(row) if row else None


def list_users(limit: int = 20, offset: int = 0) -> list[dict]:
    """Return a paginated list of users."""
    with _conn() as conn:
        rows = conn.execute(
            "SELECT * FROM users ORDER BY username LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
    return [dict(r) for r in rows]


# ── Purchase queries ──────────────────────────────────────────────────────────

def get_user_purchases(username: str) -> list[dict]:
    """All purchases for a given username, newest first."""
    with _conn() as conn:
        rows = conn.execute(
            """
            SELECT p.*
            FROM   purchases p
            JOIN   users u ON u.user_id = p.user_id
            WHERE  u.username = ?
            ORDER  BY p.purchase_date DESC
            """,
            (username,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_purchases_by_category(category: str) -> list[dict]:
    """All purchases in a given category (e.g. 'tech', 'art_supplies')."""
    with _conn() as conn:
        rows = conn.execute(
            "SELECT * FROM purchases WHERE category = ? ORDER BY purchase_date DESC",
            (category,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_purchases_by_date_range(start: str, end: str) -> list[dict]:
    """Purchases between two ISO dates (inclusive), e.g. '2026-10-01', '2026-10-31'."""
    with _conn() as conn:
        rows = conn.execute(
            """
            SELECT p.*, u.username
            FROM   purchases p
            JOIN   users u ON u.user_id = p.user_id
            WHERE  p.purchase_date BETWEEN ? AND ?
            ORDER  BY p.purchase_date
            """,
            (start, end),
        ).fetchall()
    return [dict(r) for r in rows]


def search_items(keyword: str) -> list[dict]:
    """Find purchases whose item name contains a keyword."""
    with _conn() as conn:
        rows = conn.execute(
            """
            SELECT p.*, u.username
            FROM   purchases p
            JOIN   users u ON u.user_id = p.user_id
            WHERE  p.item_name LIKE ?
            ORDER  BY p.purchase_date DESC
            """,
            (f"%{keyword}%",),
        ).fetchall()
    return [dict(r) for r in rows]


# ── Aggregation queries (useful for eval scenarios) ───────────────────────────

def total_spend_per_user() -> list[dict]:
    """Return (username, total_spend) sorted descending."""
    with _conn() as conn:
        rows = conn.execute(
            """
            SELECT u.username, ROUND(SUM(p.price), 2) AS total_spend
            FROM   purchases p
            JOIN   users u ON u.user_id = p.user_id
            GROUP  BY u.user_id
            ORDER  BY total_spend DESC
            """
        ).fetchall()
    return [dict(r) for r in rows]


def category_summary() -> list[dict]:
    """Item count and revenue per category."""
    with _conn() as conn:
        rows = conn.execute(
            """
            SELECT category,
                   COUNT(*)           AS item_count,
                   ROUND(SUM(price),2) AS total_revenue,
                   ROUND(AVG(price),2) AS avg_price
            FROM   purchases
            GROUP  BY category
            ORDER  BY total_revenue DESC
            """
        ).fetchall()
    return [dict(r) for r in rows]


def top_items(n: int = 10) -> list[dict]:
    """Most purchased individual items."""
    with _conn() as conn:
        rows = conn.execute(
            """
            SELECT item_name, category,
                   COUNT(*) AS times_purchased,
                   ROUND(AVG(price),2) AS avg_price
            FROM   purchases
            GROUP  BY item_name
            ORDER  BY times_purchased DESC
            LIMIT  ?
            """,
            (n,),
        ).fetchall()
    return [dict(r) for r in rows]


# ── Quick sanity check ────────────────────────────────────────────────────────
if __name__ == "__main__":
    import json

    print("=== Sample user ===")
    print(json.dumps(get_user("user1001"), indent=2))

    print("\n=== Purchases for user1001 ===")
    purchases = get_user_purchases("user1001")
    print(json.dumps(purchases[:3], indent=2), f"... ({len(purchases)} total)")

    print("\n=== Top 5 items ===")
    print(json.dumps(top_items(5), indent=2))

    print("\n=== Category summary ===")
    print(json.dumps(category_summary(), indent=2))
