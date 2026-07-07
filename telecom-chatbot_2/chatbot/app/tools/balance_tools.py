from typing import Dict, Any
from chatbot.app.db.repositories.balance_repo import BalanceRepository

balance_repo = BalanceRepository()

def get_user_balance_info(user_id: int) -> Dict[str, Any]:
    """
    Retrieves the user's current account balance, remaining data (in GB), and remaining talktime minutes.
    """
    balance = balance_repo.get_balance_by_user_id(user_id)
    if not balance:
        return {"error": "No balance information found for this user."}
    
    return {
        "user_id": balance["user_id"],
        "amount": balance["amount"],
        "currency": balance["currency"],
        "data_left_gb": balance["data_left_gb"],
        "talktime_minutes": balance["talktime_minutes"]
    }
