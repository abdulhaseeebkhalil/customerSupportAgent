from fastapi import APIRouter

from ..agents.order_status_agent import handle_turn
from ..models.schemas import ChatRequest, ChatResponse

router = APIRouter()
SESSIONS = {}

@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(req: ChatRequest):
    sid = (req.session_id or "demo").strip() or "demo"
    state = SESSIONS.get(sid, {})
    reply, new_state = handle_turn(req.user_text, state)
    SESSIONS[sid] = new_state
    return ChatResponse(session_id=sid, reply_text=reply, debug={"state": new_state})
