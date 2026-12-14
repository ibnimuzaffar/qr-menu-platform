import json
from contextlib import asynccontextmanager
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps, UnidentifiedImageError
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.auth import create_access_token, get_current_cafe, verify_password
from app.database import BASE_DIR, Base, SessionLocal, engine, get_db
from app.models import DEFAULT_THEME_CONFIG, DEFAULT_THEME_CONFIG_JSON, Cafe, Dish, Order
from app.seed import seed_initial_data
from app.schemas import (
    AdminLoginRequest,
    AdminLoginResponse,
    CafeInfo,
    CafeMenuResponse,
    DishCreate,
    DishResponse,
    DishUpdate,
    OrderCreate,
    OrderResponse,
    OrderStatusUpdate,
    ThemeConfigUpdate,
    UploadResponse,
)

UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
FRONTEND_DIR = BASE_DIR / "frontend"

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}
CONTENT_TYPE_TO_EXT = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
    "image/avif": ".avif",
}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_IMAGE_SIDE = 1200
WEBP_QUALITY = 82


def _optimize_image_to_webp(content: bytes) -> bytes:
    """Fixes EXIF orientation, caps longest side at 1200px, and encodes as WebP."""
    try:
        with Image.open(BytesIO(content)) as raw_img:
            img = ImageOps.exif_transpose(raw_img)
            if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                img = img.convert("RGBA")
            elif img.mode != "RGB":
                img = img.convert("RGB")

            if max(img.size) > MAX_IMAGE_SIDE:
                img.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE), Image.Resampling.LANCZOS)

            output = BytesIO()
            img.save(output, format="WEBP", quality=WEBP_QUALITY, method=4)
            return output.getvalue()
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or corrupted image file.",
        ) from exc


def _ensure_cafe_theme_column() -> None:
    """Adds theme_config column to existing cafes table if missing (SQLite & PostgreSQL)."""
    inspector = inspect(engine)
    if not inspector.has_table("cafes"):
        return
    cols = [col["name"] for col in inspector.get_columns("cafes")]
    with engine.begin() as conn:
        if "theme_config" not in cols:
            conn.execute(text("ALTER TABLE cafes ADD COLUMN theme_config TEXT NOT NULL DEFAULT ''"))
        conn.execute(
            text("UPDATE cafes SET theme_config = :default_json WHERE theme_config IS NULL OR theme_config = ''"),
            {"default_json": DEFAULT_THEME_CONFIG_JSON},
        )


@asynccontextmanager
async def lifespan(_: FastAPI):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    _ensure_cafe_theme_column()
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()
    yield


app = FastAPI(title="QRtaom API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


def _get_cafe_by_slug(slug: str, db: Session) -> Cafe:
    cafe = db.query(Cafe).filter(Cafe.slug == slug).first()
    if cafe is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Кафе не найдено",
        )
    return cafe


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "QRtaom API"}


@app.post("/api/admin/login", response_model=AdminLoginResponse)
def admin_login(payload: AdminLoginRequest, db: Session = Depends(get_db)):
    cafe = db.query(Cafe).filter(Cafe.admin_login == payload.login).first()
    if cafe is None or not verify_password(payload.password, cafe.admin_password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль",
        )

    token = create_access_token(cafe.id, cafe.slug)
    return AdminLoginResponse(
        token=token,
        cafe=CafeInfo.model_validate(cafe),
    )


@app.patch("/api/admin/theme", response_model=CafeInfo)
def update_cafe_theme(
    payload: ThemeConfigUpdate,
    current_cafe: Cafe = Depends(get_current_cafe),
    db: Session = Depends(get_db),
):
    merged = dict(DEFAULT_THEME_CONFIG)
    if current_cafe.theme_config:
        try:
            existing = json.loads(current_cafe.theme_config)
            if isinstance(existing, dict):
                for key in merged:
                    if key in existing and existing[key] is not None:
                        merged[key] = str(existing[key])
        except json.JSONDecodeError:
            pass

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        if value is not None:
            merged[key] = value

    current_cafe.theme_config = json.dumps(merged, ensure_ascii=False)
    db.commit()
    db.refresh(current_cafe)
    return CafeInfo.model_validate(current_cafe)


@app.get("/api/c/{slug}/menu", response_model=CafeMenuResponse)
def get_cafe_menu(slug: str, db: Session = Depends(get_db)):
    cafe = _get_cafe_by_slug(slug, db)
    dishes = (
        db.query(Dish)
        .filter(Dish.cafe_id == cafe.id, Dish.is_available.is_(True))
        .order_by(Dish.id.desc())
        .all()
    )
    return CafeMenuResponse(
        cafe=CafeInfo.model_validate(cafe),
        dishes=dishes,
    )


@app.get("/dishes", response_model=list[DishResponse])
def get_dishes(
    current_cafe: Cafe = Depends(get_current_cafe),
    db: Session = Depends(get_db),
):
    return (
        db.query(Dish)
        .filter(Dish.cafe_id == current_cafe.id)
        .order_by(Dish.id.desc())
        .all()
    )


@app.post("/dishes", response_model=DishResponse, status_code=status.HTTP_201_CREATED)
def create_dish(
    payload: DishCreate,
    current_cafe: Cafe = Depends(get_current_cafe),
    db: Session = Depends(get_db),
):
    dish = Dish(
        cafe_id=current_cafe.id,
        name=payload.name,
        category=payload.category,
        price=payload.price,
        description=payload.description or "",
        image_url=payload.image_url or "",
        is_available=payload.is_available,
    )
    db.add(dish)
    db.commit()
    db.refresh(dish)
    return dish


@app.post("/upload", response_model=UploadResponse)
async def upload_image(
    file: UploadFile = File(...),
    _: Cafe = Depends(get_current_cafe),
):
    original_name = Path(file.filename or "").name
    ext = Path(original_name).suffix.lower()
    content_type = (file.content_type or "").lower()

    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        ext = CONTENT_TYPE_TO_EXT.get(content_type, "")

    if not ext or (content_type and not content_type.startswith("image/")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only image files (.jpg, .jpeg, .png, .webp, .gif, .avif) are supported.",
        )

    content = await file.read()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Image size must not exceed 10 MB.",
        )

    optimized_bytes = _optimize_image_to_webp(content)
    filename = f"{uuid4().hex}.webp"
    destination = UPLOAD_DIR / filename
    destination.write_bytes(optimized_bytes)

    return UploadResponse(image_url=f"/uploads/{filename}")


def _get_cafe_dish(dish_id: int, cafe_id: int, db: Session) -> Dish:
    dish = (
        db.query(Dish)
        .filter(Dish.id == dish_id, Dish.cafe_id == cafe_id)
        .first()
    )
    if dish is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dish not found",
        )
    return dish


def _cleanup_unused_upload(image_url: str, db: Session) -> None:
    if not image_url or not image_url.startswith("/uploads/"):
        return
    still_used = db.query(Dish).filter(Dish.image_url == image_url).first()
    if not still_used:
        file_path = UPLOAD_DIR / Path(image_url).name
        if file_path.is_file():
            file_path.unlink(missing_ok=True)


@app.patch("/dishes/{dish_id}", response_model=DishResponse)
def update_dish(
    dish_id: int,
    payload: DishUpdate,
    current_cafe: Cafe = Depends(get_current_cafe),
    db: Session = Depends(get_db),
):
    dish = _get_cafe_dish(dish_id, current_cafe.id, db)
    old_image_url = dish.image_url

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        if value is not None:
            setattr(dish, field, value)

    db.commit()
    db.refresh(dish)

    if old_image_url != dish.image_url:
        _cleanup_unused_upload(old_image_url, db)

    return dish


@app.delete("/dishes/{dish_id}")
def delete_dish(
    dish_id: int,
    current_cafe: Cafe = Depends(get_current_cafe),
    db: Session = Depends(get_db),
):
    dish = _get_cafe_dish(dish_id, current_cafe.id, db)

    image_url = dish.image_url
    db.delete(dish)
    db.commit()

    _cleanup_unused_upload(image_url, db)

    return {"detail": "Dish deleted", "id": dish_id}


@app.post("/api/c/{slug}/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(slug: str, payload: OrderCreate, db: Session = Depends(get_db)):
    cafe = _get_cafe_by_slug(slug, db)
    dish_ids = {item.dish_id for item in payload.items}
    dishes_by_id = {
        dish.id: dish
        for dish in db.query(Dish)
        .filter(Dish.cafe_id == cafe.id, Dish.id.in_(dish_ids))
        .all()
    }

    normalized_items = []
    total_price = 0.0

    for item in payload.items:
        dish = dishes_by_id.get(item.dish_id)
        if dish is not None:
            item_name = dish.name
            item_price = float(dish.price)
        else:
            item_name = item.name.strip()
            item_price = float(item.price)
            if not item_name:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Блюдо с id={item.dish_id} не найдено",
                )

        normalized_items.append(
            {
                "dish_id": item.dish_id,
                "name": item_name,
                "price": item_price,
                "quantity": item.quantity,
            }
        )
        total_price += item_price * item.quantity

    order = Order(
        cafe_id=cafe.id,
        table_number=payload.table_number,
        items=json.dumps(normalized_items, ensure_ascii=False),
        total_price=round(total_price, 2),
        comment=payload.comment or "",
        status="новый",
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@app.get("/orders", response_model=list[OrderResponse])
def get_orders(
    current_cafe: Cafe = Depends(get_current_cafe),
    db: Session = Depends(get_db),
):
    return (
        db.query(Order)
        .filter(Order.cafe_id == current_cafe.id)
        .order_by(Order.created_at.desc(), Order.id.desc())
        .all()
    )


@app.patch("/orders/{order_id}", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdate,
    current_cafe: Cafe = Depends(get_current_cafe),
    db: Session = Depends(get_db),
):
    order = (
        db.query(Order)
        .filter(Order.id == order_id, Order.cafe_id == current_cafe.id)
        .first()
    )
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заказ не найден",
        )

    order.status = payload.status
    db.commit()
    db.refresh(order)
    return order


if FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
