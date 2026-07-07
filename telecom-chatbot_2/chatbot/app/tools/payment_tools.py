from typing import Dict, Any
from chatbot.app.db.repositories.bill_repo import BillRepository
from chatbot.app.db.repositories.payment_repo import PaymentRepository

bill_repo = BillRepository()
payment_repo = PaymentRepository()

def process_bill_payment(
    user_id: int, bill_id: int, amount: float, payment_method: str
) -> Dict[str, Any]:
    """
    Executes a payment for a specific bill.
    Updates the bill status to 'paid' and creates a payment transaction record.
    """
    # Verify bill exists and belongs to the user
    bill = bill_repo.get_bill_by_id(bill_id)
    if not bill:
        return {"success": False, "error": f"Bill with ID {bill_id} not found."}
    
    if bill["user_id"] != user_id:
        return {"success": False, "error": "This bill does not belong to the current user."}
        
    if bill["status"] == "paid":
        return {"success": False, "error": f"Bill with ID {bill_id} is already paid."}
        
    if amount < bill["amount"]:
        return {
            "success": False,
            "error": f"Payment amount {amount} is less than the outstanding bill amount of {bill['amount']}."
        }

    # Record the payment
    payment_id = payment_repo.create_payment(
        user_id=user_id,
        bill_id=bill_id,
        amount=amount,
        payment_method=payment_method,
        status="success"
    )
    
    # Update bill status
    bill_repo.update_bill_status(bill_id, "paid")
    
    return {
        "success": True,
        "payment_id": payment_id,
        "bill_id": bill_id,
        "amount_paid": amount,
        "payment_method": payment_method,
        "message": f"Payment of {amount} successful for bill ID {bill_id}."
    }
