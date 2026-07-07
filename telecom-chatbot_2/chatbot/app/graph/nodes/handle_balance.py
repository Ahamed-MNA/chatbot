from typing import Dict, Any
from chatbot.app.graph.state import ChatState
from chatbot.app.tools.balance_tools import get_user_balance_info
from chatbot.app.tools.billing_tools import get_unpaid_bills

def handle_balance_node(state: ChatState) -> Dict[str, Any]:
    """
    Retrieves user balance and unpaid bills if user is linked.
    """
    user_id = state.get("user_id")
    
    if not user_id:
        return {
            "balance_info": None,
            "unpaid_bills": None
        }
        
    balance_info = get_user_balance_info(user_id)
    unpaid_bills = get_unpaid_bills(user_id)
    
    return {
        "balance_info": balance_info,
        "unpaid_bills": unpaid_bills
    }
