import json
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

DEFAULT_THEME_CONFIG: dict[str, str] = {
    "accent_color": "#7D766E",
    "bg_color": "#FFFFFF",
    "card_bg": "#F9F9F9",
    "hero_image": "",
    "subtitle": "Ежедневно: 09:00 – 23:00",
}
DEFAULT_THEME_CONFIG_JSON = json.dumps(DEFAULT_THEME_CONFIG, ensure_ascii=False)


class Cafe(Base):
    __tablename__ = "cafes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    admin_login: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    admin_password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    theme_config: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default=DEFAULT_THEME_CONFIG_JSON,
    )

    dishes: Mapped[list["Dish"]] = relationship("Dish", back_populates="cafe", cascade="all, delete-orphan")
    orders: Mapped[list["Order"]] = relationship("Order", back_populates="cafe", cascade="all, delete-orphan")


class Dish(Base):
    __tablename__ = "dishes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    cafe_id: Mapped[int] = mapped_column(Integer, ForeignKey("cafes.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    image_url: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    is_available: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    cafe: Mapped["Cafe"] = relationship("Cafe", back_populates="dishes")


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    cafe_id: Mapped[int] = mapped_column(Integer, ForeignKey("cafes.id"), nullable=False, index=True)
    table_number: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    items: Mapped[str] = mapped_column(Text, nullable=False)
    total_price: Mapped[float] = mapped_column(Float, nullable=False)
    comment: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="новый", index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    cafe: Mapped["Cafe"] = relationship("Cafe", back_populates="orders")
