import os
import secrets

import psycopg


def cpf_unico():
    return str(70000000000 + secrets.randbelow(999999999))


def db_conn(user=None, password=None):
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"), port=os.getenv("DB_PORT", "55432"),
        dbname=os.getenv("DB_NAME", "universidade_db"), user=user or os.getenv("DB_USER", "app_crud"),
        password=password or os.getenv("DB_PASSWORD", "app_test"), sslmode=os.getenv("DB_SSLMODE", "disable"),
    )


def test_seed_carregado():
    with db_conn("postgres", "postgres") as conn:
        tables = conn.execute("SELECT count(*) FROM information_schema.tables WHERE table_schema='universidade' AND table_type='BASE TABLE'").fetchone()[0]
        turmas = conn.execute("SELECT count(*) FROM universidade.turma").fetchone()[0]
        cursa = conn.execute("SELECT count(*) FROM universidade.cursa").fetchone()[0]
    assert (tables, turmas, cursa) == (16, 27, 77)


def test_crud_quatro_recursos_e_sem_senha(client, auth):
    cpf = cpf_unico()
    user = {"cpf": cpf, "nome": "Teste API", "email": ["api@example.invalid"], "telefone": ["123"], "login": f"api_{cpf}", "senha": "segredo-nao-retornar"}
    created = client.post("/usuarios", json=user, headers=auth)
    assert created.status_code == 201, created.text
    assert created.json()["cpf"] == cpf.zfill(11)
    assert "senha" not in created.json() and "segredo-nao-retornar" not in created.text
    assert client.get(f"/usuarios/{cpf}", headers=auth).json()["email"] == ["api@example.invalid"]
    assert client.patch(f"/usuarios/{cpf}", json={"nome": "Teste alterado"}, headers=auth).json()["nome"] == "Teste alterado"

    prof_cpf = cpf_unico()
    prof_user = {"cpf": prof_cpf, "nome": "Pessoa professora", "login": f"prof_{prof_cpf}", "senha": "nao-retornar"}
    prof = client.post("/professores", json={"mat_professor": f"X{cpf[-6:]}", "usuario": prof_user}, headers=auth)
    assert prof.status_code == 201, prof.text
    mat = prof.json()["mat_professor"]
    assert client.get(f"/professores/{mat}", headers=auth).json()["cpf"] == prof_cpf.zfill(11)

    # A turma requer semestre e disciplina existentes; COMP0311 e 2019.1 vêm do seed.
    turma = client.post("/turmas", json={"cod_disc": "COMP0311", "numero": 91, "ano": 2019, "semestre": 1}, headers=auth)
    assert turma.status_code == 201, turma.text
    tid = turma.json()["id_turma"]
    assert client.patch(f"/turmas/{tid}", json={"numero": 92}, headers=auth).json()["numero"] == 92
    rel = client.post("/leciona", json={"id_turma": tid, "mat_professor": mat}, headers=auth)
    assert rel.status_code == 201, rel.text
    assert client.get(f"/leciona/{tid}/{mat}", headers=auth).status_code == 200
    assert client.patch(f"/leciona/{tid}/{mat}", json={}, headers=auth).status_code == 200
    assert client.delete(f"/leciona/{tid}/{mat}", headers=auth).status_code == 200
    assert client.delete(f"/turmas/{tid}", headers=auth).status_code == 200
    assert client.delete(f"/professores/{mat}", headers=auth).status_code == 200
    assert client.delete(f"/usuarios/{prof_cpf}", headers=auth).status_code == 200
    assert client.delete(f"/usuarios/{cpf}", headers=auth).status_code == 200


def test_traducao_sqlstate_e_validacao(client, auth):
    cpf = cpf_unico()
    first = client.post("/usuarios", json={"cpf": cpf, "nome": "Primeiro", "login": f"login_{cpf}"}, headers=auth)
    assert first.status_code == 201
    assert client.post("/usuarios", json={"cpf": cpf, "nome": "Duplicado"}, headers=auth).status_code == 409
    assert client.post("/usuarios", json={"cpf": str(int(cpf) + 1), "nome": "Login duplicado", "login": f"login_{cpf}"}, headers=auth).status_code == 409
    assert client.post("/usuarios", json={"cpf": str(int(cpf) + 2)}, headers=auth).status_code == 422  # NOT NULL no PostgreSQL
    assert client.post("/professores", json={"mat_professor": "X" + cpf[-6:], "cpf": "99999999999"}, headers=auth).status_code == 409
    assert client.post("/professores", json={"mat_professor": "PTOOLONG"}, headers=auth).status_code == 422
    assert client.post("/professores", json={"mat_professor": "X" + cpf[-6:], "formacao": "Outro"}, headers=auth).status_code == 422
    assert client.post("/turmas", json={"cod_disc": "COMP0311", "numero": 1, "ano": 2017, "semestre": 2}, headers=auth).status_code == 409
    assert client.post("/turmas", json={"cod_disc": "COMP0311", "numero": 1, "ano": 2038, "semestre": 1}, headers=auth).status_code == 409
    assert client.post("/turmas", json={"cod_disc": "COMP0311", "numero": 4}, headers=auth).status_code == 422
    assert client.post("/turmas", json={"cod_disc": "COMP0311", "ano": 2019, "semestre": 1}, headers=auth).status_code == 422
    assert client.delete("/usuarios/99988877766", headers=auth).status_code == 404
    client.delete(f"/usuarios/{cpf}", headers=auth)


def test_autenticacao_limites_injecao_e_zeros_cpf(client, auth):
    assert client.get("/usuarios").status_code == 401
    assert client.get("/usuarios?limit=101", headers=auth).status_code == 422
    cpf = "00" + str(800000000 + secrets.randbelow(99999999))
    texto = "' OR '1'='1; DROP TABLE usuario;--"
    r = client.post("/usuarios", json={"cpf": cpf, "nome": texto, "login": f"inj_{cpf}"}, headers=auth)
    assert r.status_code == 201 and r.json()["nome"] == texto
    assert client.get(f"/usuarios/{cpf}", headers=auth).json()["cpf"] == cpf.zfill(11)
    assert client.get("/departamentos", headers=auth).status_code == 200
    assert client.delete(f"/usuarios/{cpf}", headers=auth).status_code == 200


def test_professor_usuario_aninhado_faz_rollback(client, auth):
    cpf = cpf_unico()
    payload = {"mat_professor": f"R{cpf[-6:]}", "departamento": "NOPE1", "usuario": {"cpf": cpf, "nome": "Rollback", "login": f"rollback_{cpf}"}}
    response = client.post("/professores", json=payload, headers=auth)
    assert response.status_code == 409
    assert client.get(f"/usuarios/{cpf}", headers=auth).status_code == 404
    with db_conn("postgres", "postgres") as conn:
        assert conn.execute("SELECT count(*) FROM universidade.professor WHERE mat_professor = %s", (payload["mat_professor"],)).fetchone()[0] == 0


def test_erro_de_validacao_nao_eco_senha(client, auth):
    response = client.post("/usuarios", json={"cpf": "1", "nome": "Teste", "senha": 12345}, headers=auth)
    assert response.status_code == 422
    assert "12345" not in response.text


def test_evidencias_nao_gravam_senha(client, auth, tmp_path, monkeypatch):
    from types import SimpleNamespace
    from app import evidencia
    from app.repositorios import comum
    monkeypatch.setattr(comum, "settings", SimpleNamespace(evidencias_ativas=True))
    monkeypatch.setattr(evidencia, "PASTA", tmp_path)
    cpf = cpf_unico()
    segredo = "senha-exclusiva-nao-registrar"
    response = client.post("/usuarios", json={"cpf": cpf, "nome": "Evidência", "login": f"ev_{cpf}", "senha": segredo}, headers=auth)
    assert response.status_code == 201 and segredo not in response.text
    client.get(f"/usuarios/{cpf}", headers=auth)
    client.delete(f"/usuarios/{cpf}", headers=auth)
    reports = list(tmp_path.glob("*.md"))
    assert len(reports) >= 3
    assert all(segredo not in p.read_text(encoding="utf-8") for p in reports)
    assert any("[omitido]" in p.read_text(encoding="utf-8") for p in reports)


def test_cascades_set_null_e_delete_turma(client, auth):
    cpf = cpf_unico()
    mat = f"C{cpf[-6:]}"
    user = {"cpf": cpf, "nome": "Cascade user", "login": f"cascade_{cpf}"}
    assert client.post("/usuarios", json=user, headers=auth).status_code == 201
    assert client.post("/professores", json={"mat_professor": mat, "cpf": cpf}, headers=auth).status_code == 201
    turma = client.post("/turmas", json={"cod_disc": "COMP0311", "numero": 990, "ano": 2019, "semestre": 1}, headers=auth)
    assert turma.status_code == 201, turma.text
    tid = turma.json()["id_turma"]
    assert client.post("/leciona", json={"id_turma": tid, "mat_professor": mat}, headers=auth).status_code == 201
    # A inscrição é incluída apenas no banco de teste para confirmar a cascata do dump.
    with db_conn() as conn:
        conn.execute("INSERT INTO universidade.cursa (mat_estudante, id_turma, nota) VALUES ('E101', %s, 8.0)", (tid,))
    assert client.delete(f"/turmas/{tid}", headers=auth).status_code == 200
    with db_conn() as conn:
        assert conn.execute("SELECT count(*) FROM universidade.cursa WHERE id_turma=%s", (tid,)).fetchone()[0] == 0
        assert conn.execute("SELECT count(*) FROM universidade.leciona WHERE id_turma=%s", (tid,)).fetchone()[0] == 0
    assert client.delete(f"/usuarios/{cpf}", headers=auth).status_code == 200
    prof = client.get(f"/professores/{mat}", headers=auth)
    assert prof.status_code == 200 and prof.json()["cpf"] is None
    assert client.delete(f"/professores/{mat}", headers=auth).status_code == 200


def test_atualizar_cpf_propaga_cascade(client, auth):
    cpf = cpf_unico()
    novo_cpf = str(int(cpf) + 10)
    mat = f"U{cpf[-6:]}"
    assert client.post("/usuarios", json={"cpf": cpf, "nome": "CPF cascata", "login": f"cpf_{cpf}"}, headers=auth).status_code == 201
    assert client.post("/professores", json={"mat_professor": mat, "cpf": cpf}, headers=auth).status_code == 201
    changed = client.patch(f"/usuarios/{cpf}", json={"cpf": novo_cpf}, headers=auth)
    assert changed.status_code == 200 and changed.json()["cpf"] == novo_cpf.zfill(11)
    prof = client.get(f"/professores/{mat}", headers=auth)
    assert prof.status_code == 200 and prof.json()["cpf"] == novo_cpf.zfill(11)
    assert client.delete(f"/professores/{mat}", headers=auth).status_code == 200
    assert client.delete(f"/usuarios/{novo_cpf}", headers=auth).status_code == 200


def test_injecao_em_campos_textuais_nao_altera_schema(client, auth):
    code = "';--"
    before = client.get("/departamentos", headers=auth).json()
    assert client.post("/professores", json={"mat_professor": "S000001", "departamento": code}, headers=auth).status_code == 409
    assert client.post("/turmas", json={"cod_disc": code, "numero": 2, "ano": 2019, "semestre": 1}, headers=auth).status_code == 409
    assert client.post("/leciona", json={"id_turma": 1, "mat_professor": code}, headers=auth).status_code == 409
    after = client.get("/departamentos", headers=auth).json()
    assert before == after and len(after) == 6
