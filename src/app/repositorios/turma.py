from app.repositorios.comum import RepositorioSQL


class TurmaRepositorio(RepositorioSQL):
    def __init__(self, conn):
        super().__init__(conn, "turma", ("id_turma",), ("id_turma", "cod_disc", "numero", "ano", "semestre"))
