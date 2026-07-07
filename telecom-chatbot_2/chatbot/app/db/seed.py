import os
import sys

# Ensure chatbot package can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))

from chatbot.app.db.database import init_db, get_db

def seed_db() -> None:
    print("Initializing database...")
    init_db()
    
    print("Seeding sample data...")
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Check if users already exist
        cursor.execute("SELECT COUNT(*) FROM users;")
        if cursor.fetchone()[0] > 0:
            print("Database already has data. Skipping seed.")
            return
            
        # Seed users
        users = [
            ("John Doe", "+1234567890", "john@example.com", "active"),
            ("Jane Smith", "+1987654321", "jane@example.com", "active"),
            ("Bob Johnson", "+1122334455", "bob@example.com", "suspended")
        ]
        cursor.executemany(
            "INSERT INTO users (name, phone, email, account_status) VALUES (?, ?, ?, ?);",
            users
        )
        
        # Get users id
        cursor.execute("SELECT id, name FROM users;")
        user_rows = cursor.fetchall()
        user_ids = {row["name"]: row["id"] for row in user_rows}
        
        # Seed balances
        balances = [
            (user_ids["John Doe"], 45.50, "USD", 12.5, 350),
            (user_ids["Jane Smith"], 10.00, "USD", 0.5, 10),
            (user_ids["Bob Johnson"], 0.00, "USD", 0.0, 0)
        ]
        cursor.executemany(
            "INSERT INTO balances (user_id, amount, currency, data_left_gb, talktime_minutes) VALUES (?, ?, ?, ?, ?);",
            balances
        )
        
        # Seed bills
        bills = [
            (user_ids["John Doe"], 50.00, "2026-07-20", "unpaid"),
            (user_ids["John Doe"], 40.00, "2026-06-20", "paid"),
            (user_ids["Jane Smith"], 85.00, "2026-07-15", "unpaid"),
            (user_ids["Jane Smith"], 75.00, "2026-06-15", "paid"),
            (user_ids["Bob Johnson"], 120.00, "2026-05-10", "unpaid")
        ]
        cursor.executemany(
            "INSERT INTO bills (user_id, amount, due_date, status) VALUES (?, ?, ?, ?);",
            bills
        )
        
        # Seed payments
        payments = [
            (user_ids["John Doe"], 2, 40.00, "credit_card", "2026-06-19 14:32:00", "success"),
            (user_ids["Jane Smith"], 4, 75.00, "bank_transfer", "2026-06-14 09:15:00", "success")
        ]
        cursor.executemany(
            "INSERT INTO payments (user_id, bill_id, amount, payment_method, payment_date, status) VALUES (?, ?, ?, ?, ?, ?);",
            payments
        )
        
        print("Database successfully seeded!")

if __name__ == "__main__":
    seed_db()
