from pydantic import BaseModel
from typing import Optional, Dict, Any

class ChatRequest(BaseModel):
    user_text: str
    session_id: Optional[str] = "demo"

class ChatResponse(BaseModel):
    session_id: str
    reply_text: str
    debug: Optional[Dict[str, Any]] = None
