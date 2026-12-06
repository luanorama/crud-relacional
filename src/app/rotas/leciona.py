from typing import Annotated

from fastapi import APIRouter, Depends, status
from psycopg import Connection

from app.db import get_conn
from app.evidencia import GravadorEvidencia, obter_gravador
from app.esquemas import LecionaCriar, LecionaPatch
from app.repositorios.leciona import LecionaRepositorio
from app.repositorios.base import Linha
from app.rotas.comum import Paginacao, obter_paginacao, ou_404
from app.seguranca import exigir_api_key

router = APIRouter(prefix="/leciona", tags=["leciona"], dependencies=[Depends(exigir_api_key)])


def obter_leciona_repositorio(
    conn: Connection = Depends(get_conn),
    gravador: GravadorEvidencia | None = Depends(obter_gravador),
) -> LecionaRepositorio:
    return LecionaRepositorio(conn, gravador)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=None)
def criar(body: LecionaCriar, repo: LecionaRepositorio = Depends(obter_leciona_repositorio)) -> Linha:
    return repo.inserir(body.model_dump())


@router.get("", response_model=None)
def listar(
    paginacao: Annotated[Paginacao, Depends(obter_paginacao)],
    id_turma: int | None = None,
    mat_professor: str | None = None,
    repo: LecionaRepositorio = Depends(obter_leciona_repositorio),
) -> list[Linha]:
    filtros = {"id_turma": id_turma, "mat_professor": mat_professor}
    return repo.listar(filtros, paginacao.limit, paginacao.offset)


@router.get("/{id_turma}/{mat_professor}", response_model=None)
def buscar(
    id_turma: int,
    mat_professor: str,
    repo: LecionaRepositorio = Depends(obter_leciona_repositorio),
) -> Linha:
    chave = (id_turma, mat_professor)
    return ou_404(repo.buscar(chave), "Vínculo de leciona não encontrado")


@router.patch("/{id_turma}/{mat_professor}", response_model=None)
def atualizar(
    id_turma: int,
    mat_professor: str,
    body: LecionaPatch,
    repo: LecionaRepositorio = Depends(obter_leciona_repositorio),
) -> Linha:
    chave = (id_turma, mat_professor)
    linha = repo.atualizar(chave, body.model_dump(exclude_unset=True))
    return ou_404(linha, "Vínculo de leciona não encontrado")


@router.delete("/{id_turma}/{mat_professor}", response_model=None)
def remover(
    id_turma: int,
    mat_professor: str,
    repo: LecionaRepositorio = Depends(obter_leciona_repositorio),
) -> Linha:
    chave = (id_turma, mat_professor)
    return ou_404(repo.remover(chave), "Vínculo de leciona não encontrado")
