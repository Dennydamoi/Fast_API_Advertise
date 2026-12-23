# app/schemas.py
from pydantic import BaseModel, field_validator, ConfigDict, Field
from typing import Optional
from decimal import Decimal

from uuid import UUID

class CreateAdvertisementRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(max_length=200)
    price: Decimal = Field(max_digits=10, decimal_places=2)
    description: str = Field(max_length=200)
    author: str = Field(max_length=200)

class CreateAdvertisementResponse(BaseModel):
    id: int

class GetAdvertisementResponse(BaseModel):
    id: int
    title: str
    price: Decimal
    description: Optional[str] = None
    author: str
    created_at: Optional[str] = None

class UpdateAdvertisementRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Optional[str] = Field(default=None, max_length=200)
    price: Optional[Decimal] = Field(default=None, max_digits=10, decimal_places=2)
    description: Optional[str] = Field(default=None, max_length=200)
    author: Optional[str] = Field(default=None, max_length=200)

    # Пропущенные поля не меняем. Очистить через null можно только описание.
    @field_validator("title", "price", "author")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Поле нельзя передавать как null")
        return value

class UpdateAdvertisementResponse(BaseModel):
    id: int
    title: str
    price: Decimal
    description: Optional[str] = None
    author: str
    created_at: Optional[str] = None

class OKResponse(BaseModel):
    message: str = "OK"


def validate_password(value: str | None) -> str:
    if value is None:
        raise ValueError("Поле нельзя передавать как null")
    if len(value.encode("utf-8")) > 72:
        raise ValueError("Пароль длиннее 72 байт")
    return value


class CreateUserRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=1, max_length=200)
    password: str = Field(min_length=1)

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        return validate_password(value)


class UpdateUserRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str | None = Field(default=None, min_length=1, max_length=200)
    password: str | None = Field(default=None, min_length=1)

    @field_validator("username")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Поле нельзя передавать как null")
        return value

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str | None) -> str:
        return validate_password(value)

class CreateUserResponse(BaseModel):
    id: int

class GetUserResponse(BaseModel):
    username: str
    id: int
    role: str

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    token: UUID