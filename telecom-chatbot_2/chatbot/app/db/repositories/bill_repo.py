import sqlite3
from typing import List, Dict, Any, Optional
from chatbot.app.db.database import get_db

class BillRepository:
    def get_bills_by_user_id(self, user_id: int) -> List[Dict[str, Any]]:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM bills WHERE user_id = ? ORDER BY due_date DESC;", (user_id,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_unpaid_bills_by_user_id(self, user_id: int) -> List[Dict[str, Any]]:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM bills WHERE user_id = ? AND status = 'unpaid' ORDER BY due_date ASC;",
                (user_id,)
            )
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_bill_by_id(self, bill_id: int) -> Optional[Dict[str, Any]]:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM bills WHERE id = ?;", (bill_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_bill_status(self, bill_id: int, status: str) -> bool:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE bills SET status = ? WHERE id = ?;",
                (status, bill_id)
            )
            return cursor.rowcount > 0
