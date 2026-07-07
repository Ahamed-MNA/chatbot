from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage
from chatbot.app.graph.state import ChatState
from chatbot.app.graph.prompts.intent_prompt import INTENT_SYSTEM_PROMPT
from chatbot.app.services.llm_service import llm_service
from chatbot.app.tools.session_tools import update_session_intent

class IntentExtraction(BaseModel):
    intent: str = Field(
        ...,
        description="Intent of the user: 'check_balance', 'pay_bill', 'greeting', or 'unknown'"
    )
    bill_id: Optional[int] = Field(
        None,
        description="The ID of the bill the user wants to pay, if mentioned"
    )
    amount: Optional[float] = Field(
        None,
        description="The payment amount, if mentioned"
    )
    payment_method: Optional[str] = Field(
        None,
        description="The payment method, if mentioned: 'credit_card', 'debit_card', or 'bank_transfer'"
    )

def detect_intent_node(state: ChatState) -> Dict[str, Any]:
    """
    Detects the user's intent and extracts potential payment info from the last message.
    Updates the session intent in the database.
    """
    messages = state.get("messages", [])
    session_id = state.get("session_id")
    
    if not messages:
        return {"current_intent": "unknown"}
        
    # Prepare LLM call
    system_msg = SystemMessage(content=INTENT_SYSTEM_PROMPT)
    
    # We can pass last few messages for context
    context_msgs = [system_msg] + messages[-5:]
    
    # Invoke structured LLM
    try:
        extraction = llm_service.generate_structured(context_msgs, IntentExtraction)
        intent = extraction.intent
        extracted_bill_id = extraction.bill_id
        extracted_amount = extraction.amount
        extracted_payment_method = extraction.payment_method
    except Exception as e:
        print(f"Error in intent detection LLM call: {e}")
        intent = "unknown"
        extracted_bill_id = None
        extracted_amount = None
        extracted_payment_method = None
        
    # Save intent to DB
    update_session_intent(session_id, intent)
    
    # Parse payment_info
    current_payment_info = state.get("payment_info") or {}
    
    # If user wants to pay bill, update payment_info with newly extracted details
    if intent == "pay_bill":
        if extracted_bill_id is not None:
            current_payment_info["bill_id"] = extracted_bill_id
        if extracted_amount is not None:
            current_payment_info["amount"] = extracted_amount
        if extracted_payment_method is not None:
            current_payment_info["payment_method"] = extracted_payment_method
            
    return {
        "current_intent": intent,
        "payment_info": current_payment_info if intent == "pay_bill" else None
    }
