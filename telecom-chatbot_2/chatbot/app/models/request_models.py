from pydantic import BaseModel, Field
from typing import Optional

class ChatRequest(BaseModel):
    session_id: str = Field(..., description="Unique session ID for the chat conversation")
    message: str = Field(..., description="The user's message input")
    phone: Optional[str] = Field(None, description="Optional phone number to authenticate/link the session")
