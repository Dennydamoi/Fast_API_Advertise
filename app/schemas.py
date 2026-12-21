# app/schemas.py
from pydantic import BaseModel, field_validator, ConfigDict, Field
from typing import Optional
from decimal import Decimal

from uuid import UUID

class CreateAdvRequest(BaseModel):
    title: str
    price: Decimal
    description: str
    author: str

class CreateAdvResponse(BaseModel):
    id: int

class GetAdvResponse(BaseModel):
    id: int
    title: str
    price: Decimal
    description: Optional[str] = None
    author: str
    created_at: Optional[str] = None

class UpdateAdvRequest(BaseModel):
    title: Optional[str] = None
    price: Optional[Decimal] = None
    description: Optional[str] = None

    # В PATCH можно не присылать цену и заголовок — тогда оставляем их как есть.
    # Если явно прислали null, отклоняем запрос сразу, а не ждём ошибки от БД.
    # Описание не проверяем: его можно очистить через null.
    # Можно было взять exclude_none=True, но он бы молча выкинул все null, и описание нельзя было бы очистить.
    # |это вроде фиксит|
    @field_validator("title", "price")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("Поле нельзя передавать как null")
        return value

class UpdateAdvResponse(BaseModel):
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