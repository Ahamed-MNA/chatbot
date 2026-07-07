import os
import sys
import pytest
from fastapi.testclient import TestClient

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from chatbot.app.main import app

client = TestClient(app)

def test_session_isolation_and_persistence():
    """
    Test session isolation and persistence using distinct session IDs.
    """
    session_a = "session_alice"
    session_b = "session_bob"
    
    # 1. Link Session A to Jane Smith (+1987654321)
    response_a1 = client.post(
        "/api/chat",
        json={
            "session_id": session_a,
            "message": "Hi, I am Jane",
            "phone": "+1987654321"
        }
    )
    assert response_a1.status_code == 200
    assert response_a1.json()["user_linked"] is True
    assert response_a1.json()["user_details"]["name"] == "Jane Smith"
    
    # 2. Check balance in Session A
    response_a2 = client.post(
        "/api/chat",
        json={
            "session_id": session_a,
            "message": "What is my remaining data?"
        }
    )
    assert response_a2.status_code == 200
    assert response_a2.json()["user_linked"] is True
    # Jane has 0.5 GB left
    assert "0.5" in response_a2.json()["response"]
    
    # 3. Check Session B (unlinked) asking for balance
    response_b1 = client.post(
        "/api/chat",
        json={
            "session_id": session_b,
            "message": "What is my remaining data?"
        }
    )
    assert response_b1.status_code == 200
    assert response_b1.json()["user_linked"] is False
    assert "phone" in response_b1.json()["response"].lower() or "verify" in response_b1.json()["response"].lower()
