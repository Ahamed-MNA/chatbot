from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class ChatResponse(BaseModel):
    session_id: str = Field(..., description="Unique session ID for the chat conversation")
    response: str = Field(..., description="The assistant's text response")
    intent: Optional[str] = Field(None, description="The detected user intent")
    user_linked: bool = Field(False, description="Whether a user profile is linked to this session")
    user_details: Optional[Dict[str, Any]] = Field(None, description="Linked user details, if any")
