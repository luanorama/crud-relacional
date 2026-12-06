from concurrent.futures import ThreadPoolExecutor
import secrets
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")
NUMERO_REQUISICOES = 40
THREADS_EXCLUSAO = NUMERO_REQUISICOES + 1


def parallel(n: int, fn: Callable[[], T]) -> list[T]:
    with ThreadPoolExecutor(max_workers=n) as executor:
        return list(executor.map(lambda _: fn(), range(n)))


def _criar_turmas(client, auth) -> list[int]:
    numero_base = 1_000_000 + secrets.randbelow(100_000_000)
    ids_turma = []
    for indice in range(NUMERO_REQUISICOES):
        resposta = client.post(
            "/turmas",
            json={
                "cod_disc": "COMP0311",
                "numero": numero_base + indice,
                "ano": 2019,
                "semestre": 1,
            },
            headers=auth,
        )
        assert resposta.status_code == 201, resposta.text
        ids_turma.append(resposta.json()["id_turma"])
    return ids_turma


def _competir_inserts_com_exclusao(client, auth, ids_turma, matricula):
    def inserir(indice):
        return client.post(
            "/leciona",
            json={"id_turma": ids_turma[indice], "mat_professor": matricula},
            headers=auth,
        ).status_code

    with ThreadPoolExecutor(max_workers=THREADS_EXCLUSAO) as executor:
        inserts = [executor.submit(inserir, indice) for indice in range(NUMERO_REQUISICOES)]
        exclusao = executor.submit(client.delete, f"/professores/{matricula}", headers=auth)
        return [tarefa.result() for tarefa in inserts], exclusao.result()


def _contar_leciona_sem_professor(db_conn) -> int:
    with db_conn() as conn:
        return conn.execute(
            "SELECT count(*) FROM universidade.leciona l "
            "LEFT JOIN universidade.professor p USING (mat_professor) "
            "WHERE p.mat_professor IS NULL"
        ).fetchone()[0]


def test_turma_unica_sob_concorrencia(client, auth, db_conn):
    body = {
        "cod_disc": "COMP0311",
        "numero": 800 + secrets.randbelow(100),
        "ano": 2019,
        "semestre": 1,
    }
    respostas = parallel(
        NUMERO_REQUISICOES,
        lambda: client.post("/turmas", json=body, headers=auth),
    )
    assert sum(resposta.status_code == 201 for resposta in respostas) == 1
    assert sum(resposta.status_code == 409 for resposta in respostas) == NUMERO_REQUISICOES - 1
    with db_conn() as conn:
        count = conn.execute(
            "SELECT count(*) FROM universidade.turma "
            "WHERE cod_disc=%s AND numero=%s AND ano=%s AND semestre=%s",
            (body["cod_disc"], body["numero"], body["ano"], body["semestre"]),
        ).fetchone()[0]
    assert count == 1


def test_cpf_unico_sob_concorrencia(client, auth, db_conn, cpf_unico):
    cpf = cpf_unico(81_000_000_000)
    body = {"cpf": cpf, "nome": "Concorrente", "login": f"conc_{cpf}"}
    respostas = parallel(
        NUMERO_REQUISICOES,
        lambda: client.post("/usuarios", json=body, headers=auth),
    )
    assert sum(resposta.status_code == 201 for resposta in respostas) == 1
    assert sum(resposta.status_code == 409 for resposta in respostas) == NUMERO_REQUISICOES - 1
    with db_conn() as conn:
        count = conn.execute(
            "SELECT count(*) FROM universidade.usuario WHERE cpf=%s", (int(cpf),)
        ).fetchone()[0]
    assert count == 1
    client.delete(f"/usuarios/{cpf}", headers=auth)


def test_delete_professor_concorrente_com_inserts_leciona(client, auth, db_conn, cpf_unico):
    cpf = cpf_unico()
    matricula = f"Q{cpf[-6:]}"
    usuario = {"cpf": cpf, "nome": "Corrida FK", "login": f"fk_{cpf}"}
    assert client.post("/usuarios", json=usuario, headers=auth).status_code == 201
    assert client.post(
        "/professores", json={"mat_professor": matricula, "cpf": cpf}, headers=auth
    ).status_code == 201

    ids_turma = _criar_turmas(client, auth)
    status_inserts, resposta_exclusao = _competir_inserts_com_exclusao(
        client, auth, ids_turma, matricula
    )
    assert set(status_inserts) <= {201, 409}
    assert resposta_exclusao.status_code in {200, 404}
    assert _contar_leciona_sem_professor(db_conn) == 0

    client.delete(f"/usuarios/{cpf}", headers=auth)
    for id_turma in ids_turma:
        client.delete(f"/turmas/{id_turma}", headers=auth)
