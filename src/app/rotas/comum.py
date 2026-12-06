from dataclasses import dataclass
from typing import TypeVar

from fastapi import HTTPException, Query

T = TypeVar("T")


@dataclass(frozen=True)
class Paginacao:
    limit: int
    offset: int


def obter_paginacao(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> Paginacao:
    return Paginacao(limit, offset)


def obter_paginacao_auxiliares(
    limit: int = Query(100, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> Paginacao:
    return Paginacao(limit, offset)


def ou_404(valor: T | None, detalhe: str) -> T:
    if valor is None:
        raise HTTPException(404, detalhe)
    return valor
