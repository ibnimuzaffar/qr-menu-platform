import json
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import DEFAULT_THEME_CONFIG


ORDER_STATUSES = ("новый", "готовится", "готов", "выдан")
OrderStatus = Literal["новый", "готовится", "готов", "выдан"]


class ThemeConfig(BaseModel):
    accent_color: str = Field(default=DEFAULT_THEME_CONFIG["accent_color"], max_length=30)
    bg_color: str = Field(default=DEFAULT_THEME_CONFIG["bg_color"], max_length=30)
    card_bg: str = Field(default=DEFAULT_THEME_CONFIG["card_bg"], max_length=30)
    hero_image: str = Field(default=DEFAULT_THEME_CONFIG["hero_image"], max_length=500)
    subtitle: str = Field(default=DEFAULT_THEME_CONFIG["subtitle"], max_length=300)


class ThemeConfigUpdate(BaseModel):
    accent_color: str | None = Field(default=None, max_length=30)
    bg_color: str | None = Field(default=None, max_length=30)
    card_bg: str | None = Field(default=None, max_length=30)
    hero_image: str | None = Field(default=None, max_length=500)
    subtitle: str | None = Field(default=None, max_length=300)

    @field_validator("accent_color", "bg_color", "card_bg", "hero_image", "subtitle", mode="before")
    @classmethod
    def normalize_theme_field(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return str(value).strip()


class CafeInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    theme_config: ThemeConfig = Field(default_factory=ThemeConfig)

    @field_validator("theme_config", mode="before")
    @classmethod
    def parse_theme_config(cls, value: str | dict | ThemeConfig | None) -> dict:
        merged = dict(DEFAULT_THEME_CONFIG)
        if isinstance(value, ThemeConfig):
            return value.model_dump()
        if isinstance(value, str):
            raw = value.strip()
            if raw:
                try:
                    parsed = json.loads(raw)
                    if isinstance(parsed, dict):
                        for key in merged:
                            if key in parsed and parsed[key] is not None:
                                merged[key] = str(parsed[key])
                except json.JSONDecodeError:
                    pass
        elif isinstance(value, dict):
            for key in merged:
                if key in value and value[key] is not None:
                    merged[key] = str(value[key])
        return merged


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
