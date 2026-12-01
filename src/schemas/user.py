from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


# Schema base compartido
class UserBase(BaseModel):
    email: EmailStr


# Schema para registro y login (entrada)
class UserAuth(UserBase):
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator('password')
    @classmethod
    def validate_password_length(cls, password: str) -> str:
        if len(password.encode('utf-8')) > 72:
            raise ValueError('La contraseña no puede superar 72 bytes UTF-8')
        return password


# Schema para respuesta de datos del usuario (salida sin contraseña)
class UserResponse(UserBase):
    id: int
    role: Literal["user", "admin"]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Schema para respuesta del token JWT al hacer login
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"