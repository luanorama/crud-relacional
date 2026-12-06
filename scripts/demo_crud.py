#!/usr/bin/env python3
"""Demonstra operações pela API e registra as linhas próprias da execução."""
import os
import secrets
import sys
from datetime import date
from typing import Any

import httpx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from app.constantes import NOME_HEADER_API_KEY
from app.evidencia import registrar_linha

BASE = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
HEADERS = {NOME_HEADER_API_KEY: os.environ["API_KEY"]}
ANO_DEMO = 2026
SEMESTRE_DEMO = 1
SUFIXO_CPF_BASE = 900_000_000_000
SUFIXO_MINIMO = 100_000_000
INTERVALO_SUFIXO = 900_000_000
PRIMEIRO_NUMERO_TURMA = 1
ULTIMO_NUMERO_TURMA = 99
NUMEROS_TURMA_NECESSARIOS = 2
SALARIO_DEMO = 2000.0


def pedido(method: str, path: str, *, json: dict[str, Any] | None = None) -> Any:
    response = httpx.request(method, BASE + path, headers=HEADERS, json=json, timeout=15)
    if response.is_error:
        raise RuntimeError(f"{method} {path}: HTTP {response.status_code} - {response.text}")
    return response.json() if response.content else None


def pedido_registrado(
    method: str,
    path: str,
    tabela: str,
    chave: str,
    operacao: str,
    *,
    json: dict[str, Any] | None = None,
) -> Any:
    resposta = pedido(method, path, json=json)
    registrar_linha(tabela, chave, operacao)
    return resposta


def garantir_semestre(ano: int, semestre: int) -> None:
    periodos = pedido("GET", "/semestres?limit=100&offset=0")
    existe = any(item["ano"] == ano and item["semestre"] == semestre for item in periodos)
    if existe:
        return
    body = {
        "ano": ano,
        "semestre": semestre,
        "data_inicio": str(date(ano, 2, 1)),
        "data_fom": None,
    }
    pedido_registrado("POST", "/semestres", "semestre", f"{ano}/{semestre}", "INSERT", json=body)


def escolher_numeros_turma(ano: int, semestre: int) -> tuple[int, int]:
    caminho = (
        f"/turmas?ano={ano}&semestre={semestre}&cod_disc=COMP0311&limit=100&offset=0"
    )
    turmas = pedido("GET", caminho)
    numeros_usados = {turma["numero"] for turma in turmas}
    numeros_livres = [
        numero
        for numero in range(PRIMEIRO_NUMERO_TURMA, ULTIMO_NUMERO_TURMA + 1)
        if numero not in numeros_usados
    ]
    if len(numeros_livres) < NUMEROS_TURMA_NECESSARIOS:
        raise RuntimeError("Não há dois números de turma livres entre 1 e 99 para a demonstração")
    return numeros_livres[0], numeros_livres[1]


def criar_usuario_demo(cpf: str) -> dict[str, Any]:
    body = {
        "cpf": cpf,
        "nome": "Usuário demonstração",
        "login": f"demo_{cpf}",
        "email": ["demo@example.invalid"],
        "telefone": ["000000000"],
        "senha": "segredo-demo",
    }
    return pedido_registrado("POST", "/usuarios", "usuario", cpf, "INSERT", json=body)


def criar_professor_demo(matricula: str, cpf: str) -> None:
    body = {
        "mat_professor": matricula,
        "cpf": cpf,
        "departamento": "DCOMP",
        "formacao": "Mestrado",
        "tipo_jornada_trabalho": "20h",
    }
    pedido_registrado(
        "POST",
        "/professores",
        "professor",
        matricula,
        "INSERT",
        json=body,
    )


def criar_turma_demo(ano: int, semestre: int, numero: int) -> dict[str, Any]:
    body = {"cod_disc": "COMP0311", "numero": numero, "ano": ano, "semestre": semestre}
    turma = pedido("POST", "/turmas", json=body)
    registrar_linha("turma", str(turma["id_turma"]), "INSERT")
    return turma


def limpar_demo(id_turma: int, cpf: str, cpf_alternativo: str, mat: str, mat_alternativa: str) -> None:
    chave_relacao = f"{id_turma}/{mat_alternativa}"
    pedido_registrado("DELETE", f"/leciona/{chave_relacao}", "leciona", chave_relacao, "DELETE")
    body_relacao = {"id_turma": id_turma, "mat_professor": mat_alternativa}
    pedido_registrado("POST", "/leciona", "leciona", chave_relacao, "INSERT", json=body_relacao)
    exclusoes = [
        (f"/turmas/{id_turma}", "turma", str(id_turma)),
        (f"/usuarios/{cpf}", "usuario", cpf),
        (f"/usuarios/{cpf_alternativo}", "usuario", cpf_alternativo),
        (f"/professores/{mat}", "professor", mat),
        (f"/professores/{mat_alternativa}", "professor", mat_alternativa),
    ]
    for caminho, tabela, chave in exclusoes:
        pedido_registrado("DELETE", caminho, tabela, chave, "DELETE")


def preparar_pessoas_demo(sufixo: int, cpf: str) -> tuple[str, str, str]:
    matricula = f"D{sufixo % 1_000_000:06d}"
    criar_usuario_demo(cpf)
    pedido("GET", f"/usuarios/{cpf}")
    criar_professor_demo(matricula, cpf)
    pedido("GET", f"/professores/{matricula}")
    pedido("PATCH", f"/professores/{matricula}", json={"salario": SALARIO_DEMO})

    cpf_alternativo = str(int(cpf) + 1)
    mat_alternativa = f"A{sufixo % 1_000_000:06d}"
    usuario_alternativo = {
        "cpf": cpf_alternativo,
        "nome": "Docente alternativo",
        "login": f"demo_alt_{cpf_alternativo}",
    }
    pedido_registrado(
        "POST", "/usuarios", "usuario", cpf_alternativo, "INSERT", json=usuario_alternativo
    )
    criar_professor_demo(mat_alternativa, cpf_alternativo)
    return matricula, cpf_alternativo, mat_alternativa


def preparar_turma_demo(ano: int, semestre: int, numero: int, numero_patch: int) -> int:
    turma = criar_turma_demo(ano, semestre, numero)
    id_turma = turma["id_turma"]
    pedido("GET", f"/turmas/{id_turma}")
    pedido("PATCH", f"/turmas/{id_turma}", json={"numero": numero_patch})
    return id_turma


def preparar_relacao_demo(id_turma: int, matricula: str, mat_alternativa: str) -> None:
    chave = f"{id_turma}/{matricula}"
    body = {"id_turma": id_turma, "mat_professor": matricula}
    pedido_registrado("POST", "/leciona", "leciona", chave, "INSERT", json=body)
    pedido("GET", f"/leciona/{chave}")
    pedido("PATCH", f"/leciona/{chave}", json={"mat_professor": mat_alternativa})
    pedido("GET", f"/leciona/{id_turma}/{mat_alternativa}")


def main() -> None:
    sufixo = secrets.randbelow(INTERVALO_SUFIXO) + SUFIXO_MINIMO
    cpf = str(SUFIXO_CPF_BASE + sufixo)
    ano, semestre = ANO_DEMO, SEMESTRE_DEMO
    garantir_semestre(ano, semestre)
    numero_turma, numero_turma_patch = escolher_numeros_turma(ano, semestre)
    matricula, cpf_alternativo, mat_alternativa = preparar_pessoas_demo(sufixo, cpf)
    id_turma = preparar_turma_demo(ano, semestre, numero_turma, numero_turma_patch)
    preparar_relacao_demo(id_turma, matricula, mat_alternativa)
    pedido("PATCH", f"/usuarios/{cpf}", json={"nome": "Usuário demonstração atualizado"})
    pedido("GET", "/professores?limit=10&offset=0")
    limpar_demo(id_turma, cpf, cpf_alternativo, matricula, mat_alternativa)
    print("Demonstração concluída. Evidências sanitizadas gravadas em evidencias/.")


if __name__ == "__main__":
    main()
