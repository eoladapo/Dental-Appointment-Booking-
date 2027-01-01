from pydantic import BaseModel
from typing import Optional


class AgentChatRequest(BaseModel):
    """Schema for agent chat request."""
    message: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None


class AgentChatResponse(BaseModel):
    """Schema for agent chat response."""
    response: str
    session_id: str
    agent_used: Optional[str] = None
