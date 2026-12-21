# app/schemas.py
from pydantic import BaseModel, field_validator
from typing import Optional
from decimal import Decimal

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

