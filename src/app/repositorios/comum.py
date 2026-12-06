from typing import Any

from psycopg import Connection
from app.config import settings
from app.repositorios.base import Repositorio


def cpf_saida(valor: Any) -> str | None:
    return None if valor is None else str(int(valor)).zfill(11)


def limpar_senha(linha: dict[str, Any] | None) -> dict[str, Any] | None:
    if linha is None:
        return None
    return {k: (cpf_saida(v) if k == "cpf" else v) for k, v in linha.items() if k != "senha"}


class RepositorioSQL(Repositorio):
    """CRUD SQL parametrizado. Identificadores vêm apenas das configurações internas."""

    def __init__(self, conn: Connection, tabela: str, chave: tuple[str, ...], campos: tuple[str, ...], *, segredos: bool = False):
        self.conn, self.tabela, self.chave, self.campos = conn, tabela, chave, campos
        self.segredos = segredos

    def _registrar(self, operacao: str, antes: Any, sql: str, parametros: Any, depois: Any, dependentes: Any = None) -> None:
        if not settings.evidencias_ativas:
            return
        from app.evidencia import gravar
        gravar(f"{self.tabela}: {operacao}", f"{self.tabela}_{operacao}", antes, sql, parametros, depois, dependentes)

    def _dependentes(self, chave: Any) -> dict[str, Any]:
        if self.tabela == "usuario":
            cpf = chave if not isinstance(chave, tuple) else chave[0]
            cpf = int(cpf)
            return {
                "professor": self.conn.execute("SELECT mat_professor, cpf FROM universidade.professor WHERE cpf = %s", (cpf,)).fetchall(),
                "estudante": self.conn.execute("SELECT mat_estudante, cpf FROM universidade.estudante WHERE cpf = %s", (cpf,)).fetchall(),
            }
        if self.tabela == "professor":
            mat = chave if not isinstance(chave, tuple) else chave[0]
            return {
                "leciona": self.conn.execute("SELECT id_turma, mat_professor FROM universidade.leciona WHERE mat_professor = %s", (mat,)).fetchall(),
                "departamento": self.conn.execute("SELECT cod_depto, chefe FROM universidade.departamento WHERE chefe = %s", (mat,)).fetchall(),
                "plano": self.conn.execute("SELECT id_projeto, mat_professor, mat_estudante, ano FROM universidade.plano WHERE mat_professor = %s", (mat,)).fetchall(),
            }
        if self.tabela == "turma":
            tid = chave if not isinstance(chave, tuple) else chave[0]
            return {
                "leciona": self.conn.execute("SELECT id_turma, mat_professor FROM universidade.leciona WHERE id_turma = %s", (tid,)).fetchall(),
                "cursa": self.conn.execute("SELECT mat_estudante, id_turma, nota FROM universidade.cursa WHERE id_turma = %s", (tid,)).fetchall(),
            }
        return {}

    @property
    def projecao(self) -> str:
        campos_resposta = tuple(c for c in self.campos if not (self.segredos and c == "senha"))
        return ", ".join(campos_resposta)

    def inserir(self, dados: dict[str, Any]) -> dict[str, Any]:
        valores = {k: v for k, v in dados.items() if k in self.campos and v is not None}
        if "cpf" in dados and dados["cpf"] is not None:
            valores["cpf"] = int(dados["cpf"])
        cols = tuple(valores)
        sql = f"INSERT INTO universidade.{self.tabela} ({', '.join(cols)}) VALUES ({', '.join(['%s'] * len(cols))}) RETURNING {self.projecao}"
        row = self.conn.execute(sql, tuple(valores[c] for c in cols)).fetchone()
        self._registrar("post", None, sql, valores, row)
        if self.segredos:
            return limpar_senha(row)
        if row and "cpf" in row and row["cpf"] is not None:
            row["cpf"] = cpf_saida(row["cpf"])
        return row

    def buscar(self, chave: Any) -> dict[str, Any] | None:
        keyvals = chave if isinstance(chave, tuple) else (chave,)
        where = " AND ".join(f"{c} = %s" for c in self.chave)
        row = self.conn.execute(f"SELECT {self.projecao} FROM universidade.{self.tabela} WHERE {where}", keyvals).fetchone()
        self._registrar("get", None, f"SELECT {self.projecao} FROM universidade.{self.tabela} WHERE {where}", dict(zip(self.chave, keyvals)), row)
        if self.segredos:
            return limpar_senha(row)
        if row and "cpf" in row and row["cpf"] is not None:
            row["cpf"] = cpf_saida(row["cpf"])
        return row

    def listar(self, filtros: dict[str, Any], limit: int, offset: int) -> list[dict[str, Any]]:
        filtros = {k: v for k, v in filtros.items() if k in self.campos and v is not None}
        where = " AND ".join(f"{k} = %s" for k in filtros)
        sql = f"SELECT {self.projecao} FROM universidade.{self.tabela}"
        if where:
            sql += " WHERE " + where
        sql += f" ORDER BY {', '.join(self.chave)} LIMIT %s OFFSET %s"
        rows = self.conn.execute(sql, (*filtros.values(), limit, offset)).fetchall()
        self._registrar("get_lista", None, sql, {**filtros, "limit": limit, "offset": offset}, rows)
        return [limpar_senha(r) if self.segredos else r for r in rows]

    def atualizar(self, chave: Any, campos: dict[str, Any]) -> dict[str, Any] | None:
        antes = self.buscar(chave) if settings.evidencias_ativas else None
        deps_antes = self._dependentes(chave) if settings.evidencias_ativas else None
        campos = {k: v for k, v in campos.items() if k in self.campos and (k not in self.chave or v is not None)}
        if not campos:
            return self.buscar(chave)
        values = dict(campos)
        if "cpf" in values and values["cpf"] is not None:
            values["cpf"] = int(values["cpf"])
        where = " AND ".join(f"{c} = %s" for c in self.chave)
        keyvals = chave if isinstance(chave, tuple) else (chave,)
        assignments = ", ".join(f"{k} = %s" for k in values)
        row = self.conn.execute(
            f"UPDATE universidade.{self.tabela} SET {assignments} WHERE {where} RETURNING {self.projecao}",
            (*values.values(), *keyvals),
        ).fetchone()
        new_key = tuple(values.get(c, old) for c, old in zip(self.chave, keyvals))
        chave_depois = new_key if isinstance(chave, tuple) else new_key[0]
        deps_depois = self._dependentes(chave_depois) if settings.evidencias_ativas else None
        self._registrar("patch", antes, f"UPDATE universidade.{self.tabela} SET {assignments} WHERE {where} RETURNING {self.projecao}", {**values, **dict(zip(self.chave, keyvals))}, row, {"antes": deps_antes, "depois": deps_depois})
        if self.segredos:
            return limpar_senha(row)
        if row and "cpf" in row and row["cpf"] is not None:
            row["cpf"] = cpf_saida(row["cpf"])
        return row

    def remover(self, chave: Any) -> dict[str, Any] | None:
        antes = self.buscar(chave) if settings.evidencias_ativas else None
        deps_antes = self._dependentes(chave) if settings.evidencias_ativas else None
        keyvals = chave if isinstance(chave, tuple) else (chave,)
        where = " AND ".join(f"{c} = %s" for c in self.chave)
        row = self.conn.execute(f"DELETE FROM universidade.{self.tabela} WHERE {where} RETURNING {self.projecao}", keyvals).fetchone()
        deps_depois = self._dependentes(chave) if settings.evidencias_ativas else None
        self._registrar("delete", antes, f"DELETE FROM universidade.{self.tabela} WHERE {where} RETURNING {self.projecao}", dict(zip(self.chave, keyvals)), row, {"antes": deps_antes, "depois": deps_depois})
        if self.segredos:
            return limpar_senha(row)
        if row and "cpf" in row and row["cpf"] is not None:
            row["cpf"] = cpf_saida(row["cpf"])
        return row
