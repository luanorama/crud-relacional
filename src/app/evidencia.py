"""Grava evidências sanitizadas para operações de demonstração."""
import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any

PASTA = Path(__file__).resolve().parents[2] / "evidencias"


def sem_segredos(valor: Any):
    if isinstance(valor, dict):
        return {k: ("[omitido]" if k.lower() in {"senha", "password", "api_key"} else sem_segredos(v)) for k, v in valor.items()}
    if isinstance(valor, list):
        return [sem_segredos(v) for v in valor]
    return valor


def gravar(titulo: str, operacao: str, antes: Any, comando: str, parametros: Any, depois: Any, dependentes: Any = None):
    PASTA.mkdir(parents=True, exist_ok=True)
    agora = datetime.now().astimezone()
    destino = PASTA / f"{agora:%Y-%m-%d_%H%M%S_%f}_{operacao}.md"
    texto = [f"# {titulo}", "", f"- Data/hora local: {agora.isoformat(timespec='seconds')}", f"- Operação: `{operacao}`", "", "## Antes", "", "```json", json.dumps(sem_segredos(antes), ensure_ascii=False, default=str, indent=2), "```", "", "## SQL e parâmetros", "", f"SQL: `{comando}`", "", "Parâmetros:", "", "```json", json.dumps(sem_segredos(parametros), ensure_ascii=False, default=str, indent=2), "```", "", "## Depois", "", "```json", json.dumps(sem_segredos(depois), ensure_ascii=False, default=str, indent=2), "```", "", "## Dependências", "", "```json", json.dumps(sem_segredos(dependentes or []), ensure_ascii=False, default=str, indent=2), "```", ""]
    destino.write_text("\n".join(texto), encoding="utf-8")
    return destino


def registrar_linha(tabela: str, chave: str, operacao: str):
    PASTA.mkdir(parents=True, exist_ok=True)
    destino = PASTA / "linhas_inseridas.csv"
    novo = not destino.exists()
    with destino.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        if novo:
            writer.writerow(["tabela", "chave", "operacao", "data_hora"])
        writer.writerow([tabela, chave, operacao, datetime.now().astimezone().isoformat(timespec="seconds")])
