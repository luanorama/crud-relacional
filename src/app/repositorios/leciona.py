from app.repositorios.comum import RepositorioSQL


class LecionaRepositorio(RepositorioSQL):
    def __init__(self, conn):
        super().__init__(conn, "leciona", ("id_turma", "mat_professor"), ("id_turma", "mat_professor"))
