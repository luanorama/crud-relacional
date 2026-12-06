from typing import Any

from psycopg import Connection

from app.constantes import SCHEMA_UNIVERSIDADE
from app.evidencia import GravadorEvidencia
from app.repositorios.base import Chave
from app.repositorios.comum import RepositorioSQL


class TurmaRepositorio(RepositorioSQL):
    def __init__(self, conn: Connection, gravador: GravadorEvidencia | None = None) -> None:
        super().__init__(conn, "turma", ("id_turma",), ("id_turma", "cod_disc", "numero", "ano", "semestre"), gravador=gravador)

    def _dependentes(self, chave: Chave) -> dict[str, Any]:
        id_turma = self._valores_chave(chave)[0]
        return {
            "leciona": self.conn.execute(
                f"SELECT id_turma, mat_professor FROM {SCHEMA_UNIVERSIDADE}.leciona WHERE id_turma = %s",
                (id_turma,),
            ).fetchall(),
            "cursa": self.conn.execute(
                f"SELECT mat_estudante, id_turma, nota FROM {SCHEMA_UNIVERSIDADE}.cursa WHERE id_turma = %s",
                (id_turma,),
            ).fetchall(),
        }
