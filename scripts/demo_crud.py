#!/usr/bin/env python3
"""Executa uma demonstração isolada pela API e registra snapshots antes/depois."""
import os
import secrets
import sys
from datetime import date

import httpx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from app.evidencia import registrar_linha

BASE = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
HEADERS = {"X-API-Key": os.environ["API_KEY"]}


def pedido(method, path, *, json=None):
    response = httpx.request(method, BASE + path, headers=HEADERS, json=json, timeout=15)
    if response.is_error:
        raise RuntimeError(f"{method} {path}: HTTP {response.status_code} - {response.text}")
    return response.json() if response.content else None


def main():
    suffix = secrets.randbelow(900_000_000) + 100_000_000
    cpf = str(900_000_000_000 + suffix)
    mat = f"D{suffix % 1_000_000:06d}"
    ano = 2026
    semestre = 1

    # Cada registro referenciado é criado pela própria demonstração.
    periodos = pedido("GET", "/semestres?limit=100&offset=0")
    periodo_existente = next((p for p in periodos if p["ano"] == ano and p["semestre"] == semestre), None)
    if periodo_existente is None:
        pedido("POST", "/semestres", json={"ano": ano, "semestre": semestre, "data_inicio": str(date(ano, 2, 1)), "data_fom": None})
        registrar_linha("semestre", f"{ano}/{semestre}", "INSERT")

    turmas_existentes = pedido("GET", f"/turmas?ano={ano}&semestre={semestre}&cod_disc=COMP0311&limit=100&offset=0")
    numeros_usados = {t["numero"] for t in turmas_existentes}
    numeros_livres = [n for n in range(1, 100) if n not in numeros_usados]
    if len(numeros_livres) < 2:
        raise RuntimeError("Não há dois números de turma livres entre 1 e 99 para a demonstração")
    turma_no, turma_no_patch = numeros_livres[:2]

    user_body = {"cpf": cpf, "nome": "Usuário demonstração", "login": f"demo_{cpf}", "email": ["demo@example.invalid"], "telefone": ["000000000"], "senha": "segredo-demo"}
    user = pedido("POST", "/usuarios", json=user_body)
    registrar_linha("usuario", user["cpf"], "INSERT")
    leitura_user = pedido("GET", f"/usuarios/{cpf}")

    prof_body = {"mat_professor": mat, "cpf": cpf, "departamento": "DCOMP", "formacao": "Mestrado", "tipo_jornada_trabalho": "20h"}
    prof = pedido("POST", "/professores", json=prof_body)
    registrar_linha("professor", mat, "INSERT")
    pedido("GET", f"/professores/{mat}")
    pedido("PATCH", f"/professores/{mat}", json={"salario": 2000.0})

    cpf_alt = str(int(cpf) + 1)
    mat_alt = f"A{suffix % 1_000_000:06d}"
    user_alt = {"cpf": cpf_alt, "nome": "Docente alternativo", "login": f"demo_alt_{cpf_alt}"}
    pedido("POST", "/usuarios", json=user_alt)
    registrar_linha("usuario", cpf_alt, "INSERT")
    pedido("POST", "/professores", json={"mat_professor": mat_alt, "cpf": cpf_alt, "departamento": "DCOMP", "formacao": "Mestrado"})
    registrar_linha("professor", mat_alt, "INSERT")

    turma_body = {"cod_disc": "COMP0311", "numero": turma_no, "ano": ano, "semestre": semestre}
    turma = pedido("POST", "/turmas", json=turma_body)
    tid = turma["id_turma"]
    registrar_linha("turma", str(tid), "INSERT")
    pedido("GET", f"/turmas/{tid}")
    pedido("PATCH", f"/turmas/{tid}", json={"numero": turma_no_patch})

    rel_body = {"id_turma": tid, "mat_professor": mat}
    rel = pedido("POST", "/leciona", json=rel_body)
    registrar_linha("leciona", f"{tid}/{mat}", "INSERT")
    pedido("GET", f"/leciona/{tid}/{mat}")
    pedido("PATCH", f"/leciona/{tid}/{mat}", json={"mat_professor": mat_alt})
    rel_key = f"{tid}/{mat_alt}"
    pedido("GET", f"/leciona/{rel_key}")

    atualizada = pedido("PATCH", f"/usuarios/{cpf}", json={"nome": "Usuário demonstração atualizado"})
    pedido("GET", "/professores?limit=10&offset=0")

    pedido("DELETE", f"/leciona/{rel_key}")
    registrar_linha("leciona", rel_key, "DELETE")
    rel_body["mat_professor"] = mat_alt
    pedido("POST", "/leciona", json=rel_body)  # fica para demonstrar a cascata da exclusão da turma
    registrar_linha("leciona", rel_key, "INSERT")
    pedido("DELETE", f"/turmas/{tid}")
    registrar_linha("turma", str(tid), "DELETE")
    pedido("DELETE", f"/usuarios/{cpf}")  # SET NULL no professor é capturado antes/depois
    registrar_linha("usuario", cpf, "DELETE")
    pedido("DELETE", f"/usuarios/{cpf_alt}")
    registrar_linha("usuario", cpf_alt, "DELETE")
    pedido("DELETE", f"/professores/{mat}")
    registrar_linha("professor", mat, "DELETE")
    pedido("DELETE", f"/professores/{mat_alt}")
    registrar_linha("professor", mat_alt, "DELETE")
    print("Demonstração concluída. Evidências sanitizadas gravadas em evidencias/.")


if __name__ == "__main__":
    main()
