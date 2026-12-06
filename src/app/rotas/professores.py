from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.db import get_conn
from app.esquemas import ProfessorCriar, ProfessorPatch
from app.repositorios.comum import cpf_saida
from app.repositorios.professor import ProfessorRepositorio
from app.repositorios.usuario import UsuarioRepositorio
from app.seguranca import exigir_api_key

router = APIRouter(prefix="/professores", tags=["professores"], dependencies=[Depends(exigir_api_key)])


@router.post("", status_code=status.HTTP_201_CREATED)
def criar(body: ProfessorCriar, conn=Depends(get_conn)):
    dados = body.model_dump(exclude={"usuario"})
    if body.usuario is not None:
        if body.cpf is not None:
            raise HTTPException(422, "Informe cpf ou usuario aninhado, não ambos")
        criado = UsuarioRepositorio(conn).inserir(body.usuario.model_dump())
        dados["cpf"] = criado["cpf"]
    return ProfessorRepositorio(conn).inserir(dados)


@router.get("")
def listar(departamento: str | None = None, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), conn=Depends(get_conn)):
    return ProfessorRepositorio(conn).listar({"departamento": departamento}, limit, offset)


@router.get("/{mat_professor}")
def buscar(mat_professor: str, conn=Depends(get_conn)):
    row = ProfessorRepositorio(conn).buscar(mat_professor)
    if row is None:
        raise HTTPException(404, "Professor não encontrado")
    return row


@router.patch("/{mat_professor}")
def atualizar(mat_professor: str, body: ProfessorPatch, conn=Depends(get_conn)):
    changes = body.model_dump(exclude_unset=True)
    if "cpf" in changes and changes["cpf"] is not None:
        changes["cpf"] = int(changes["cpf"])
    row = ProfessorRepositorio(conn).atualizar(mat_professor, changes)
    if row is None:
        raise HTTPException(404, "Professor não encontrado")
    if row.get("cpf") is not None:
        row["cpf"] = cpf_saida(row["cpf"])
    return row


@router.delete("/{mat_professor}")
def remover(mat_professor: str, conn=Depends(get_conn)):
    row = ProfessorRepositorio(conn).remover(mat_professor)
    if row is None:
        raise HTTPException(404, "Professor não encontrado")
    return row
