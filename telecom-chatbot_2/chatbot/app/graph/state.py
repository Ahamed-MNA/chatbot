from typing import TypedDict, List, Optional, Dict, Any, Annotated
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class ChatState(TypedDict):
    session_id: str
    user_id: Optional[int]
    user_phone: Optional[str]
    user_info: Optional[Dict[str, Any]]
    messages: Annotated[List[BaseMessage], add_messages]
    current_intent: Optional[str]
    balance_info: Optional[Dict[str, Any]]
    unpaid_bills: Optional[List[Dict[str, Any]]]
    payment_info: Optional[Dict[str, Any]]
    missing_payment_fields: Optional[List[str]]
    response: Optional[str]
