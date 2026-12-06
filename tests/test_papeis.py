import os
import psycopg
import pytest


def connect(user, password):
    return psycopg.connect(host=os.getenv("DB_HOST", "localhost"), port=os.getenv("DB_PORT", "55432"), dbname=os.getenv("DB_NAME", "universidade_db"), user=user, password=password, sslmode=os.getenv("DB_SSLMODE", "disable"))


def test_hop_reader_nao_escreve():
    with connect("hop_reader", "reader_test") as conn:
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("INSERT INTO universidade.semestre (ano, semestre) VALUES (2099, 1)")


def test_hop_etl_nao_conecta_na_origem():
    with pytest.raises(psycopg.OperationalError):
        connect("hop_etl", "etl_test")
