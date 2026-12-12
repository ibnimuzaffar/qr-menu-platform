import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "qrtaom.db"
DEFAULT_SQLITE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"


def _get_database_url() -> str:
    raw_url = os.getenv("DATABASE_URL", "").strip()
    if not raw_url:
        return DEFAULT_SQLITE_URL
    for prefix in ("postgres://", "postgresql://", "postgresql+psycopg://"):
        if raw_url.startswith(prefix):
            return "postgresql+psycopg2://" + raw_url[len(prefix) :]
    return raw_url


SQLALCHEMY_DATABASE_URL = _get_database_url()
IS_SQLITE = SQLALCHEMY_DATABASE_URL.startswith("sqlite:")

if IS_SQLITE:
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
    )
else:
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        pool_pre_ping=True,
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
