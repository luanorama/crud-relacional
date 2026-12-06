from typing import Annotated

from fastapi import APIRouter, Depends, status
from psycopg import Connection

from app.db import get_conn
from app.evidencia import GravadorEvidencia, obter_gravador
from app.esquemas import SemestreCriar
from app.repositorios.auxiliares import TabelaAuxiliar, listar_tabela
from app.repositorios.base import Linha
from app.repositorios.semestre import SemestreRepositorio
from app.rotas.comum import Paginacao, obter_paginacao_auxiliares
from app.seguranca import exigir_api_key

router = APIRouter(tags=["auxiliares"], dependencies=[Depends(exigir_api_key)])


def obter_semestre_repositorio(
    conn: Connection = Depends(get_conn),
    gravador: GravadorEvidencia | None = Depends(obter_gravador),
) -> SemestreRepositorio:
    return SemestreRepositorio(conn, gravador)


def _listar_auxiliar(
    tabela: TabelaAuxiliar,
    paginacao: Paginacao,
    conn: Connection,
    gravador: GravadorEvidencia | None,
) -> list[Linha]:
    return listar_tabela(conn, tabela, paginacao.limit, paginacao.offset, gravador)


@router.get("/departamentos", response_model=None)
def departamentos(
    paginacao: Annotated[Paginacao, Depends(obter_paginacao_auxiliares)],
    conn: Connection = Depends(get_conn),
    gravador: GravadorEvidencia | None = Depends(obter_gravador),
) -> list[Linha]:
    return _listar_auxiliar("departamento", paginacao, conn, gravador)


@router.get("/disciplinas", response_model=None)
def disciplinas(
    paginacao: Annotated[Paginacao, Depends(obter_paginacao_auxiliares)],
    conn: Connection = Depends(get_conn),
    gravador: GravadorEvidencia | None = Depends(obter_gravador),
) -> list[Linha]:
    return _listar_auxiliar("disciplina", paginacao, conn, gravador)


@router.get("/semestres", response_model=None)
def semestres(
    paginacao: Annotated[Paginacao, Depends(obter_paginacao_auxiliares)],
    conn: Connection = Depends(get_conn),
    gravador: GravadorEvidencia | None = Depends(obter_gravador),
) -> list[Linha]:
    return _listar_auxiliar("semestre", paginacao, conn, gravador)


@router.post("/semestres", status_code=status.HTTP_201_CREATED, response_model=None)
def criar_semestre(
    body: SemestreCriar,
    repo: SemestreRepositorio = Depends(obter_semestre_repositorio),
) -> Linha:
    return repo.inserir(body.model_dump())
