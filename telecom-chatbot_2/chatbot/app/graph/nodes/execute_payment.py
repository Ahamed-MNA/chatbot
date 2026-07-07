from typing import Dict, Any
from chatbot.app.graph.state import ChatState
from chatbot.app.tools.payment_tools import process_bill_payment

def execute_payment_node(state: ChatState) -> Dict[str, Any]:
    """
    Executes the payment, updates the database, and returns the result.
    """
    user_id = state.get("user_id")
    payment_info = state.get("payment_info") or {}
    
    bill_id = payment_info.get("bill_id")
    amount = payment_info.get("amount")
    payment_method = payment_info.get("payment_method")
    
    if not user_id or bill_id is None or amount is None or not payment_method:
        return {
            "response": "Error: Missing payment information. Payment could not be processed."
        }
        
    # Process payment
    result = process_bill_payment(
        user_id=user_id,
        bill_id=bill_id,
        amount=amount,
        payment_method=payment_method
    )
    
    if result.get("success"):
        response = (
            f"🎉 Success! Your payment of ${amount:.2f} using {payment_method.replace('_', ' ')} "
            f"for Bill ID {bill_id} has been processed. Transaction ID: {result['payment_id']}."
        )
    else:
        response = f"❌ Payment failed: {result.get('error', 'Unknown error occurred.')}"
        
    # Reset payment info in state after execution
    return {
        "response": response,
        "payment_info": {},
        "missing_payment_fields": []
    }
