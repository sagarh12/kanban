"""
AI chat API routes
"""

import json
import random
import string
from typing import List
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from middleware.auth import get_current_user_id
from db.database import get_db_connection
from ai.client import get_ai_response
from api.kanban import get_board_for_user

router = APIRouter(prefix="/api/chat", tags=["chat"])


def _gen_card_id() -> str:
    rand = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"card-{rand}"


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    actions_applied: List[dict] = []


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    user_id: int = Depends(get_current_user_id),
):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM boards WHERE user_id = ?", (user_id,))
    board_row = cursor.fetchone()
    if not board_row:
        conn.close()
        raise HTTPException(status_code=404, detail="Board not found")

    board_id = board_row["id"]

    cursor.execute(
        "SELECT role, content FROM chat_messages WHERE board_id = ? ORDER BY created_at DESC LIMIT 10",
        (board_id,),
    )
    history = [
        {"role": row["role"], "content": row["content"]}
        for row in reversed(cursor.fetchall())
    ]
    conn.close()

    board = get_board_for_user(user_id)
    board_dict = board.model_dump() if board else {}

    ai_result = await get_ai_response(request.message, board_dict, history)

    applied_actions = []
    if ai_result.get("actions"):
        applied_actions = _apply_actions(ai_result["actions"], user_id)

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chat_messages (board_id, role, content) VALUES (?, ?, ?)",
        (board_id, "user", request.message),
    )
    cursor.execute(
        "INSERT INTO chat_messages (board_id, role, content, metadata) VALUES (?, ?, ?, ?)",
        (board_id, "assistant", ai_result["response"], json.dumps({"actions": applied_actions})),
    )
    conn.commit()
    conn.close()

    return ChatResponse(response=ai_result["response"], actions_applied=applied_actions)


@router.get("/history")
def get_chat_history(user_id: int = Depends(get_current_user_id)):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM boards WHERE user_id = ?", (user_id,))
    board_row = cursor.fetchone()
    if not board_row:
        conn.close()
        return []

    cursor.execute(
        "SELECT role, content FROM chat_messages WHERE board_id = ? ORDER BY created_at",
        (board_row["id"],),
    )
    messages = [{"role": row["role"], "content": row["content"]} for row in cursor.fetchall()]
    conn.close()
    return messages


def _apply_actions(actions: list, user_id: int) -> list:
    applied = []
    for action in actions:
        try:
            action_type = action.get("type")
            if action_type == "createCard":
                _create_card(action, user_id)
            elif action_type == "deleteCard":
                _delete_card(action, user_id)
            elif action_type == "moveCard":
                _move_card(action, user_id)
            elif action_type == "updateCard":
                _update_card(action, user_id)
            else:
                continue
            applied.append(action)
        except Exception as e:
            print(f"Failed to apply action {action.get('type')}: {e}")
    return applied


def _create_card(action: dict, user_id: int):
    column_id = action.get("columnId")
    title = action.get("title", "New Card")
    details = action.get("details", "")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT col.id FROM columns col
        JOIN boards b ON col.board_id = b.id
        WHERE col.id = ? AND b.user_id = ?
        """,
        (column_id, user_id),
    )
    if not cursor.fetchone():
        conn.close()
        raise ValueError(f"Column {column_id} not found")

    cursor.execute(
        "SELECT COALESCE(MAX(position), -1) + 1 AS next_pos FROM cards WHERE column_id = ?",
        (column_id,),
    )
    next_pos = cursor.fetchone()["next_pos"]
    card_id = _gen_card_id()

    cursor.execute(
        "INSERT INTO cards (id, column_id, title, details, position) VALUES (?, ?, ?, ?, ?)",
        (card_id, column_id, title, details, next_pos),
    )
    conn.commit()
    conn.close()
    action["cardId"] = card_id


def _delete_card(action: dict, user_id: int):
    card_id = action.get("cardId")
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT c.id FROM cards c
        JOIN columns col ON c.column_id = col.id
        JOIN boards b ON col.board_id = b.id
        WHERE c.id = ? AND b.user_id = ?
        """,
        (card_id, user_id),
    )
    if not cursor.fetchone():
        conn.close()
        raise ValueError(f"Card {card_id} not found")

    cursor.execute("DELETE FROM cards WHERE id = ?", (card_id,))
    conn.commit()
    conn.close()


def _move_card(action: dict, user_id: int):
    card_id = action.get("cardId")
    target_column_id = action.get("targetColumnId")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COALESCE(MAX(position), -1) + 1 AS next_pos FROM cards WHERE column_id = ? AND id != ?",
        (target_column_id, card_id),
    )
    next_pos = cursor.fetchone()["next_pos"]

    cursor.execute(
        "UPDATE cards SET column_id = ?, position = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (target_column_id, next_pos, card_id),
    )
    conn.commit()
    conn.close()


def _update_card(action: dict, user_id: int):
    card_id = action.get("cardId")
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT c.id, c.title, c.details FROM cards c
        JOIN columns col ON c.column_id = col.id
        JOIN boards b ON col.board_id = b.id
        WHERE c.id = ? AND b.user_id = ?
        """,
        (card_id, user_id),
    )
    card = cursor.fetchone()
    if not card:
        conn.close()
        raise ValueError(f"Card {card_id} not found")

    new_title = action.get("title", card["title"])
    new_details = action.get("details", card["details"])

    cursor.execute(
        "UPDATE cards SET title = ?, details = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (new_title, new_details, card_id),
    )
    conn.commit()
    conn.close()
