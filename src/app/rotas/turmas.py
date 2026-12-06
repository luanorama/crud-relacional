from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.db import get_conn
from app.esquemas import TurmaCriar, TurmaPatch
from app.repositorios.turma import TurmaRepositorio
from app.seguranca import exigir_api_key

router = APIRouter(prefix="/turmas", tags=["turmas"], dependencies=[Depends(exigir_api_key)])


@router.post("", status_code=status.HTTP_201_CREATED)
def criar(body: TurmaCriar, conn=Depends(get_conn)):
    return TurmaRepositorio(conn).inserir(body.model_dump(exclude_none=True))


@router.get("")
def listar(ano: int | None = None, semestre: int | None = None, cod_disc: str | None = None,
           limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), conn=Depends(get_conn)):
    return TurmaRepositorio(conn).listar({"ano": ano, "semestre": semestre, "cod_disc": cod_disc}, limit, offset)


@router.get("/{id_turma}")
def buscar(id_turma: int, conn=Depends(get_conn)):
    row = TurmaRepositorio(conn).buscar(id_turma)
    if row is None:
        raise HTTPException(404, "Turma não encontrada")
    return row


@router.patch("/{id_turma}")
def atualizar(id_turma: int, body: TurmaPatch, conn=Depends(get_conn)):
    row = TurmaRepositorio(conn).atualizar(id_turma, body.model_dump(exclude_unset=True))
    if row is None:
        raise HTTPException(404, "Turma não encontrada")
    return row


@router.delete("/{id_turma}")
def remover(id_turma: int, conn=Depends(get_conn)):
    row = TurmaRepositorio(conn).remover(id_turma)
    if row is None:
        raise HTTPException(404, "Turma não encontrada")
    return row
