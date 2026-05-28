from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


# bcrypt truncates at 72 bytes; this guard prevents runtime hashing failures and
# ensures clients get a clear request validation error.
PASSWORD_MAX_LENGTH = 72


class LoginRequest(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str = Field(min_length=1)


class UserCreate(BaseModel):
    """Schema for user registration."""
    username: str = Field(min_length=3, max_length=80)
    email: EmailStr
    password: str = Field(
        min_length=8,
        description=f"Password must be between 8 and {PASSWORD_MAX_LENGTH} UTF-8 bytes.",
    )
    full_name: Optional[str] = None

    @field_validator("password")
    @classmethod
    def validate_password_byte_length(cls, password: str) -> str:
        if len(password.encode("utf-8")) > PASSWORD_MAX_LENGTH:
            raise ValueError(
                f"Password must be at most {PASSWORD_MAX_LENGTH} bytes when UTF-8 encoded"
            )
        return password


class UserOut(BaseModel):
    """Schema for user response."""
    id: int
    username: str
    email: str
    full_name: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    """Schema for token response."""
    access_token: str
    token_type: str
    expires_in: int
