"""Shared Pytest fixtures for isolated database, ChromaDB, and mocked Ollama tests."""

from collections.abc import Generator
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings
from app.database.connection import Base, create_db_engine, get_db
from app.main import create_app


@pytest.fixture()
def test_settings(tmp_path: Path) -> Settings:
    """Create isolated Settings pointing to temporary directories."""
    db_file = tmp_path / "test.db"
    chroma_dir = tmp_path / "chroma"
    upload_dir = tmp_path / "uploads"
    settings = Settings(
        app_env="test",
        database_url=f"sqlite:///{db_file.as_posix()}",
        chroma_persist_dir=str(chroma_dir),
        chroma_collection_name="test_docs",
        upload_dir=str(upload_dir),
        max_file_size_mb=1,
        chunk_size=200,
        chunk_overlap=40,
    )
    settings.ensure_directories()
    return settings


@pytest.fixture()
def db_session(test_settings: Settings) -> Generator[Session, None, None]:
    """Provide an isolated SQLAlchemy session for each test."""
    engine = create_db_engine(test_settings.database_url)
    from app.models import conversation, document  # noqa: F401

    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=engine, class_=Session
    )
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def client(
    test_settings: Settings, db_session: Session
) -> Generator[TestClient, None, None]:
    """FastAPI TestClient wired to isolated settings and database."""
    app = create_app()

    def _override_settings() -> Settings:
        return test_settings

    def _override_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_settings] = _override_settings
    app.dependency_overrides[get_db] = _override_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

