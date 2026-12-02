"""SQLite + SQLAlchemy ORM database setup."""

from __future__ import annotations

from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

from backend.config import settings

connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

# Enable SQLite foreign keys for referential integrity
if settings.DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency providing a scoped SQLAlchemy session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _ensure_sqlite_migrations(target_engine) -> None:
    """Safely add new columns to existing SQLite tables without destroying data."""
    if not str(target_engine.url).startswith("sqlite"):
        return
    inspector = inspect(target_engine)
    if "users" in inspector.get_table_names():
        existing_cols = {col["name"] for col in inspector.get_columns("users")}
        with target_engine.begin() as conn:
            if "role" not in existing_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'user'"))
            if "is_premium_member" not in existing_cols:
                conn.execute(text("ALTER TABLE users ADD COLUMN is_premium_member BOOLEAN NOT NULL DEFAULT 0"))


def init_db() -> None:
    """Create all database tables and apply safe additive migrations."""
    from backend import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    _ensure_sqlite_migrations(engine)
