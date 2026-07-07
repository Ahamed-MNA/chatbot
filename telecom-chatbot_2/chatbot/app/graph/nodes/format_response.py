from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage
from chatbot.app.graph.state import ChatState
from chatbot.app.services.llm_service import llm_service

def format_response_node(state: ChatState) -> Dict[str, Any]:
    """
    Formats the final conversational response for the user using LLM,
    based on intent and retrieved DB data.
    """
    # If response is already set (e.g., from execute_payment or collect_missing_payment), use it
    if state.get("response"):
        return {}
        
    current_intent = state.get("current_intent") or "unknown"
    user_info = state.get("user_info")
    balance_info = state.get("balance_info")
    unpaid_bills = state.get("unpaid_bills")
    messages = state.get("messages", [])
    
    # 1. Handle unverified users for sensitive queries
    if not user_info and current_intent in ["check_balance", "pay_bill"]:
        return {
            "response": "I would be happy to help you with that! However, I couldn't find a verified account. Could you please provide your phone number so I can assist you?"
        }
        
    # 2. General prompts
    system_prompt = f"""You are a helpful, polite, and friendly customer support agent for a major telecom company.
Your goal is to reply to the customer's query using the retrieved database information below.

Customer Profile: {user_info if user_info else 'Not logged in/Unverified'}
Current Intent: {current_intent}
Balance Information: {balance_info if balance_info else 'N/A'}
Unpaid Bills Information: {unpaid_bills if unpaid_bills else 'N/A'}

Rules:
- Be polite, professional, and clear.
- Address the user by name if the Customer Profile is available.
- For balance checks, summarize all details: cash balance, data left (in GB), and talktime minutes. If there are unpaid bills, mention them briefly.
- If the intent is greeting, greet them warmly and ask how you can help.
- Do not make up any information. If details are missing, state that clearly or ask them to clarify.
- Respond in direct, conversational text. Do NOT use markdown tables or blocks, simple formatting is fine.
"""
    
    # Run LLM
    context_msgs = [SystemMessage(content=system_prompt)] + messages[-3:]
    try:
        response_msg = llm_service.generate(context_msgs)
        response_text = response_msg.content
    except Exception as e:
        print(f"Error generating formatted response: {e}")
        response_text = "I'm sorry, I encountered an issue processing your request. How else can I help you today?"
        
    return {
        "response": response_text
    }
