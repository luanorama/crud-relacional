from typing import Annotated

from fastapi import APIRouter, Depends, status
from psycopg import Connection

from app.db import get_conn
from app.evidencia import GravadorEvidencia, obter_gravador
from app.esquemas import ProfessorCriar, ProfessorPatch
from app.repositorios.professor import ProfessorRepositorio
from app.repositorios.base import Linha
from app.repositorios.usuario import UsuarioRepositorio
from app.rotas.comum import Paginacao, obter_paginacao, ou_404
from app.seguranca import exigir_api_key
from app.servicos import criar_professor

router = APIRouter(prefix="/professores", tags=["professores"], dependencies=[Depends(exigir_api_key)])


def obter_professor_repositorio(
    conn: Connection = Depends(get_conn),
    gravador: GravadorEvidencia | None = Depends(obter_gravador),
) -> ProfessorRepositorio:
    return ProfessorRepositorio(conn, gravador)


def obter_usuario_repositorio(
    conn: Connection = Depends(get_conn),
    gravador: GravadorEvidencia | None = Depends(obter_gravador),
) -> UsuarioRepositorio:
    return UsuarioRepositorio(conn, gravador)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=None)
def criar(
    body: ProfessorCriar,
    professor_repo: ProfessorRepositorio = Depends(obter_professor_repositorio),
    usuario_repo: UsuarioRepositorio = Depends(obter_usuario_repositorio),
) -> Linha:
    return criar_professor(body, usuario_repo, professor_repo)


@router.get("", response_model=None)
def listar(
    paginacao: Annotated[Paginacao, Depends(obter_paginacao)],
    departamento: str | None = None,
    repo: ProfessorRepositorio = Depends(obter_professor_repositorio),
) -> list[Linha]:
    return repo.listar({"departamento": departamento}, paginacao.limit, paginacao.offset)


@router.get("/{mat_professor}", response_model=None)
def buscar(
    mat_professor: str, repo: ProfessorRepositorio = Depends(obter_professor_repositorio)
) -> Linha:
    return ou_404(repo.buscar(mat_professor), "Professor não encontrado")


@router.patch("/{mat_professor}", response_model=None)
def atualizar(
    mat_professor: str,
    body: ProfessorPatch,
    repo: ProfessorRepositorio = Depends(obter_professor_repositorio),
) -> Linha:
    changes = body.model_dump(exclude_unset=True)
    return ou_404(repo.atualizar(mat_professor, changes), "Professor não encontrado")


@router.delete("/{mat_professor}", response_model=None)
def remover(
    mat_professor: str, repo: ProfessorRepositorio = Depends(obter_professor_repositorio)
) -> Linha:
    return ou_404(repo.remover(mat_professor), "Professor não encontrado")
