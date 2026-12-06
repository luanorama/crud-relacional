from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.db import get_conn
from app.esquemas import UsuarioCriar, UsuarioPatch
from app.repositorios.usuario import UsuarioRepositorio
from app.seguranca import exigir_api_key

router = APIRouter(prefix="/usuarios", tags=["usuarios"], dependencies=[Depends(exigir_api_key)])


@router.post("", status_code=status.HTTP_201_CREATED)
def criar(body: UsuarioCriar, conn=Depends(get_conn)):
    return UsuarioRepositorio(conn).inserir(body.model_dump())


@router.get("")
def listar(limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), conn=Depends(get_conn)):
    return UsuarioRepositorio(conn).listar({}, limit, offset)


@router.get("/{cpf}")
def buscar(cpf: str, conn=Depends(get_conn)):
    row = UsuarioRepositorio(conn).buscar(cpf)
    if row is None:
        raise HTTPException(404, "Usuário não encontrado")
    return row


@router.patch("/{cpf}")
def atualizar(cpf: str, body: UsuarioPatch, conn=Depends(get_conn)):
    row = UsuarioRepositorio(conn).atualizar(cpf, body.model_dump(exclude_unset=True))
    if row is None:
        raise HTTPException(404, "Usuário não encontrado")
    return row


@router.delete("/{cpf}")
def remover(cpf: str, conn=Depends(get_conn)):
    row = UsuarioRepositorio(conn).remover(cpf)
    if row is None:
        raise HTTPException(404, "Usuário não encontrado")
    return row
