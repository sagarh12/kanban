"""
Pydantic models for request/response validation
"""

from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime


# Auth Models
class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    token: str
    user_id: int
    username: str


class UserResponse(BaseModel):
    id: int
    username: str


# Kanban Models
class CardData(BaseModel):
    id: str
    title: str
    details: str


class ColumnData(BaseModel):
    id: str
    title: str
    card_ids: List[str]


class BoardState(BaseModel):
    columns: List[ColumnData]
    cards: Dict[str, CardData]


# Chat Models
class ChatMessage(BaseModel):
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: Optional[datetime] = None


class KanbanAction(BaseModel):
    type: str  # 'createCard', 'deleteCard', 'moveCard', 'updateCard'
    columnId: Optional[str] = None
    cardId: Optional[str] = None
    title: Optional[str] = None
    details: Optional[str] = None
    targetColumnId: Optional[str] = None


class AIResponse(BaseModel):
    response: str
    actions: List[Dict[str, Any]] = []


# Generic Response Models
class HealthResponse(BaseModel):
    status: str
    message: str
