from typing import Dict, Any
from chatbot.app.graph.state import ChatState

def collect_missing_payment_info_node(state: ChatState) -> Dict[str, Any]:
    """
    Formulates a targeted response asking the user for the specific missing payment information.
    """
    missing_fields = state.get("missing_payment_fields") or []
    unpaid_bills = state.get("unpaid_bills") or []
    
    if not missing_fields:
        return {}
        
    response_parts = []
    
    # 1. User verification missing
    if "user_verification" in missing_fields:
        return {
            "response": "I see you'd like to make a payment. To get started, could you please provide your phone number so I can retrieve your bills?"
        }
        
    # 2. Bill ID missing
    if "bill_id" in missing_fields:
        if not unpaid_bills:
            return {
                "response": "You don't have any outstanding unpaid bills to pay."
            }
        bill_list_str = "\n".join(
            [f"- Bill ID: {b['id']} | Amount: ${b['amount']:.2f} | Due: {b['due_date']}" for b in unpaid_bills]
        )
        response_parts.append(
            f"You have the following unpaid bills:\n{bill_list_str}\n\nWhich Bill ID would you like to pay?"
        )
        
    # 3. Payment Method missing (and not already asking for Bill ID to prevent overwhelming the user)
    elif "payment_method" in missing_fields:
        response_parts.append(
            "Please specify your preferred payment method. We accept 'credit_card', 'debit_card', or 'bank_transfer'."
        )
        
    # 4. Amount missing
    elif "amount" in missing_fields:
        response_parts.append(
            "Please specify the amount you would like to pay."
        )
        
    return {
        "response": "\n\n".join(response_parts)
    }
