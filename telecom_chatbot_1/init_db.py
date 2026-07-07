"""
init_db.py  –  Run once to create and seed telecom.db
    python init_db.py
"""

import sqlite3

DB_PATH = "telecom.db"


def create_and_seed():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # ---------- Schema ----------
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            phone_number TEXT PRIMARY KEY,   -- e.g. "0501234567"
            name         TEXT NOT NULL,
            plan         TEXT NOT NULL,      -- e.g. "prepaid" / "postpaid"
            balance      REAL NOT NULL DEFAULT 0.0
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            phone_number TEXT NOT NULL,
            type         TEXT NOT NULL,      -- "top_up" | "deduction"
            amount       REAL NOT NULL,
            note         TEXT,
            created_at   DATETIME DEFAULT (datetime('now'))
        );
    """)

    # ---------- Seed data ----------
    customers = [
        ("0501234567", "Alice Johnson", "prepaid",  150.00),
        ("0559876543", "Bob Smith",     "postpaid",  80.50),
        ("0521112233", "Carol White",   "prepaid",   20.00),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO customers (phone_number, name, plan, balance) VALUES (?, ?, ?, ?)",
        customers,
    )

    conn.commit()
    conn.close()
    print(f"Database '{DB_PATH}' ready with {len(customers)} sample customers.")


if __name__ == "__main__":
    create_and_seed()
