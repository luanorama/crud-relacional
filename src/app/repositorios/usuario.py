from app.repositorios.comum import RepositorioSQL

TABELA = "usuario"
CAMPOS = ("cpf", "nome", "data_nascimento", "email", "telefone", "login", "senha")


class UsuarioRepositorio(RepositorioSQL):
    def __init__(self, conn):
        super().__init__(conn, TABELA, ("cpf",), CAMPOS, segredos=True)

    def buscar(self, chave):
        return super().buscar(int(chave))

    def atualizar(self, chave, campos):
        return super().atualizar(int(chave), campos)

    def remover(self, chave):
        return super().remover(int(chave))
