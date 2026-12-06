#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DB_HOST="${DB_HOST:?Defina DB_HOST}"
DB_PORT="${DB_PORT:-5432}"
DB_NAME="${DB_NAME:-universidade_db}"
DB_USER="${DB_ADMIN_USER:?Defina DB_ADMIN_USER com o administrador do RDS}"
DB_PASSWORD="${DB_ADMIN_PASSWORD:?Defina DB_ADMIN_PASSWORD}"
DB_SSLMODE="${DB_SSLMODE:-require}"
APP_PASSWORD="${APP_PASSWORD:?Defina APP_PASSWORD}"
HOP_READER_PASSWORD="${HOP_READER_PASSWORD:?Defina HOP_READER_PASSWORD}"
HOP_ETL_PASSWORD="${HOP_ETL_PASSWORD:?Defina HOP_ETL_PASSWORD}"
RECRIAR="false"
if [[ "${1:-}" == "--recriar" ]]; then RECRIAR="true"; elif [[ $# -gt 0 ]]; then echo "Uso: $0 [--recriar]" >&2; exit 2; fi

export PGPASSWORD="$DB_PASSWORD" PGSSLMODE="$DB_SSLMODE"
PSQL=(psql -X -v ON_ERROR_STOP=1 -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER")
exists="$("${PSQL[@]}" -d "$DB_NAME" -Atqc "SELECT to_regclass('universidade.turma') IS NOT NULL")"
if [[ "$exists" == "t" ]]; then
  if [[ "$RECRIAR" != "true" ]]; then echo "Carga recusada: universidade.turma já existe. Use --recriar conscientemente." >&2; exit 3; fi
  read -r -p "A carga apaga dados da aplicação. Digite exatamente '$DB_NAME' para continuar: " confirm
  [[ "$confirm" == "$DB_NAME" ]] || { echo "Confirmação não confere; nada foi executado." >&2; exit 4; }
fi

"${PSQL[@]}" -d "$DB_NAME" -f "$ROOT/sql/pre_carga.sql"
"${PSQL[@]}" -d "$DB_NAME" -f "$ROOT/sql/universidade.sql"
"${PSQL[@]}" -d "$DB_NAME" -f "$ROOT/sql/pos_carga.sql"
"${PSQL[@]}" -d "$DB_NAME" -v app_pwd="$APP_PASSWORD" -v hop_reader_pwd="$HOP_READER_PASSWORD" -v hop_etl_pwd="$HOP_ETL_PASSWORD" -f "$ROOT/sql/papeis.sql"
unset PGPASSWORD
export PGPASSWORD="$DB_ADMIN_PASSWORD"
dw_exists="$("${PSQL[@]}" -d postgres -Atqc "SELECT 1 FROM pg_database WHERE datname = 'dw_turmas'")"
if [[ "$dw_exists" != "1" ]]; then
  "${PSQL[@]}" -d postgres -f "$ROOT/sql/dw.sql"
else
  echo "dw_turmas já existe; preservado e não foi alterado."
fi
echo "Carga concluída. Guarde as credenciais e não reexecute o script do professor sem confirmação."
