# app/schemas.py
from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Optional
from decimal import Decimal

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

