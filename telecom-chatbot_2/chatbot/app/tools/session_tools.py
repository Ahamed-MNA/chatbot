from typing import Dict, Any, Optional
from chatbot.app.db.repositories.session_repo import SessionRepository
from chatbot.app.db.repositories.user_repo import UserRepository

session_repo = SessionRepository()
user_repo = UserRepository()

def link_user_to_session(session_id: str, phone: str) -> Dict[str, Any]:
    """
    Looks up a user by phone number and links their user_id to the chat session.
    Returns user details if found, otherwise returns an error.
    """
    user = user_repo.get_user_by_phone(phone)
    if not user:
        return {"success": False, "error": f"No registered user found with phone number {phone}."}
    
    # Update the session with the user_id
    session_repo.update_session(session_id, user_id=user["id"])
    
    return {
        "success": True,
        "user_id": user["id"],
        "name": user["name"],
        "phone": user["phone"],
        "email": user["email"],
        "account_status": user["account_status"]
    }

def get_session_info(session_id: str) -> Dict[str, Any]:
    """
    Retrieves session info. If a user is linked, includes their user details.
    """
    session = session_repo.get_or_create_session(session_id)
    result = {
        "session_id": session["session_id"],
        "current_intent": session["current_intent"],
        "user_id": session["user_id"],
        "user": None
    }
    
    if session["user_id"]:
        user = user_repo.get_user_by_id(session["user_id"])
        if user:
            result["user"] = user
            
    return result

def update_session_intent(session_id: str, intent: str) -> None:
    """
    Updates the current intent of the session.
    """
    session_repo.update_session(session_id, current_intent=intent)
