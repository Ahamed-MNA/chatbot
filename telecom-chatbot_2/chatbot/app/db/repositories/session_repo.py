import sqlite3
from typing import Optional, Dict, Any
from datetime import datetime
from chatbot.app.db.database import get_db

class SessionRepository:
    def get_or_create_session(self, session_id: str) -> Dict[str, Any]:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM chat_sessions WHERE session_id = ?;", (session_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
            
            # Create session
            cursor.execute(
                "INSERT INTO chat_sessions (session_id, created_at, updated_at) VALUES (?, ?, ?);",
                (session_id, now, now)
            )
            # Re-fetch
            cursor.execute("SELECT * FROM chat_sessions WHERE session_id = ?;", (session_id,))
            return dict(cursor.fetchone())

    def update_session(
        self, session_id: str, user_id: Optional[int] = None, current_intent: Optional[str] = None
    ) -> None:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Build dynamic query
        updates = ["updated_at = ?"]
        params = [now]
        
        if user_id is not None:
            updates.append("user_id = ?")
            params.append(user_id)
            
        if current_intent is not None:
            updates.append("current_intent = ?")
            params.append(current_intent)
            
        params.append(session_id)
        query = f"UPDATE chat_sessions SET {', '.join(updates)} WHERE session_id = ?;"
        
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(query, tuple(params))
