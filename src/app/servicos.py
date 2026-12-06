from app.esquemas import ProfessorCriar
from app.repositorios.base import Linha
from app.repositorios.professor import ProfessorRepositorio
from app.repositorios.usuario import UsuarioRepositorio
from fastapi import HTTPException


def criar_professor(
    body: ProfessorCriar,
    usuario_repo: UsuarioRepositorio,
    professor_repo: ProfessorRepositorio,
) -> Linha:
    dados = body.model_dump(exclude={"usuario"})
    if body.usuario is not None:
        if body.cpf is not None:
            raise HTTPException(422, "Informe cpf ou usuario aninhado, não ambos")
        usuario = usuario_repo.inserir(body.usuario.model_dump())
        dados["cpf"] = usuario["cpf"]
    return professor_repo.inserir(dados)
