from pydantic import BaseModel, field_validator
import re
from datetime import datetime
from typing import Optional


class UserBase(BaseModel):
    first_name: str
    last_name: str
    email: str

class UserCreate(UserBase):
    password: str
    role: str

    @field_validator('password')
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        return v
    
    @field_validator("first_name", "last_name")
    @classmethod
    def validate_names(cls, v):
        if not v.strip():
            raise ValueError('Name cannot be empty or only whitespace')
        if not re.match(r'^[a-zA-Z\s\-\'\.]+$', v):
            raise ValueError('Name can only contain letters, spaces, hyphens, apostrophes, and periods')
        return v.strip().title()

class UserLogin(BaseModel):
    email: str
    password: str

    class Config:
        json_schema_extra= {
            "example": {
                "email" : "john.doe@example.com",
                "password" : "SecurePass123!"
            }
        }

class UserResponse(UserBase):
    id: int
    role: str
    created_at: datetime
    updated_at: datetime

    class Config:
        json_schema_extra= {
            "example": {
                "id":1,
                "first_name":"John",
                "last_name":"Doe",
                "email" : "john.doe@example.com",
                "password" : "SecurePass123!",
                "role":"Admin"
            }
        }

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class TokenData(BaseModel):
    email: Optional[str] = None