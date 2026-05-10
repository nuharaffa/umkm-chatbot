from pydantic import BaseModel
from typing import Optional


class ChatMessage(BaseModel):
    role: str
    parts: list[dict]


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = []
    session_id: str = ""


class ChatResponse(BaseModel):
    answer: str
