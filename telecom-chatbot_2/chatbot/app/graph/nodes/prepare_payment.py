from typing import Dict, Any, List
from chatbot.app.graph.state import ChatState
from chatbot.app.tools.billing_tools import get_unpaid_bills

def prepare_payment_node(state: ChatState) -> Dict[str, Any]:
    """
    Checks what payment info is missing for the user to make a payment.
    Pre-fills values (like amount and bill_id) if they can be inferred.
    """
    user_id = state.get("user_id")
    if not user_id:
        return {
            "missing_payment_fields": ["user_verification"],
            "unpaid_bills": []
        }
        
    # Get all unpaid bills
    unpaid_bills = get_unpaid_bills(user_id)
    payment_info = state.get("payment_info") or {}
    
    bill_id = payment_info.get("bill_id")
    amount = payment_info.get("amount")
    payment_method = payment_info.get("payment_method")
    
    # 1. Resolve Bill ID
    if bill_id is None:
        if len(unpaid_bills) == 1:
            # Auto-select the only unpaid bill
            bill_id = unpaid_bills[0]["id"]
            payment_info["bill_id"] = bill_id
            
    # 2. Resolve Amount
    if amount is None and bill_id is not None:
        # Pre-fill amount with the bill's outstanding amount
        matching_bill = next((b for b in unpaid_bills if b["id"] == bill_id), None)
        if matching_bill:
            amount = matching_bill["amount"]
            payment_info["amount"] = amount
            
    # 3. Determine missing fields
    missing_fields: List[str] = []
    if bill_id is None:
        missing_fields.append("bill_id")
    if amount is None:
        missing_fields.append("amount")
    if payment_method is None:
        # Check standard methods: credit_card, debit_card, bank_transfer
        missing_fields.append("payment_method")
        
    return {
        "payment_info": payment_info,
        "missing_payment_fields": missing_fields,
        "unpaid_bills": unpaid_bills
    }
