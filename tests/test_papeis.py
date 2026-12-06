import psycopg
import pytest


def test_hop_reader_nao_escreve(db_conn):
    with db_conn("hop_reader", "reader_test") as conn:
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("INSERT INTO universidade.semestre (ano, semestre) VALUES (2099, 1)")


def test_hop_etl_nao_conecta_na_origem(db_conn):
    with pytest.raises(psycopg.OperationalError):
        db_conn("hop_etl", "etl_test")
