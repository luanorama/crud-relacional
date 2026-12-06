from concurrent.futures import ThreadPoolExecutor
import secrets


def parallel(n, fn):
    with ThreadPoolExecutor(max_workers=n) as pool:
        return list(pool.map(lambda _: fn(), range(n)))


def test_turma_unica_sob_concorrencia(client, auth):
    import os
    import psycopg
    body = {"cod_disc": "COMP0311", "numero": 800 + secrets.randbelow(100), "ano": 2019, "semestre": 1}
    replies = parallel(40, lambda: client.post("/turmas", json=body, headers=auth))
    assert sum(r.status_code == 201 for r in replies) == 1
    assert sum(r.status_code == 409 for r in replies) == 39
    with psycopg.connect(host=os.getenv("DB_HOST", "localhost"), port=os.getenv("DB_PORT", "55432"), dbname=os.getenv("DB_NAME", "universidade_db"), user=os.getenv("DB_USER", "app_crud"), password=os.getenv("DB_PASSWORD", "app_test"), sslmode=os.getenv("DB_SSLMODE", "disable")) as conn:
        count = conn.execute("SELECT count(*) FROM universidade.turma WHERE cod_disc=%s AND numero=%s AND ano=%s AND semestre=%s", (body["cod_disc"], body["numero"], body["ano"], body["semestre"])).fetchone()[0]
    assert count == 1


def test_cpf_unico_sob_concorrencia(client, auth):
    import os
    import psycopg
    cpf = str(81000000000 + secrets.randbelow(999999999))
    body = {"cpf": cpf, "nome": "Concorrente", "login": f"conc_{cpf}"}
    replies = parallel(40, lambda: client.post("/usuarios", json=body, headers=auth))
    assert sum(r.status_code == 201 for r in replies) == 1
    assert sum(r.status_code == 409 for r in replies) == 39
    with psycopg.connect(host=os.getenv("DB_HOST", "localhost"), port=os.getenv("DB_PORT", "55432"), dbname=os.getenv("DB_NAME", "universidade_db"), user=os.getenv("DB_USER", "app_crud"), password=os.getenv("DB_PASSWORD", "app_test"), sslmode=os.getenv("DB_SSLMODE", "disable")) as conn:
        count = conn.execute("SELECT count(*) FROM universidade.usuario WHERE cpf=%s", (int(cpf),)).fetchone()[0]
    assert count == 1
    client.delete(f"/usuarios/{cpf}", headers=auth)


def test_delete_professor_concorrente_com_inserts_leciona(client, auth):
    import os
    import psycopg
    cpf = str(70000000000 + secrets.randbelow(999999999))
    user = {"cpf": cpf, "nome": "Corrida FK", "login": f"fk_{cpf}"}
    mat = f"Q{cpf[-6:]}"
    assert client.post("/usuarios", json=user, headers=auth).status_code == 201
    assert client.post("/professores", json={"mat_professor": mat, "cpf": cpf}, headers=auth).status_code == 201
    tids = []
    base_numero = 1_000_000 + secrets.randbelow(100_000_000)
    for n in range(40):
        r = client.post("/turmas", json={"cod_disc": "COMP0311", "numero": base_numero + n, "ano": 2019, "semestre": 1}, headers=auth)
        assert r.status_code == 201, r.text
        tids.append(r.json()["id_turma"])
    def insert(i):
        return client.post("/leciona", json={"id_turma": tids[i], "mat_professor": mat}, headers=auth).status_code
    with ThreadPoolExecutor(max_workers=41) as pool:
        inserts = [pool.submit(insert, i) for i in range(40)]
        delete = pool.submit(client.delete, f"/professores/{mat}", headers=auth)
        statuses = [f.result() for f in inserts]
        deleted = delete.result()
    assert set(statuses) <= {201, 409}
    assert deleted.status_code in {200, 404}
    with psycopg.connect(host=os.getenv("DB_HOST", "localhost"), port=os.getenv("DB_PORT", "55432"), dbname=os.getenv("DB_NAME", "universidade_db"), user=os.getenv("DB_USER", "app_crud"), password=os.getenv("DB_PASSWORD", "app_test"), sslmode=os.getenv("DB_SSLMODE", "disable")) as conn:
        orphans = conn.execute("SELECT count(*) FROM universidade.leciona l LEFT JOIN universidade.professor p USING (mat_professor) WHERE p.mat_professor IS NULL").fetchone()[0]
    assert orphans == 0
    client.delete(f"/usuarios/{cpf}", headers=auth)
    for tid in tids:
        client.delete(f"/turmas/{tid}", headers=auth)
