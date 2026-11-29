from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import Optional
from ..models import LoginRequest, TokenResponse
from ..database import get_db_connection
from ..security import verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, password_hash, role FROM staff_users WHERE username = ?;", (form_data.username,))
        user = cursor.fetchone()
        if not user or not verify_password(form_data.password, user["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = create_access_token(data={
            "sub": user["username"],
            "role": user["role"],
            "user_id": user["id"]
        })

        return {
            "access_token": token,
            "token_type": "bearer",
            "username": user["username"],
            "role": user["role"],
            "user_id": user["id"]
        }

@router.post("/login/json", response_model=TokenResponse)
def login_json(req: LoginRequest):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, password_hash, role FROM staff_users WHERE username = ?;", (req.username,))
        user = cursor.fetchone()
        if not user or not verify_password(req.password, user["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
            )

        token = create_access_token(data={
            "sub": user["username"],
            "role": user["role"],
            "user_id": user["id"]
        })

        return {
            "access_token": token,
            "token_type": "bearer",
            "username": user["username"],
            "role": user["role"],
            "user_id": user["id"]
        }

@router.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return current_user
