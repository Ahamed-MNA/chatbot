import os
import sys
import pytest
from fastapi.testclient import TestClient

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from chatbot.app.main import app
from chatbot.app.db.repositories.bill_repo import BillRepository

client = TestClient(app)
bill_repo = BillRepository()

def test_payment_unauthenticated():
    """
    Test starting a payment without authentication.
    """
    session_id = "test_sess_pay_1"
    response = client.post(
        "/api/chat",
        json={"session_id": session_id, "message": "I want to pay my outstanding bill"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["user_linked"] is False
    assert "phone" in data["response"].lower() or "verify" in data["response"].lower()

def test_payment_success():
    """
    Test a complete, successful payment flow for a linked user.
    """
    session_id = "test_sess_pay_2"
    
    # 1. First, link the user
    response = client.post(
        "/api/chat",
        json={
            "session_id": session_id,
            "message": "Hello, my phone is +1234567890",
            "phone": "+1234567890"
        }
    )
    assert response.status_code == 200
    assert response.json()["user_linked"] is True
    
    # Check current bill 1 status (should be unpaid initially)
    bill = bill_repo.get_bill_by_id(1)
    assert bill is not None
    assert bill["status"] == "unpaid"
    
    # 2. Trigger payment. User specifies bill ID 1 and payment method credit_card
    response = client.post(
        "/api/chat",
        json={
            "session_id": session_id,
            "message": "I want to pay bill 1 using credit_card"
        }
    )
    assert response.status_code == 200
    data = response.json()
    
    # Verify response message states success
    assert "success" in data["response"].lower() or "processed" in data["response"].lower()
    
    # Verify DB was updated
    updated_bill = bill_repo.get_bill_by_id(1)
    assert updated_bill["status"] == "paid"
