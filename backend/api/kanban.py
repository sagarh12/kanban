"""
Kanban board API routes
"""

import random
import string
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from models import BoardState, ColumnData, CardData
from middleware.auth import get_current_user_id
from db.database import get_db_connection

router = APIRouter(prefix="/api", tags=["kanban"])


def get_board_for_user(user_id: int) -> Optional[BoardState]:
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM boards WHERE user_id = ?", (user_id,))
    board = cursor.fetchone()
    if not board:
        conn.close()
        return None

    board_id = board["id"]

    cursor.execute(
        "SELECT id, title, position FROM columns WHERE board_id = ? ORDER BY position",
        (board_id,),
    )
    columns_raw = cursor.fetchall()

    cursor.execute(
        """
        SELECT c.id, c.column_id, c.title, c.details, c.position
        FROM cards c
        JOIN columns col ON c.column_id = col.id
        WHERE col.board_id = ?
        ORDER BY c.column_id, c.position
        """,
        (board_id,),
    )
    cards_raw = cursor.fetchall()
    conn.close()

    cards: dict = {}
    col_cards: dict = {col["id"]: [] for col in columns_raw}

    for card in cards_raw:
        cards[card["id"]] = CardData(
            id=card["id"],
            title=card["title"],
            details=card["details"] or "",
        )
        if card["column_id"] in col_cards:
            col_cards[card["column_id"]].append(card["id"])

    columns = [
        ColumnData(id=col["id"], title=col["title"], card_ids=col_cards[col["id"]])
        for col in columns_raw
    ]

    return BoardState(columns=columns, cards=cards)


def _gen_card_id() -> str:
    rand = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"card-{rand}"


@router.get("/board", response_model=BoardState)
def get_board(user_id: int = Depends(get_current_user_id)):
    board = get_board_for_user(user_id)
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")
    return board


class RenameColumnRequest(BaseModel):
    title: str


@router.post("/board/columns/{column_id}/rename")
def rename_column(
    column_id: str,
    request: RenameColumnRequest,
    user_id: int = Depends(get_current_user_id),
):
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
        raise HTTPException(status_code=404, detail="Column not found")

    cursor.execute(
        "UPDATE columns SET title = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (request.title, column_id),
    )
    conn.commit()
    conn.close()
    return {"ok": True}


class CreateCardRequest(BaseModel):
    column_id: str
    title: str
    details: str = ""


@router.post("/cards", response_model=CardData)
def create_card(
    request: CreateCardRequest,
    user_id: int = Depends(get_current_user_id),
):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT col.id FROM columns col
        JOIN boards b ON col.board_id = b.id
        WHERE col.id = ? AND b.user_id = ?
        """,
        (request.column_id, user_id),
    )
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Column not found")

    cursor.execute(
        "SELECT COALESCE(MAX(position), -1) + 1 AS next_pos FROM cards WHERE column_id = ?",
        (request.column_id,),
    )
    next_pos = cursor.fetchone()["next_pos"]
    card_id = _gen_card_id()

    cursor.execute(
        "INSERT INTO cards (id, column_id, title, details, position) VALUES (?, ?, ?, ?, ?)",
        (card_id, request.column_id, request.title, request.details, next_pos),
    )
    conn.commit()
    conn.close()

    return CardData(id=card_id, title=request.title, details=request.details)


class UpdateCardRequest(BaseModel):
    title: Optional[str] = None
    details: Optional[str] = None


@router.put("/cards/{card_id}", response_model=CardData)
def update_card(
    card_id: str,
    request: UpdateCardRequest,
    user_id: int = Depends(get_current_user_id),
):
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
        raise HTTPException(status_code=404, detail="Card not found")

    new_title = request.title if request.title is not None else card["title"]
    new_details = request.details if request.details is not None else card["details"]

    cursor.execute(
        "UPDATE cards SET title = ?, details = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (new_title, new_details, card_id),
    )
    conn.commit()
    conn.close()

    return CardData(id=card_id, title=new_title, details=new_details or "")


@router.delete("/cards/{card_id}")
def delete_card(card_id: str, user_id: int = Depends(get_current_user_id)):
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
        raise HTTPException(status_code=404, detail="Card not found")

    cursor.execute("DELETE FROM cards WHERE id = ?", (card_id,))
    conn.commit()
    conn.close()
    return {"ok": True}


class MoveCardRequest(BaseModel):
    target_column_id: str
    card_order: Optional[List[str]] = None


@router.put("/cards/{card_id}/move")
def move_card(
    card_id: str,
    request: MoveCardRequest,
    user_id: int = Depends(get_current_user_id),
):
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
        raise HTTPException(status_code=404, detail="Card not found")

    cursor.execute(
        """
        SELECT col.id FROM columns col
        JOIN boards b ON col.board_id = b.id
        WHERE col.id = ? AND b.user_id = ?
        """,
        (request.target_column_id, user_id),
    )
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Target column not found")

    cursor.execute(
        "UPDATE cards SET column_id = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (request.target_column_id, card_id),
    )

    if request.card_order:
        for i, cid in enumerate(request.card_order):
            cursor.execute("UPDATE cards SET position = ? WHERE id = ?", (i, cid))
    else:
        cursor.execute(
            "SELECT COALESCE(MAX(position), -1) + 1 AS next_pos FROM cards WHERE column_id = ? AND id != ?",
            (request.target_column_id, card_id),
        )
        next_pos = cursor.fetchone()["next_pos"]
        cursor.execute("UPDATE cards SET position = ? WHERE id = ?", (next_pos, card_id))

    conn.commit()
    conn.close()
    return {"ok": True}
