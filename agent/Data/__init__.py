# Data package — exposes the most-used query helpers at the top level.
from .database import (
    get_user,
    get_user_by_id,
    get_user_purchases,
    list_users,
    search_items,
    get_purchases_by_category,
    get_purchases_by_date_range,
    total_spend_per_user,
    category_summary,
    top_items,
)
from .data import get_user_data

__all__ = [
    "get_user",
    "get_user_by_id",
    "get_user_purchases",
    "list_users",
    "search_items",
    "get_purchases_by_category",
    "get_purchases_by_date_range",
    "total_spend_per_user",
    "category_summary",
    "top_items",
    "get_user_data",
]
