import sqlite3
from typing import List, Dict, Any, Optional
from datetime import datetime
from chatbot.app.db.database import get_db

class PaymentRepository:
    def create_payment(
        self, user_id: int, bill_id: Optional[int], amount: float, payment_method: str, status: str = "success"
    ) -> int:
        payment_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO payments (user_id, bill_id, amount, payment_method, payment_date, status)
                VALUES (?, ?, ?, ?, ?, ?);
                """,
                (user_id, bill_id, amount, payment_method, payment_date, status)
            )
            return cursor.lastrowid

    def get_payments_by_user_id(self, user_id: int) -> List[Dict[str, Any]]:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM payments WHERE user_id = ? ORDER BY payment_date DESC;", (user_id,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
