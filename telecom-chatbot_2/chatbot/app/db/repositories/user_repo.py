import sqlite3
from typing import Optional, Dict, Any
from chatbot.app.db.database import get_db

class UserRepository:
    def get_user_by_phone(self, phone: str) -> Optional[Dict[str, Any]]:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE phone = ?;", (phone,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE id = ?;", (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def create_user(self, name: str, phone: str, email: str, status: str = "active") -> int:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (name, phone, email, account_status) VALUES (?, ?, ?, ?);",
                (name, phone, email, status)
            )
            return cursor.lastrowid
