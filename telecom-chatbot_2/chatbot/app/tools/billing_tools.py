from typing import List, Dict, Any
from chatbot.app.db.repositories.bill_repo import BillRepository

bill_repo = BillRepository()

def get_unpaid_bills(user_id: int) -> List[Dict[str, Any]]:
    """
    Retrieves a list of unpaid bills for the user.
    """
    return bill_repo.get_unpaid_bills_by_user_id(user_id)

def get_bill_details(bill_id: int) -> Dict[str, Any]:
    """
    Retrieves the details of a specific bill.
    """
    bill = bill_repo.get_bill_by_id(bill_id)
    if not bill:
        return {"error": f"Bill with ID {bill_id} not found."}
    return bill
