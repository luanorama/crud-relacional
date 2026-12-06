from dataclasses import dataclass
import os

from dotenv import load_dotenv
from psycopg.conninfo import make_conninfo


def _env_int(nome: str, padrao: int) -> int:
    return int(os.getenv(nome, str(padrao)))


def _env_bool(nome: str, padrao: bool) -> bool:
    return os.getenv(nome, str(padrao)).lower() == "true"


@dataclass(frozen=True)
class Config:
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "universidade_db"
    db_user: str = "app_crud"
    db_password: str = ""
    db_sslmode: str = "require"
    db_connect_timeout: int = 5
    statement_timeout_ms: int = 5000
    pool_min: int = 2
    pool_max: int = 10
    api_key: str = ""
    docs_ativo: bool = False
    max_body_bytes: int = 65536
    evidencias_ativas: bool = False

    @classmethod
    def do_ambiente(cls) -> "Config":
        load_dotenv()
        return cls(
            db_host=os.getenv("DB_HOST", "localhost"),
            db_port=_env_int("DB_PORT", 5432),
            db_name=os.getenv("DB_NAME", "universidade_db"),
            db_user=os.getenv("DB_USER", "app_crud"),
            db_password=os.getenv("DB_PASSWORD", ""),
            db_sslmode=os.getenv("DB_SSLMODE", "require"),
            db_connect_timeout=_env_int("DB_CONNECT_TIMEOUT", 5),
            statement_timeout_ms=_env_int("DB_STATEMENT_TIMEOUT_MS", 5000),
            pool_min=_env_int("POOL_MIN", 2),
            pool_max=_env_int("POOL_MAX", 10),
            api_key=os.getenv("API_KEY", ""),
            docs_ativo=_env_bool("DOCS_ATIVO", False),
            max_body_bytes=_env_int("MAX_BODY_BYTES", 65536),
            evidencias_ativas=_env_bool("EVIDENCIAS_ATIVAS", False),
        )

    def validar(self) -> None:
        if not self.api_key:
            raise RuntimeError("API_KEY precisa estar definida")
        if self.pool_min < 1 or self.pool_max < self.pool_min:
            raise RuntimeError("POOL_MIN/POOL_MAX inválidos")

    @property
    def conninfo(self) -> str:
        return make_conninfo(
            host=self.db_host,
            port=self.db_port,
            dbname=self.db_name,
            user=self.db_user,
            password=self.db_password,
            sslmode=self.db_sslmode,
            connect_timeout=self.db_connect_timeout,
        )


settings = Config.do_ambiente()
