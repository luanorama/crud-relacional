from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.db import get_conn
from app.esquemas import LecionaCriar, LecionaPatch
from app.repositorios.leciona import LecionaRepositorio
from app.seguranca import exigir_api_key

router = APIRouter(prefix="/leciona", tags=["leciona"], dependencies=[Depends(exigir_api_key)])


@router.post("", status_code=status.HTTP_201_CREATED)
def criar(body: LecionaCriar, conn=Depends(get_conn)):
    return LecionaRepositorio(conn).inserir(body.model_dump())


@router.get("")
def listar(id_turma: int | None = None, mat_professor: str | None = None,
           limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), conn=Depends(get_conn)):
    return LecionaRepositorio(conn).listar({"id_turma": id_turma, "mat_professor": mat_professor}, limit, offset)


@router.get("/{id_turma}/{mat_professor}")
def buscar(id_turma: int, mat_professor: str, conn=Depends(get_conn)):
    row = LecionaRepositorio(conn).buscar((id_turma, mat_professor))
    if row is None:
        raise HTTPException(404, "Vínculo de leciona não encontrado")
    return row


@router.patch("/{id_turma}/{mat_professor}")
def atualizar(id_turma: int, mat_professor: str, body: LecionaPatch, conn=Depends(get_conn)):
    row = LecionaRepositorio(conn).atualizar((id_turma, mat_professor), body.model_dump(exclude_unset=True))
    if row is None:
        raise HTTPException(404, "Vínculo de leciona não encontrado")
    return row


@router.delete("/{id_turma}/{mat_professor}")
def remover(id_turma: int, mat_professor: str, conn=Depends(get_conn)):
    row = LecionaRepositorio(conn).remover((id_turma, mat_professor))
    if row is None:
        raise HTTPException(404, "Vínculo de leciona não encontrado")
    return row
