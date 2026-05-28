from fastapi import APIRouter, Body, Depends, HTTPException, status
from pydantic import ValidationError
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_user
from app.schemas.auth import LoginRequest, Token, UserCreate, UserOut
from app.services.auth import AuthService
from app.db.session import get_db

router = APIRouter()


@router.post("/register", response_model=UserOut, status_code=201)
def register(payload: dict = Body(...), db: Session = Depends(get_db)):
    try:
        user_in = UserCreate.model_validate(payload)
    except ValidationError as exc:
        messages = [err.get("msg", "Invalid field") for err in exc.errors()]
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="; ".join(messages),
        )

    return AuthService.register_user(db, user_in)


@router.post("/login", response_model=Token)
def login(form_data: LoginRequest, db: Session = Depends(get_db)):
    user = AuthService.authenticate_user(db, form_data)
    token, expires_in = AuthService.create_token_for_user(user)
    return {"access_token": token, "token_type": "bearer", "expires_in": expires_in}


@router.get("/me", response_model=UserOut)
def me(current_user=Depends(get_current_user)):
    return current_user

