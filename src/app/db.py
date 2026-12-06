from collections.abc import Iterator

from fastapi import Request
from psycopg import Connection
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config import settings


def open_pool() -> ConnectionPool:
    settings.validar()
    pool = ConnectionPool(
        conninfo=settings.conninfo,
        min_size=settings.pool_min,
        max_size=settings.pool_max,
        kwargs={"row_factory": dict_row, "autocommit": False},
        open=False,
    )
    pool.open(wait=True, timeout=settings.db_connect_timeout)
    return pool


def get_conn(request: Request) -> Iterator[Connection]:
    pool: ConnectionPool = request.app.state.pool
    with pool.connection() as conn:
        with conn.transaction():
            conn.execute("SELECT set_config('statement_timeout', %s, true)", (f"{settings.statement_timeout_ms}ms",))
            yield conn
