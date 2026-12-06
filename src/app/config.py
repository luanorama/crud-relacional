from dataclasses import dataclass
import os

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    db_host: str = os.getenv("DB_HOST", "localhost")
    db_port: int = int(os.getenv("DB_PORT", "5432"))
    db_name: str = os.getenv("DB_NAME", "universidade_db")
    db_user: str = os.getenv("DB_USER", "app_crud")
    db_password: str = os.getenv("DB_PASSWORD", "")
    db_sslmode: str = os.getenv("DB_SSLMODE", "require")
    db_connect_timeout: int = int(os.getenv("DB_CONNECT_TIMEOUT", "5"))
    statement_timeout_ms: int = int(os.getenv("DB_STATEMENT_TIMEOUT_MS", "5000"))
    pool_min: int = int(os.getenv("POOL_MIN", "2"))
    pool_max: int = int(os.getenv("POOL_MAX", "10"))
    api_key: str = os.getenv("API_KEY", "")
    docs_ativo: bool = os.getenv("DOCS_ATIVO", "false").lower() == "true"
    max_body_bytes: int = int(os.getenv("MAX_BODY_BYTES", "65536"))
    evidencias_ativas: bool = os.getenv("EVIDENCIAS_ATIVAS", "false").lower() == "true"

    @property
    def conninfo(self) -> str:
        from psycopg.conninfo import make_conninfo
        return make_conninfo(
            host=self.db_host, port=self.db_port, dbname=self.db_name,
            user=self.db_user, password=self.db_password,
            sslmode=self.db_sslmode, connect_timeout=self.db_connect_timeout,
        )


settings = Config()
