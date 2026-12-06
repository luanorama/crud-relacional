from typing import Any

from psycopg import Connection

from app.repositorios.base import Chave, Linha
from app.constantes import SCHEMA_UNIVERSIDADE
from app.evidencia import GravadorEvidencia
from app.repositorios.comum import RepositorioSQL

TABELA = "usuario"
CAMPOS = ("cpf", "nome", "data_nascimento", "email", "telefone", "login", "senha")


class UsuarioRepositorio(RepositorioSQL):
    def __init__(self, conn: Connection, gravador: GravadorEvidencia | None = None) -> None:
        super().__init__(conn, TABELA, ("cpf",), CAMPOS, segredos=True, gravador=gravador)

    def _normalizar_chave(self, chave: Chave) -> int:
        return int(chave)

    def _dependentes(self, chave: Chave) -> dict[str, Any]:
        cpf = self._normalizar_chave(self._valores_chave(chave)[0])
        return {
            "professor": self.conn.execute(
                f"SELECT mat_professor, cpf FROM {SCHEMA_UNIVERSIDADE}.professor WHERE cpf = %s",
                (cpf,),
            ).fetchall(),
            "estudante": self.conn.execute(
                f"SELECT mat_estudante, cpf FROM {SCHEMA_UNIVERSIDADE}.estudante WHERE cpf = %s",
                (cpf,),
            ).fetchall(),
        }

    def buscar(self, chave: Chave) -> Linha | None:
        return super().buscar(self._normalizar_chave(chave))

    def atualizar(self, chave: Chave, campos: dict[str, Any]) -> Linha | None:
        return super().atualizar(self._normalizar_chave(chave), campos)

    def remover(self, chave: Chave) -> Linha | None:
        return super().remover(self._normalizar_chave(chave))
