import secrets
from dataclasses import replace

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
import pytest

from app.constantes import NOME_HEADER_API_KEY
from app.seguranca import exigir_api_key


def test_seed_carregado(db_conn):
    with db_conn("postgres", "postgres") as conn:
        tabelas = conn.execute(
            "SELECT count(*) FROM information_schema.tables "
            "WHERE table_schema='universidade' AND table_type='BASE TABLE'"
        ).fetchone()[0]
        turmas = conn.execute("SELECT count(*) FROM universidade.turma").fetchone()[0]
        cursa = conn.execute("SELECT count(*) FROM universidade.cursa").fetchone()[0]
    assert (tabelas, turmas, cursa) == (16, 27, 77)


def test_config_le_variaveis_ao_criar_nova_instancia(monkeypatch):
    from app.config import Config

    monkeypatch.setenv("DB_PORT", "6543")
    monkeypatch.setenv("DOCS_ATIVO", "true")
    configuracao = Config.do_ambiente()

    assert configuracao.db_port == 6543
    assert configuracao.docs_ativo is True


def test_config_preserva_mensagens_de_validacao():
    from app.config import Config

    with pytest.raises(RuntimeError, match="API_KEY precisa estar definida"):
        Config().validar()
    with pytest.raises(RuntimeError, match="POOL_MIN/POOL_MAX inválidos"):
        Config(api_key="configurada", pool_min=3, pool_max=2).validar()


def test_usuario_crud_omite_senha(client, auth, cpf_unico):
    cpf = cpf_unico()
    usuario = {
        "cpf": cpf,
        "nome": "Teste API",
        "email": ["api@example.invalid"],
        "telefone": ["123"],
        "login": f"api_{cpf}",
        "senha": "segredo-nao-retornar",
    }
    criado = client.post("/usuarios", json=usuario, headers=auth)
    assert criado.status_code == 201, criado.text
    assert criado.json()["cpf"] == cpf.zfill(11)
    assert "senha" not in criado.json() and "segredo-nao-retornar" not in criado.text
    assert client.get(f"/usuarios/{cpf}", headers=auth).json()["email"] == ["api@example.invalid"]
    atualizado = client.patch(f"/usuarios/{cpf}", json={"nome": "Teste alterado"}, headers=auth)
    assert atualizado.json()["nome"] == "Teste alterado"
    assert client.delete(f"/usuarios/{cpf}", headers=auth).status_code == 200


def test_professor_aceita_usuario_aninhado(client, auth, cpf_unico):
    cpf = cpf_unico()
    usuario = {
        "cpf": cpf,
        "nome": "Pessoa professora",
        "login": f"prof_{cpf}",
        "senha": "nao-retornar",
    }
    resposta = client.post(
        "/professores",
        json={"mat_professor": f"X{cpf[-6:]}", "usuario": usuario},
        headers=auth,
    )
    assert resposta.status_code == 201, resposta.text
    matricula = resposta.json()["mat_professor"]
    obtido = client.get(f"/professores/{matricula}", headers=auth)
    assert obtido.json()["cpf"] == cpf.zfill(11)
    assert "senha" not in obtido.json()
    assert client.delete(f"/professores/{matricula}", headers=auth).status_code == 200
    assert client.delete(f"/usuarios/{cpf}", headers=auth).status_code == 200


def _criar_professor_para_teste(client, auth, cpf_unico, prefixo="T"):
    cpf = cpf_unico()
    matricula = f"{prefixo}{cpf[-6:]}"
    assert client.post("/usuarios", json={"cpf": cpf, "nome": "Docente"}, headers=auth).status_code == 201
    assert client.post(
        "/professores", json={"mat_professor": matricula, "cpf": cpf}, headers=auth
    ).status_code == 201
    return cpf, matricula


def _criar_turma_para_teste(client, auth, numero):
    turma = client.post(
        "/turmas",
        json={"cod_disc": "COMP0311", "numero": numero, "ano": 2019, "semestre": 1},
        headers=auth,
    )
    assert turma.status_code == 201, turma.text
    return turma.json()["id_turma"]


def test_turma_crud(client, auth):
    id_turma = _criar_turma_para_teste(client, auth, 91)
    assert client.patch(f"/turmas/{id_turma}", json={"numero": 92}, headers=auth).json()["numero"] == 92
    assert client.delete(f"/turmas/{id_turma}", headers=auth).status_code == 200


def test_leciona_crud(client, auth, cpf_unico):
    cpf, matricula = _criar_professor_para_teste(client, auth, cpf_unico)
    id_turma = _criar_turma_para_teste(client, auth, 93)
    relacao = client.post(
        "/leciona", json={"id_turma": id_turma, "mat_professor": matricula}, headers=auth
    )
    assert relacao.status_code == 201, relacao.text
    assert client.get(f"/leciona/{id_turma}/{matricula}", headers=auth).status_code == 200
    assert client.patch(f"/leciona/{id_turma}/{matricula}", json={}, headers=auth).status_code == 200
    assert client.delete(f"/leciona/{id_turma}/{matricula}", headers=auth).status_code == 200
    assert client.delete(f"/turmas/{id_turma}", headers=auth).status_code == 200
    assert client.delete(f"/professores/{matricula}", headers=auth).status_code == 200
    assert client.delete(f"/usuarios/{cpf}", headers=auth).status_code == 200


def test_usuario_duplicado_e_campo_not_null_mantem_status_sqlstate(client, auth, cpf_unico):
    cpf = cpf_unico()
    primeiro = client.post(
        "/usuarios", json={"cpf": cpf, "nome": "Primeiro", "login": f"login_{cpf}"}, headers=auth
    )
    assert primeiro.status_code == 201
    assert client.post("/usuarios", json={"cpf": cpf, "nome": "Duplicado"}, headers=auth).status_code == 409
    cpf_outro = str(int(cpf) + 1)
    duplicado_login = client.post(
        "/usuarios",
        json={"cpf": cpf_outro, "nome": "Login duplicado", "login": f"login_{cpf}"},
        headers=auth,
    )
    assert duplicado_login.status_code == 409
    assert client.post("/usuarios", json={"cpf": str(int(cpf) + 2)}, headers=auth).status_code == 422
    client.delete(f"/usuarios/{cpf}", headers=auth)


def test_professor_valida_chave_externa_e_campos(client, auth, cpf_unico):
    cpf = cpf_unico()
    professor_inexistente = client.post(
        "/professores",
        json={"mat_professor": f"X{cpf[-6:]}", "cpf": "99999999999"},
        headers=auth,
    )
    assert professor_inexistente.status_code == 409
    assert client.post("/professores", json={"mat_professor": "PTOOLONG"}, headers=auth).status_code == 422
    assert client.post(
        "/professores",
        json={"mat_professor": f"X{cpf[-6:]}", "formacao": "Outro"},
        headers=auth,
    ).status_code == 422


def test_turma_traduz_conflictos_e_campos_obrigatorios(client, auth):
    duplicada = client.post(
        "/turmas",
        json={"cod_disc": "COMP0311", "numero": 1, "ano": 2017, "semestre": 2},
        headers=auth,
    )
    assert duplicada.status_code == 409
    periodo_inexistente = client.post(
        "/turmas",
        json={"cod_disc": "COMP0311", "numero": 1, "ano": 2038, "semestre": 1},
        headers=auth,
    )
    assert periodo_inexistente.status_code == 409
    assert client.post(
        "/turmas", json={"cod_disc": "COMP0311", "numero": 4}, headers=auth
    ).status_code == 422
    assert client.post(
        "/turmas", json={"cod_disc": "COMP0311", "ano": 2019, "semestre": 1}, headers=auth
    ).status_code == 422


def test_delete_usuario_inexistente_retorna_404(client, auth):
    assert client.delete("/usuarios/99988877766", headers=auth).status_code == 404


def test_chave_ausente_e_paginacao_fora_do_limite_sao_rejeitadas(client, auth):
    sem_chave = client.get("/usuarios")
    assert sem_chave.status_code == 401
    assert sem_chave.headers["www-authenticate"] == "ApiKey"
    assert client.get("/usuarios?limit=101", headers=auth).status_code == 422


def test_cpf_com_zeros_e_nome_com_sql_sao_preservados_como_dados(client, auth):
    cpf = "00" + str(800_000_000 + secrets.randbelow(99_999_999))
    texto = "' OR '1'='1; DROP TABLE usuario;--"
    resposta = client.post(
        "/usuarios", json={"cpf": cpf, "nome": texto, "login": f"inj_{cpf}"}, headers=auth
    )
    assert resposta.status_code == 201 and resposta.json()["nome"] == texto
    assert client.get(f"/usuarios/{cpf}", headers=auth).json()["cpf"] == cpf.zfill(11)
    assert client.delete(f"/usuarios/{cpf}", headers=auth).status_code == 200


def test_autenticacao_direta_e_middleware_rejeitam_chave_invalida_da_mesma_forma(client):
    api_isolada = FastAPI()

    @api_isolada.get("/", dependencies=[Depends(exigir_api_key)])
    def protegido():
        return {"status": "ok"}

    resposta_dependencia = TestClient(api_isolada).get(
        "/", headers={NOME_HEADER_API_KEY: "incorreta"}
    )
    resposta_middleware = client.get("/usuarios", headers={NOME_HEADER_API_KEY: "incorreta"})

    for resposta in (resposta_dependencia, resposta_middleware):
        assert resposta.status_code == 401
        assert resposta.json() == {"detail": "Chave de API ausente ou inválida"}
        assert resposta.headers["www-authenticate"] == "ApiKey"


def test_api_sem_chave_configurada_retorna_503(client, monkeypatch):
    from app import main

    monkeypatch.setattr(main, "settings", replace(main.settings, api_key=""))
    resposta = client.get("/usuarios")
    assert resposta.status_code == 503
    assert resposta.json() == {"detail": "API não configurada"}


def test_dependencia_e_middleware_sem_chave_configurada_retorna_503(client, monkeypatch):
    from app import main, seguranca

    api_isolada = FastAPI()

    @api_isolada.get("/", dependencies=[Depends(exigir_api_key)])
    def protegido():
        return {"status": "ok"}

    monkeypatch.setattr(main, "settings", replace(main.settings, api_key=""))
    monkeypatch.setattr(seguranca, "settings", replace(seguranca.settings, api_key=""))
    resposta_dependencia = TestClient(api_isolada).get("/")
    resposta_middleware = client.get("/usuarios")

    assert resposta_dependencia.status_code == 503
    assert resposta_middleware.status_code == 503
    assert resposta_dependencia.json() == resposta_middleware.json() == {"detail": "API não configurada"}


def test_get_usuario_com_cpf_nao_numerico_preserva_erro_atual(client, auth):
    with pytest.raises(ValueError, match="invalid literal"):
        client.get("/usuarios/abc", headers=auth)


def test_listagens_preservam_filtros_e_paginacao(client, auth):
    turmas = client.get(
        "/turmas?ano=2019&semestre=1&cod_disc=MAT0065&limit=1&offset=0", headers=auth
    )
    assert turmas.status_code == 200
    assert len(turmas.json()) == 1
    assert turmas.json()[0]["ano"] == 2019
    assert turmas.json()[0]["semestre"] == 1
    assert turmas.json()[0]["cod_disc"] == "MAT0065"

    professores = client.get("/professores?departamento=DCOMP&limit=1&offset=0", headers=auth)
    assert professores.status_code == 200
    assert len(professores.json()) <= 1
    assert all(item["departamento"] == "DCOMP" for item in professores.json())
    assert client.get("/departamentos?limit=0", headers=auth).status_code == 422


def test_post_semestre_preserva_campos_do_dump(client, auth):
    ano = 3000 + secrets.randbelow(5000)
    payload = {
        "ano": ano,
        "semestre": 2,
        "data_inicio": "2026-08-01",
        "data_fom": "2026-12-15",
    }
    resposta = client.post("/semestres", json=payload, headers=auth)
    assert resposta.status_code == 201
    assert resposta.json() == payload


def test_professor_usuario_aninhado_faz_rollback(client, auth, cpf_unico, db_conn):
    cpf = cpf_unico()
    payload = {
        "mat_professor": f"R{cpf[-6:]}",
        "departamento": "NOPE1",
        "usuario": {"cpf": cpf, "nome": "Rollback", "login": f"rollback_{cpf}"},
    }
    resposta = client.post("/professores", json=payload, headers=auth)
    assert resposta.status_code == 409
    assert client.get(f"/usuarios/{cpf}", headers=auth).status_code == 404
    with db_conn("postgres", "postgres") as conn:
        count = conn.execute(
            "SELECT count(*) FROM universidade.professor WHERE mat_professor = %s",
            (payload["mat_professor"],),
        ).fetchone()[0]
    assert count == 0


def test_erro_validacao_nao_eco_senha(client, auth):
    resposta = client.post(
        "/usuarios", json={"cpf": "1", "nome": "Teste", "senha": 12345}, headers=auth
    )
    assert resposta.status_code == 422
    assert "12345" not in resposta.text


def test_evidencias_nao_gravam_senha(client, auth, cpf_unico, tmp_path, monkeypatch):
    from types import SimpleNamespace

    from app import evidencia

    monkeypatch.setattr(evidencia, "settings", SimpleNamespace(evidencias_ativas=True))
    monkeypatch.setattr(evidencia, "PASTA", tmp_path)
    cpf = cpf_unico()
    segredo = "senha-exclusiva-nao-registrar"
    response = client.post(
        "/usuarios",
        json={"cpf": cpf, "nome": "Evidência", "login": f"ev_{cpf}", "senha": segredo},
        headers=auth,
    )
    assert response.status_code == 201 and segredo not in response.text
    client.get(f"/usuarios/{cpf}", headers=auth)
    client.delete(f"/usuarios/{cpf}", headers=auth)
    _verificar_relatorios_sanitizados(tmp_path, segredo)


def _verificar_relatorios_sanitizados(pasta, segredo):
    relatorios = list(pasta.glob("*.md"))
    conteudos = [arquivo.read_text(encoding="utf-8") for arquivo in relatorios]
    assert len(relatorios) >= 3
    assert all(segredo not in conteudo for conteudo in conteudos)
    assert any("[omitido]" in conteudo for conteudo in conteudos)


def _criar_inscricao_para_cascata(client, auth, db_conn, matricula):
    id_turma = _criar_turma_para_teste(client, auth, 990)
    assert client.post(
        "/leciona", json={"id_turma": id_turma, "mat_professor": matricula}, headers=auth
    ).status_code == 201
    with db_conn() as conn:
        conn.execute(
            "INSERT INTO universidade.cursa (mat_estudante, id_turma, nota) "
            "VALUES ('E101', %s, 8.0)",
            (id_turma,),
        )
    return id_turma


def _contar_dependencias_turma(db_conn, id_turma):
    with db_conn() as conn:
        cursa = conn.execute(
            "SELECT count(*) FROM universidade.cursa WHERE id_turma=%s", (id_turma,)
        ).fetchone()[0]
        leciona = conn.execute(
            "SELECT count(*) FROM universidade.leciona WHERE id_turma=%s", (id_turma,)
        ).fetchone()[0]
    return cursa, leciona


def test_cascade_set_null_e_delete_turma(client, auth, cpf_unico, db_conn):
    cpf, matricula = _criar_professor_para_teste(client, auth, cpf_unico, prefixo="C")
    id_turma = _criar_inscricao_para_cascata(client, auth, db_conn, matricula)
    assert client.delete(f"/turmas/{id_turma}", headers=auth).status_code == 200
    assert _contar_dependencias_turma(db_conn, id_turma) == (0, 0)
    assert client.delete(f"/usuarios/{cpf}", headers=auth).status_code == 200
    professor = client.get(f"/professores/{matricula}", headers=auth)
    assert professor.status_code == 200 and professor.json()["cpf"] is None
    assert client.delete(f"/professores/{matricula}", headers=auth).status_code == 200


def test_patch_cpf_propaga_cascade(client, auth, cpf_unico):
    cpf = cpf_unico()
    novo_cpf = str(int(cpf) + 10)
    matricula = f"U{cpf[-6:]}"
    assert client.post(
        "/usuarios", json={"cpf": cpf, "nome": "CPF cascata", "login": f"cpf_{cpf}"}, headers=auth
    ).status_code == 201
    assert client.post(
        "/professores", json={"mat_professor": matricula, "cpf": cpf}, headers=auth
    ).status_code == 201
    alterado = client.patch(f"/usuarios/{cpf}", json={"cpf": novo_cpf}, headers=auth)
    assert alterado.status_code == 200 and alterado.json()["cpf"] == novo_cpf.zfill(11)
    professor = client.get(f"/professores/{matricula}", headers=auth)
    assert professor.status_code == 200 and professor.json()["cpf"] == novo_cpf.zfill(11)
    assert client.delete(f"/professores/{matricula}", headers=auth).status_code == 200
    assert client.delete(f"/usuarios/{novo_cpf}", headers=auth).status_code == 200


def test_injecao_em_campos_textuais_nao_altera_schema(client, auth):
    codigo = "';--"
    antes = client.get("/departamentos", headers=auth).json()
    assert client.post(
        "/professores", json={"mat_professor": "S000001", "departamento": codigo}, headers=auth
    ).status_code == 409
    assert client.post(
        "/turmas",
        json={"cod_disc": codigo, "numero": 2, "ano": 2019, "semestre": 1},
        headers=auth,
    ).status_code == 409
    assert client.post(
        "/leciona", json={"id_turma": 1, "mat_professor": codigo}, headers=auth
    ).status_code == 409
    depois = client.get("/departamentos", headers=auth).json()
    assert antes == depois and len(depois) == 6
