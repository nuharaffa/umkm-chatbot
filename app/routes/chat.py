import os
import logging
from fastapi import APIRouter, Request, HTTPException, Depends
from app.models.schemas import ChatRequest, ChatResponse
from app.services.gemini import chat

logger = logging.getLogger("chatbot")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")

router = APIRouter()

INTERNAL_API_KEY = os.environ.get("INTERNAL_API_KEY", "")


def verify_internal_key(request: Request):
    if not INTERNAL_API_KEY:
        return None  # Skip auth if key not configured (local dev)
    key = request.headers.get("X-Internal-Key", "")
    if key != INTERNAL_API_KEY:
        raise HTTPException(status_code=403, detail="Forbidden")


@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest, _auth=Depends(verify_internal_key)):
    logger.info(f"📩 USER: {req.message}")
    result = await chat(
        message=req.message,
        history=[h.model_dump() for h in req.history],
    )
    logger.info(f"🤖 BOT: {result['answer']}")
    return ChatResponse(**result)
