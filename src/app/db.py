from collections.abc import Generator

from fastapi import Request
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config import settings


def open_pool() -> ConnectionPool:
    if not settings.api_key:
        raise RuntimeError("API_KEY precisa estar definida")
    if settings.pool_min < 1 or settings.pool_max < settings.pool_min:
        raise RuntimeError("POOL_MIN/POOL_MAX inválidos")
    pool = ConnectionPool(
        conninfo=settings.conninfo,
        min_size=settings.pool_min,
        max_size=settings.pool_max,
        kwargs={"row_factory": dict_row, "autocommit": False},
        open=False,
    )
    pool.open(wait=True, timeout=settings.db_connect_timeout)
    return pool


def get_conn(request: Request) -> Generator:
    pool: ConnectionPool = request.app.state.pool
    with pool.connection() as conn:
        with conn.transaction():
            conn.execute("SELECT set_config('statement_timeout', %s, true)", (f"{settings.statement_timeout_ms}ms",))
            yield conn
