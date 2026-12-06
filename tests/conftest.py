import os
from pathlib import Path
import sys
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

os.environ.setdefault("DB_HOST", "localhost")
os.environ.setdefault("DB_PORT", "55432")
os.environ.setdefault("DB_NAME", "universidade_db")
os.environ.setdefault("DB_USER", "app_crud")
os.environ.setdefault("DB_PASSWORD", "app_test")
os.environ.setdefault("DB_SSLMODE", "disable")
os.environ.setdefault("API_KEY", "test-api-key")
os.environ.setdefault("DOCS_ATIVO", "true")

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth():
    return {"X-API-Key": os.environ["API_KEY"]}
