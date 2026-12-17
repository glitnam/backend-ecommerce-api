import re
from pydantic import BaseModel, EmailStr, Field, field_validator

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=30)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=24)
    full_name: str | None = None
    @field_validator("email")
    @classmethod
    def validate_gmail_domain(cls, value: str) -> str:
        if not value.lower().endswith("@gmail.com"):
            raise ValueError("Email phải có tên miền là @gmail.com")
        return value

    @field_validator("password")
    @classmethod
    def validate_password_complexity(cls, value: str) -> str:
        if not re.search(r"[A-Z]", value):
            raise ValueError("Mật khẩu phải chứa ít nhất 1 ký tự viết hoa")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', value):
            raise ValueError("Mật khẩu phải chứa ít nhất 1 ký tự đặc biệt")
        return value

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    username: str
    email: EmailStr

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"