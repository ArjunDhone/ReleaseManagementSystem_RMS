from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from datetime import datetime
from app.utils.enums import UserRole


class UserBase(BaseModel):
    employee_id: str
    full_name: str
    email: EmailStr
    role: UserRole = UserRole.DEVELOPER
    department: Optional[str] = None


class UserCreate(UserBase):
    password: str

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    department: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    last_login: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
