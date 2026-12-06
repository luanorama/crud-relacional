import os
from pathlib import Path
import secrets
import sys
from collections.abc import Callable

import psycopg
from psycopg import Connection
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


@pytest.fixture
def db_conn() -> Callable[..., Connection]:
    def connect(user: str | None = None, password: str | None = None) -> Connection:
        return psycopg.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "55432"),
            dbname=os.getenv("DB_NAME", "universidade_db"),
            user=user or os.getenv("DB_USER", "app_crud"),
            password=password or os.getenv("DB_PASSWORD", "app_test"),
            sslmode=os.getenv("DB_SSLMODE", "disable"),
        )

    return connect


@pytest.fixture
def cpf_unico() -> Callable[..., str]:
    def gerar(base: int = 70_000_000_000) -> str:
        return str(base + secrets.randbelow(999_999_999))

    return gerar
