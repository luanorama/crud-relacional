from psycopg import Connection

from app.evidencia import GravadorEvidencia
from app.repositorios.comum import RepositorioSQL


class LecionaRepositorio(RepositorioSQL):
    def __init__(self, conn: Connection, gravador: GravadorEvidencia | None = None) -> None:
        super().__init__(conn, "leciona", ("id_turma", "mat_professor"), ("id_turma", "mat_professor"), gravador=gravador)
