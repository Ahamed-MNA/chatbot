from typing import Dict, Any
from chatbot.app.graph.state import ChatState
from chatbot.app.tools.session_tools import get_session_info, link_user_to_session

def load_user_context_node(state: ChatState) -> Dict[str, Any]:
    """
    Loads user context from DB based on session_id or phone number in state.
    Links the user to the session if phone is provided.
    """
    session_id = state.get("session_id")
    phone = state.get("user_phone")
    
    # If phone was passed in request, attempt to link it first
    if phone:
        link_result = link_user_to_session(session_id, phone)
        # If success, update state parameters
        if link_result.get("success"):
            return {
                "user_id": link_result["user_id"],
                "user_info": {
                    "name": link_result["name"],
                    "phone": link_result["phone"],
                    "email": link_result["email"],
                    "account_status": link_result["account_status"]
                },
                "response": None,
                "current_intent": None,
                "balance_info": None,
                "unpaid_bills": None,
                "missing_payment_fields": None
            }
            
    # Otherwise, read current session info from DB
    session_info = get_session_info(session_id)
    user_id = session_info.get("user_id")
    user_info = session_info.get("user")
    
    return {
        "user_id": user_id,
        "user_info": user_info,
        "response": None,
        "current_intent": None,
        "balance_info": None,
        "unpaid_bills": None,
        "missing_payment_fields": None
    }
