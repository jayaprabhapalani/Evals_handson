"""
db_setup.py
-----------
Creates and seeds the SQLite database for the LLM evaluation pipeline.
Run this once:  python db_setup.py

Schema
------
users     : user_id (UUID PK), username, email, joined_date
purchases : purchase_id (UUID PK), user_id (FK), item_name,
            category, price, purchase_date
"""

import sqlite3
import uuid
import random
from datetime import date, timedelta

import os as _os
DB_PATH = _os.path.join(_os.path.dirname(__file__), "store.db")

# ── Seed catalogue ────────────────────────────────────────────────────────────
CATALOGUE = {
    "stationery": [
        ("pen", 7), ("pencil", 3), ("eraser", 2), ("highlighter", 4),
        ("ruler", 5), ("stapler", 11), ("paper_clips", 2), ("sticky_notes", 4),
        ("correction_tape", 3), ("ballpoint_set", 9), ("marker_set", 12),
        ("gel_pens_pack", 8), ("mechanical_pencil", 6), ("sharpener", 2),
        ("index_cards", 5),
    ],
    "books": [
        ("notebook", 12), ("sketchbook", 17), ("planner", 15),
        ("journal", 13), ("graph_paper_pad", 10), ("composition_book", 8),
        ("sticky_notepad", 6), ("spiral_binder", 14), ("coloring_book", 11),
        ("crossword_book", 9),
    ],
    "tech": [
        ("usb_drive", 16), ("mouse", 20), ("keyboard", 35),
        ("headphones", 35), ("webcam", 45), ("usb_hub", 22),
        ("phone_stand", 12), ("screen_cleaner", 7), ("hdmi_cable", 14),
        ("laptop_stand", 28), ("portable_charger", 30), ("calculator", 29),
    ],
    "school_supplies": [
        ("backpack", 45), ("pencil_case", 8), ("folder", 6),
        ("binder", 14), ("dividers", 5), ("protractor", 4),
        ("compass", 7), ("glue_stick", 3), ("scissors", 9),
        ("ruler_set", 11), ("geometry_set", 13),
    ],
    "art_supplies": [
        ("paintbrush", 9), ("canvas", 25), ("acrylic_paint_set", 32),
        ("watercolor_set", 22), ("colored_pencils", 18), ("sketchpad", 14),
        ("drawing_tablet", 55), ("pastels", 16), ("charcoal_set", 12),
        ("oil_pastels", 14),
    ],
    "office": [
        ("desk_lamp", 28), ("desk_organizer", 19), ("whiteboard", 40),
        ("paper_shredder", 60), ("label_maker", 25), ("tape_dispenser", 8),
        ("staple_remover", 4), ("binder_clips_pack", 5), ("file_cabinet", 85),
        ("chair_cushion", 22), ("monitor_riser", 32), ("water_bottle", 18),
        ("lunch_box", 14),
    ],
}

# Flatten for random picks
ALL_ITEMS = [
    (item, price, cat)
    for cat, items in CATALOGUE.items()
    for item, price in items
]

# ── Helpers ───────────────────────────────────────────────────────────────────
def rand_date(start: date, end: date) -> str:
    delta = (end - start).days
    return (start + timedelta(days=random.randint(0, delta))).isoformat()


def gen_users(n: int = 150):
    users = []
    for i in range(1, n + 1):
        uid   = str(uuid.uuid4())
        uname = f"user{1000 + i}"
        email = f"{uname}@example.com"
        joined = rand_date(date(2024, 1, 1), date(2026, 10, 1))
        users.append((uid, uname, email, joined))
    return users


def gen_purchases(users, min_items=1, max_items=6):
    purchases = []
    start = date(2026, 10,1)
    end   = date(2026, 11,30 )
    for uid, *_ in users:
        n = random.randint(min_items, max_items)
        chosen = random.sample(ALL_ITEMS, min(n, len(ALL_ITEMS)))
        for item_name, base_price, category in chosen:
            # Add slight price variation (±10 %)
            price = round(base_price * random.uniform(0.9, 1.10), 2)
            pid   = str(uuid.uuid4())
            pdate = rand_date(start, end)
            purchases.append((pid, uid, item_name, category, price, pdate))
    return purchases


# ── Database setup ────────────────────────────────────────────────────────────
def create_tables(conn: sqlite3.Connection):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id       TEXT PRIMARY KEY,
            username      TEXT UNIQUE NOT NULL,
            email         TEXT UNIQUE NOT NULL,
            joined_date   TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS purchases (
            purchase_id   TEXT PRIMARY KEY,
            user_id       TEXT NOT NULL,
            item_name     TEXT NOT NULL,
            category      TEXT NOT NULL,
            price         REAL NOT NULL,
            purchase_date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE INDEX IF NOT EXISTS idx_purchases_user   ON purchases(user_id);
        CREATE INDEX IF NOT EXISTS idx_purchases_date   ON purchases(purchase_date);
        CREATE INDEX IF NOT EXISTS idx_purchases_cat    ON purchases(category);
    """)


def seed(conn: sqlite3.Connection):
    users     = gen_users(150)
    purchases = gen_purchases(users)

    conn.executemany(
        "INSERT OR IGNORE INTO users VALUES (?,?,?,?)", users
    )
    conn.executemany(
        "INSERT OR IGNORE INTO purchases VALUES (?,?,?,?,?,?)", purchases
    )
    conn.commit()

    u_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    p_count = conn.execute("SELECT COUNT(*) FROM purchases").fetchone()[0]
    print(f"✅  Seeded {u_count} users and {p_count} purchases into '{DB_PATH}'")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    with sqlite3.connect(DB_PATH) as conn:
        create_tables(conn)
        seed(conn)
