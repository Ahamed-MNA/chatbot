import sqlite3
from typing import Optional, Dict, Any
from chatbot.app.db.database import get_db

class BalanceRepository:
    def get_balance_by_user_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM balances WHERE user_id = ?;", (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_balance(self, user_id: int, amount: float) -> bool:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE balances SET amount = ? WHERE user_id = ?;",
                (amount, user_id)
            )
            return cursor.rowcount > 0
