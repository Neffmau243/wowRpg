"""
Fixtures de pytest para pruebas unitarias y de integración.
Usa SQLite en memoria para aislar las pruebas de la BD real.
"""
import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

# ── Configurar secrets de prueba ANTES de importar la app ──────────
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-for-testing-only")
os.environ.setdefault("DB_PASSWORD", "test-password")
os.environ.setdefault("RATE_LIMIT_LOGIN", "1000/minute")     # Sin límite efectivo en tests
os.environ.setdefault("RATE_LIMIT_REGISTRO", "100/minute")  # Sin límite efectivo en tests
os.environ.setdefault("RATE_LIMIT_REFRESH", "100/minute")   # Sin límite efectivo en tests

from app.core.database import Base, get_db
from app.main import app

# ── BD en memoria para pruebas ──────────────────────────────────────
engine_test = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,  # Una sola conexión para toda la BD en memoria
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)


@pytest.fixture(scope="function")
def db_session() -> Session:
    """Crea una sesión de BD limpia por cada prueba."""
    Base.metadata.create_all(bind=engine_test)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine_test)


@pytest.fixture(scope="function")
def client(db_session: Session) -> TestClient:
    """Cliente HTTP de prueba con la BD en memoria inyectada."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)
