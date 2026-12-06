from typing import Annotated

from fastapi import APIRouter, Depends, status
from psycopg import Connection

from app.db import get_conn
from app.evidencia import GravadorEvidencia, obter_gravador
from app.esquemas import TurmaCriar, TurmaPatch
from app.repositorios.turma import TurmaRepositorio
from app.repositorios.base import Linha
from app.rotas.comum import Paginacao, obter_paginacao, ou_404
from app.seguranca import exigir_api_key

router = APIRouter(prefix="/turmas", tags=["turmas"], dependencies=[Depends(exigir_api_key)])


def obter_turma_repositorio(
    conn: Connection = Depends(get_conn),
    gravador: GravadorEvidencia | None = Depends(obter_gravador),
) -> TurmaRepositorio:
    return TurmaRepositorio(conn, gravador)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=None)
def criar(body: TurmaCriar, repo: TurmaRepositorio = Depends(obter_turma_repositorio)) -> Linha:
    return repo.inserir(body.model_dump(exclude_none=True))


@router.get("", response_model=None)
def listar(
    paginacao: Annotated[Paginacao, Depends(obter_paginacao)],
    ano: int | None = None,
    semestre: int | None = None,
    cod_disc: str | None = None,
    repo: TurmaRepositorio = Depends(obter_turma_repositorio),
) -> list[Linha]:
    filtros = {"ano": ano, "semestre": semestre, "cod_disc": cod_disc}
    return repo.listar(filtros, paginacao.limit, paginacao.offset)


@router.get("/{id_turma}", response_model=None)
def buscar(id_turma: int, repo: TurmaRepositorio = Depends(obter_turma_repositorio)) -> Linha:
    return ou_404(repo.buscar(id_turma), "Turma não encontrada")


@router.patch("/{id_turma}", response_model=None)
def atualizar(
    id_turma: int,
    body: TurmaPatch,
    repo: TurmaRepositorio = Depends(obter_turma_repositorio),
) -> Linha:
    linha = repo.atualizar(id_turma, body.model_dump(exclude_unset=True))
    return ou_404(linha, "Turma não encontrada")


@router.delete("/{id_turma}", response_model=None)
def remover(id_turma: int, repo: TurmaRepositorio = Depends(obter_turma_repositorio)) -> Linha:
    return ou_404(repo.remover(id_turma), "Turma não encontrada")
