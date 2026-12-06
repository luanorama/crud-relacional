"""Executa a consulta EXPLAIN preparada para a busca por PK."""
import os
from pathlib import Path

import psycopg


def main() -> None:
    sql = (Path(__file__).resolve().parents[1] / "sql" / "explain_busca_pk.sql").read_text(encoding="utf-8")
    with psycopg.connect(os.environ["DATABASE_URL"], sslmode=os.getenv("DB_SSLMODE", "require")) as conn:
        for (line,) in conn.execute(sql).fetchall():
            print(line)


if __name__ == "__main__":
    main()
