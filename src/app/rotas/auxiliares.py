from fastapi import APIRouter, Depends, Query, status

from app.db import get_conn
from app.esquemas import SemestreCriar
from app.repositorios.auxiliares import listar
from app.seguranca import exigir_api_key
from app.config import settings

router = APIRouter(tags=["auxiliares"], dependencies=[Depends(exigir_api_key)])


@router.get("/departamentos")
def departamentos(limit: int = Query(100, ge=1, le=100), offset: int = Query(0, ge=0), conn=Depends(get_conn)):
    return listar(conn, "departamento", "", "", limit, offset)


@router.get("/disciplinas")
def disciplinas(limit: int = Query(100, ge=1, le=100), offset: int = Query(0, ge=0), conn=Depends(get_conn)):
    return listar(conn, "disciplina", "", "", limit, offset)


@router.get("/semestres")
def semestres(limit: int = Query(100, ge=1, le=100), offset: int = Query(0, ge=0), conn=Depends(get_conn)):
    return listar(conn, "semestre", "", "", limit, offset)


@router.post("/semestres", status_code=status.HTTP_201_CREATED)
def criar_semestre(body: SemestreCriar, conn=Depends(get_conn)):
    data = body.model_dump()
    row = conn.execute(
        "INSERT INTO universidade.semestre (ano, semestre, data_inicio, data_fom) VALUES (%s, %s, %s, %s) RETURNING ano, semestre, data_inicio, data_fom",
        (data["ano"], data["semestre"], data["data_inicio"], data["data_fom"]),
    ).fetchone()
    if settings.evidencias_ativas:
        from app.evidencia import gravar
        gravar("semestre: post", "semestre_post", None,
               "INSERT INTO universidade.semestre (ano, semestre, data_inicio, data_fom) VALUES (%s, %s, %s, %s) RETURNING ano, semestre, data_inicio, data_fom",
               data, row)
    return row
