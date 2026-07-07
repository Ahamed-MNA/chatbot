import os
import sys
import pytest
from fastapi.testclient import TestClient

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from chatbot.app.main import app

client = TestClient(app)

def test_balance_flow_unauthenticated():
    """
    Test checking balance without providing a phone number (unauthenticated).
    """
    session_id = "test_sess_balance_1"
    response = client.post(
        "/api/chat",
        json={"session_id": session_id, "message": "Can I check my current balance details?"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == session_id
    assert data["user_linked"] is False
    assert "phone" in data["response"].lower() or "verify" in data["response"].lower() or "login" in data["response"].lower()

def test_balance_flow_authenticated():
    """
    Test checking balance after providing phone number (authenticates/links user).
    """
    session_id = "test_sess_balance_2"
    # First request: authenticate by sending phone in payload or message
    # In our FastAPI schema, request can have an optional 'phone' parameter.
    response = client.post(
        "/api/chat",
        json={
            "session_id": session_id,
            "message": "Hi, I would like to check my balance details",
            "phone": "+1234567890" # John Doe
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["user_linked"] is True
    assert data["user_details"]["name"] == "John Doe"
    
    # Check if the output contains balance info (LLM formatted)
    # John Doe's balance: $45.50, data: 12.5GB, talktime: 350
    response_text = data["response"].lower()
    assert "john" in response_text
    assert "45" in response_text or "45.50" in response_text
    assert "12" in response_text or "12.5" in response_text
    assert "350" in response_text
