"""
data.py
-------
Thin compatibility layer — previously held the in-memory dict.
Now delegates all queries to the SQLite database via database.py.

Old usage:   users_data["user123"]
New usage:   get_user_data("user1001")   ← returns same dict shape
"""

from .database import (
    get_user,
    get_user_purchases,
    list_users,
    total_spend_per_user,
    category_summary,
    top_items,
    search_items,
    get_purchases_by_date_range,
    get_purchases_by_category,
)


def get_user_data(username: str) -> dict:
    """
    Returns user info + their purchases in a dict similar to the old in-memory format.

    Example return:
    {
        "user_id":    "uuid...",
        "username":   "user1001",
        "email":      "user1001@example.com",
        "joined_date":"2024-06-12",
        "purchases": [
            {"item_name": "notebook", "category": "books",
             "price": 12.5, "purchase_date": "2026-10-06"},
            ...
        ]
    }
    """
    user = get_user(username)
    if not user:
        return {}
    purchases = get_user_purchases(username)
    return {**user, "purchases": purchases}


# ── Quick test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import json

    # Sample a user
    sample = get_user_data("user1001")
    print(json.dumps(sample, indent=2))

    print("\nTop 5 purchased items:")
    print(json.dumps(top_items(5), indent=2))

    print("\nCategory revenue summary:")
    print(json.dumps(category_summary(), indent=2))
