import json
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


ORDER_STATUSES = ("новый", "готовится", "готов", "выдан")
OrderStatus = Literal["новый", "готовится", "готов", "выдан"]


class CafeInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class AdminLoginRequest(BaseModel):
    login: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=1, max_length=200)

    @field_validator("login")
    @classmethod
    def strip_login(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Логин обязателен")
        return cleaned


class AdminLoginResponse(BaseModel):
    token: str
    cafe: CafeInfo


class DishCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    category: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., ge=0)
    description: str | None = Field(default="")
    image_url: str | None = Field(default="")
    is_available: bool = Field(default=True)

    @field_validator("name", "category")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty")
        return cleaned

    @field_validator("description", "image_url", mode="before")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str:
        if value is None:
            return ""
        return str(value).strip()


class DishUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    category: str | None = Field(default=None, min_length=1, max_length=100)
    price: float | None = Field(default=None, ge=0)
    description: str | None = Field(default=None)
    image_url: str | None = Field(default=None)
    is_available: bool | None = Field(default=None)

    @field_validator("name", "category")
    @classmethod
    def strip_optional_required_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty")
        return cleaned

    @field_validator("description", "image_url", mode="before")
    @classmethod
    def normalize_optional_patch_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return str(value).strip()


class DishResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cafe_id: int
    name: str
    category: str
    price: float
    description: str
    image_url: str
    is_available: bool


class CafeMenuResponse(BaseModel):
    cafe: CafeInfo
    dishes: list[DishResponse]


class UploadResponse(BaseModel):
    image_url: str


class OrderItem(BaseModel):
    dish_id: int
    name: str = Field(default="", max_length=200)
    price: float = Field(default=0, ge=0)
    quantity: int = Field(..., ge=1)


class OrderCreate(BaseModel):
    table_number: str | int = Field(...)
    items: list[OrderItem] = Field(..., min_length=1)
    comment: str | None = Field(default="")
    total_price: float | None = Field(default=None, ge=0)

    @field_validator("table_number", mode="before")
    @classmethod
    def normalize_table_number(cls, value: str | int) -> str:
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Номер стола обязателен")
        if len(cleaned) > 50:
            raise ValueError("Номер стола слишком длинный")
        return cleaned

    @field_validator("comment", mode="before")
    @classmethod
    def normalize_comment(cls, value: str | None) -> str:
        if value is None:
            return ""
        return str(value).strip()


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cafe_id: int
    table_number: str
    items: list[OrderItem]
    total_price: float
    comment: str
    status: OrderStatus
    created_at: datetime

    @field_validator("items", mode="before")
    @classmethod
    def parse_items(cls, value: str | list) -> list:
        if isinstance(value, str):
            return json.loads(value)
        return value
