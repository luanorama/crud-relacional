"""Grava evidências sanitizadas para operações de demonstração."""
import csv
import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from collections.abc import Callable
from typing import Any, TypeAlias

from app.config import settings

PASTA = Path(__file__).resolve().parents[2] / "evidencias"
CAMPOS_SECRETOS = frozenset({"senha", "password", "api_key"})


@dataclass(frozen=True)
class Evidencia:
    titulo: str
    operacao: str
    antes: Any
    comando: str
    parametros: Any
    depois: Any
    dependentes: Any = None
    criada_em: datetime = field(default_factory=lambda: datetime.now().astimezone())


GravadorEvidencia: TypeAlias = Callable[[Evidencia], Path]


def sem_segredos(valor: Any) -> Any:
    if isinstance(valor, dict):
        return {
            chave: "[omitido]" if chave.lower() in CAMPOS_SECRETOS else sem_segredos(conteudo)
            for chave, conteudo in valor.items()
        }
    if isinstance(valor, list):
        return [sem_segredos(v) for v in valor]
    return valor


def _bloco_json(titulo: str, valor: Any) -> list[str]:
    return [
        titulo,
        "",
        "```json",
        json.dumps(sem_segredos(valor), ensure_ascii=False, default=str, indent=2),
        "```",
        "",
    ]


def _para_markdown(evidencia: Evidencia) -> str:
    linhas = [
        f"# {evidencia.titulo}",
        "",
        f"- Data/hora local: {evidencia.criada_em.isoformat(timespec='seconds')}",
        f"- Operação: `{evidencia.operacao}`",
        "",
        *_bloco_json("## Antes", evidencia.antes),
        "## SQL e parâmetros",
        "",
        f"SQL: `{evidencia.comando}`",
        "",
        *_bloco_json("Parâmetros:", evidencia.parametros),
        *_bloco_json("## Depois", evidencia.depois),
        *_bloco_json("## Dependências", evidencia.dependentes or []),
    ]
    return "\n".join(linhas)


def gravar(evidencia: Evidencia) -> Path:
    PASTA.mkdir(parents=True, exist_ok=True)
    criada_em = evidencia.criada_em
    destino = PASTA / f"{criada_em:%Y-%m-%d_%H%M%S_%f}_{evidencia.operacao}.md"
    destino.write_text(_para_markdown(evidencia), encoding="utf-8")
    return destino


def obter_gravador() -> GravadorEvidencia | None:
    return gravar if settings.evidencias_ativas else None


def registrar_linha(tabela: str, chave: str, operacao: str) -> None:
    PASTA.mkdir(parents=True, exist_ok=True)
    destino = PASTA / "linhas_inseridas.csv"
    novo = not destino.exists()
    with destino.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        if novo:
            writer.writerow(["tabela", "chave", "operacao", "data_hora"])
        writer.writerow([tabela, chave, operacao, datetime.now().astimezone().isoformat(timespec="seconds")])
