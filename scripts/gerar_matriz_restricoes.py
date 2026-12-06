"""Gera uma matriz das colunas e restrições do catálogo PostgreSQL."""
import os
from pathlib import Path

import psycopg

SQL_CONSTRAINTS = """
SELECT conrelid::regclass AS tabela, conname, contype, pg_get_constraintdef(oid) AS definicao
FROM pg_constraint WHERE connamespace = 'universidade'::regnamespace ORDER BY 1, 3, 2
"""
SQL_COLUMNS = """
SELECT table_name, column_name, data_type, udt_name, is_nullable, column_default
FROM information_schema.columns WHERE table_schema = 'universidade' ORDER BY table_name, ordinal_position
"""


def main() -> None:
    conn = psycopg.connect(os.environ["DATABASE_URL"], sslmode=os.getenv("DB_SSLMODE", "require"))
    with conn, conn.cursor() as cur:
        cur.execute(SQL_CONSTRAINTS)
        constraints = cur.fetchall()
        cur.execute(SQL_COLUMNS)
        columns = cur.fetchall()
    out = ["# Matriz de restrições do schema `universidade`", "", "Gerada do catálogo PostgreSQL; execute `python scripts/gerar_matriz_restricoes.py` após a carga.", "", "## Colunas", "", "| Tabela | Coluna | Tipo | UDT | Nulo? | Default |", "|---|---|---|---|---|---|"]
    out.extend("| " + " | ".join("" if v is None else str(v).replace("|", "\\|") for v in row) + " |" for row in columns)
    out += ["", "## Restrições", "", "| Tabela | Nome | Tipo | Definição |", "|---|---|---|---|"]
    out.extend("| " + " | ".join(str(v).replace("|", "\\|") for v in row) + " |" for row in constraints)
    target = Path(__file__).resolve().parents[1] / "docs" / "matriz_restricoes.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
