"""
Authentication API routes
"""

from fastapi import APIRouter, HTTPException, Depends
from models import LoginRequest, LoginResponse, UserResponse
from middleware.auth import create_token, get_current_user_id
from db.database import get_db_connection

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest):
    if request.username != "user" or request.password != "password":
        raise HTTPException(status_code=401, detail="Invalid credentials")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username FROM users WHERE username = ?", (request.username,))
    user = cursor.fetchone()
    conn.close()

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    token = create_token(user["id"], user["username"])
    return {"token": token, "user_id": user["id"], "username": user["username"]}


@router.get("/me", response_model=UserResponse)
def me(user_id: int = Depends(get_current_user_id)):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {"id": user["id"], "username": user["username"]}
