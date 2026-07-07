import os
import sys
import pytest
from unittest.mock import MagicMock

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from chatbot.app.db.database import get_db, init_db
from chatbot.app.db.seed import seed_db
from chatbot.app.services.llm_service import llm_service
from chatbot.app.graph.nodes.detect_intent import IntentExtraction
from langchain_core.messages import AIMessage

@pytest.fixture(autouse=True)
def setup_database():
    """
    Automatically re-seed the SQLite database before every test.
    This ensures clean state and test idempotency.
    """
    # Delete the DB file if it exists, or just run schema and re-seed
    # To keep it simple, we just clear the tables and run seed
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS payments;")
        cursor.execute("DROP TABLE IF EXISTS bills;")
        cursor.execute("DROP TABLE IF EXISTS balances;")
        cursor.execute("DROP TABLE IF EXISTS chat_sessions;")
        cursor.execute("DROP TABLE IF EXISTS users;")
    
    # Initialize and seed
    init_db()
    seed_db()

@pytest.fixture(autouse=True)
def mock_llm_service(monkeypatch):
    """
    Mock LLMService methods to avoid calling Google Gemini API during testing,
    preventing 429 rate limit errors and speeding up test suite execution.
    """
    def mock_generate_structured(messages, response_model):
        # Inspect the last user message
        last_msg = messages[-1].content.lower()
        
        # Match expected intent
        if "pay" in last_msg or "outstanding" in last_msg:
            # Special case for "pay bill 1 using credit_card"
            if "bill 1" in last_msg and "credit" in last_msg:
                return IntentExtraction(
                    intent="pay_bill",
                    bill_id=1,
                    payment_method="credit_card"
                )
            return IntentExtraction(intent="pay_bill")
            
        elif "balance" in last_msg or "data" in last_msg:
            return IntentExtraction(intent="check_balance")
            
        elif "jane" in last_msg or "hi" in last_msg or "hello" in last_msg:
            return IntentExtraction(intent="greeting")
            
        return IntentExtraction(intent="unknown")

    def mock_generate(messages):
        # Inspect the system message containing the formatted prompt context
        system_content = messages[0].content
        last_msg = messages[-1].content.lower()
        
        if "jane smith" in system_content.lower():
            if "check_balance" in system_content:
                return AIMessage(content="Hello Jane Smith! You have 0.5 GB of data left and 10 minutes talktime.")
            return AIMessage(content="Hello Jane! It's great to hear from you. How can I help you today?")
            
        elif "john doe" in system_content.lower():
            if "check_balance" in system_content:
                return AIMessage(content="Hello John Doe! Your balance is $45.50, you have 12.5 GB data remaining and 350 minutes talktime.")
            return AIMessage(content="Hello John! How can I assist you today?")
            
        # Fallback or generic help
        return AIMessage(content="Hello! Please provide your phone number so I can retrieve your bills.")

    monkeypatch.setattr(llm_service, "generate_structured", mock_generate_structured)
    monkeypatch.setattr(llm_service, "generate", mock_generate)
