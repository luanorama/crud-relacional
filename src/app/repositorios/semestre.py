from typing import cast

from psycopg import Connection

from app.constantes import SCHEMA_UNIVERSIDADE
from app.evidencia import GravadorEvidencia
from app.repositorios.base import Linha
from app.repositorios.comum import RepositorioSQL

TABELA = "semestre"
CAMPOS = ("ano", "semestre", "data_inicio", "data_fom")
CHAVE = ("ano", "semestre")


class SemestreRepositorio(RepositorioSQL):
    def __init__(self, conn: Connection, gravador: GravadorEvidencia | None = None) -> None:
        super().__init__(conn, TABELA, CHAVE, CAMPOS, gravador=gravador)

    def inserir(self, dados: Linha) -> Linha:
        colunas = ", ".join(CAMPOS)
        placeholders = ", ".join(["%s"] * len(CAMPOS))
        sql = (
            f"INSERT INTO {SCHEMA_UNIVERSIDADE}.{TABELA} ({colunas}) "
            f"VALUES ({placeholders}) RETURNING {colunas}"
        )
        parametros = tuple(dados[campo] for campo in CAMPOS)
        linha = self.conn.execute(sql, parametros).fetchone()
        self._registrar("post", None, sql, dados, linha)
        return cast(Linha, self._apresentar(linha))
