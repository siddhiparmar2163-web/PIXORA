"""Pytest fixtures for isolated database, storage, and FastAPI TestClient."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Force Demo Mode and isolated test config before importing app
os.environ["AI_PROVIDER"] = "demo"
os.environ["GEMINI_API_KEY"] = ""
os.environ["OPENAI_API_KEY"] = ""

from backend.database import Base, get_db  # noqa: E402
from backend.main import app  # noqa: E402
from backend.rate_limit import rate_limiter  # noqa: E402
from backend.services.template_seed import seed_marketplace_catalog  # noqa: E402


@pytest.fixture()
def client(tmp_path: Path):
    db_file = tmp_path / "test_pixora.db"
    engine = create_engine(f"sqlite:///{db_file.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    seed_db = TestingSessionLocal()
    try:
        seed_marketplace_catalog(seed_db)
    finally:
        seed_db.close()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    rate_limiter.clear()

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
    engine.dispose()
