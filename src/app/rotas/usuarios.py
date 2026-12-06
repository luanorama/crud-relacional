from typing import Annotated

from fastapi import APIRouter, Depends, status
from psycopg import Connection

from app.db import get_conn
from app.evidencia import GravadorEvidencia, obter_gravador
from app.esquemas import UsuarioCriar, UsuarioPatch
from app.repositorios.base import Linha
from app.repositorios.usuario import UsuarioRepositorio
from app.rotas.comum import Paginacao, obter_paginacao, ou_404
from app.seguranca import exigir_api_key

router = APIRouter(prefix="/usuarios", tags=["usuarios"], dependencies=[Depends(exigir_api_key)])


def obter_usuario_repositorio(
    conn: Connection = Depends(get_conn),
    gravador: GravadorEvidencia | None = Depends(obter_gravador),
) -> UsuarioRepositorio:
    return UsuarioRepositorio(conn, gravador)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=None)
def criar(body: UsuarioCriar, repo: UsuarioRepositorio = Depends(obter_usuario_repositorio)) -> Linha:
    return repo.inserir(body.model_dump())


@router.get("", response_model=None)
def listar(
    paginacao: Annotated[Paginacao, Depends(obter_paginacao)],
    repo: UsuarioRepositorio = Depends(obter_usuario_repositorio),
) -> list[Linha]:
    return repo.listar({}, paginacao.limit, paginacao.offset)


@router.get("/{cpf}", response_model=None)
def buscar(cpf: str, repo: UsuarioRepositorio = Depends(obter_usuario_repositorio)) -> Linha:
    return ou_404(repo.buscar(cpf), "Usuário não encontrado")


@router.patch("/{cpf}", response_model=None)
def atualizar(
    cpf: str,
    body: UsuarioPatch,
    repo: UsuarioRepositorio = Depends(obter_usuario_repositorio),
) -> Linha:
    linha = repo.atualizar(cpf, body.model_dump(exclude_unset=True))
    return ou_404(linha, "Usuário não encontrado")


@router.delete("/{cpf}", response_model=None)
def remover(cpf: str, repo: UsuarioRepositorio = Depends(obter_usuario_repositorio)) -> Linha:
    return ou_404(repo.remover(cpf), "Usuário não encontrado")
