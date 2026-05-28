from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app import models
from app.auth.security import create_access_token, get_password_hash, verify_password
from app.schemas.auth import LoginRequest, UserCreate, PASSWORD_MAX_LENGTH


class AuthService:
    @staticmethod
    def register_user(db: Session, payload: UserCreate) -> models.User:
        existing_email = db.query(models.User).filter(models.User.email == payload.email).first()
        if existing_email:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

        existing_username = db.query(models.User).filter(models.User.username == payload.username).first()
        if existing_username:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")

        if len(payload.password.encode("utf-8")) > PASSWORD_MAX_LENGTH:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Password must be at most {PASSWORD_MAX_LENGTH} bytes when UTF-8 encoded",
            )

        try:
            hashed_password = get_password_hash(payload.password)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid password: cannot be hashed",
            )

        user = models.User(
            username=payload.username,
            email=payload.email,
            hashed_password=hashed_password,
            full_name=payload.full_name,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def authenticate_user(db: Session, payload: LoginRequest) -> models.User:
        user = db.query(models.User).filter(models.User.email == payload.email).first()
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user

    @staticmethod
    def create_token_for_user(user: models.User) -> tuple[str, int]:
        return create_access_token(subject=str(user.id))
