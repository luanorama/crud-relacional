from psycopg import Connection
from typing import Literal, TypeAlias

from app.constantes import SCHEMA_UNIVERSIDADE
from app.evidencia import Evidencia, GravadorEvidencia
from app.repositorios.base import Linha

TabelaAuxiliar: TypeAlias = Literal["departamento", "disciplina", "semestre"]
PROJECOES = {
    "departamento": ("cod_depto, nome", "cod_depto"),
    "disciplina": ("cod_disc, nome, pre_req, creditos, depto_responsavel", "cod_disc"),
    "semestre": ("ano, semestre, data_inicio, data_fom", "ano, semestre"),
}


def listar_tabela(
    conn: Connection,
    tabela: TabelaAuxiliar,
    limit: int,
    offset: int,
    gravador: GravadorEvidencia | None = None,
) -> list[Linha]:
    projection, order = PROJECOES[tabela]
    sql = f"SELECT {projection} FROM {SCHEMA_UNIVERSIDADE}.{tabela} ORDER BY {order} LIMIT %s OFFSET %s"
    rows = conn.execute(sql, (limit, offset)).fetchall()
    if gravador is not None:
        gravador(Evidencia(
            titulo=f"{tabela}: lista",
            operacao=f"{tabela}_get_lista",
            antes=None,
            comando=sql,
            parametros={"limit": limit, "offset": offset},
            depois=rows,
        ))
    return rows
