from psycopg import Connection
from app.config import settings


def listar(conn: Connection, tabela: str, campos: str, chave: str, limit: int, offset: int):
    allowlist = {"departamento": ("cod_depto, nome", "cod_depto"), "disciplina": ("cod_disc, nome, pre_req, creditos, depto_responsavel", "cod_disc"), "semestre": ("ano, semestre, data_inicio, data_fom", "ano, semestre")}
    projection, order = allowlist[tabela]
    sql = f"SELECT {projection} FROM universidade.{tabela} ORDER BY {order} LIMIT %s OFFSET %s"
    rows = conn.execute(sql, (limit, offset)).fetchall()
    if settings.evidencias_ativas:
        from app.evidencia import gravar
        gravar(f"{tabela}: lista", f"{tabela}_get_lista", None, sql, {"limit": limit, "offset": offset}, rows)
    return rows
