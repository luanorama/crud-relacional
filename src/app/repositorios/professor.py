from typing import Any

from psycopg import Connection

from app.repositorios.base import Chave, Linha
from app.repositorios.comum import RepositorioSQL, formatar_cpf_na_linha
from app.constantes import SCHEMA_UNIVERSIDADE
from app.evidencia import GravadorEvidencia

TABELA = "professor"
CAMPOS = ("mat_professor", "cpf", "departamento", "formacao", "data_admissao", "tipo_jornada_trabalho", "salario")
COLUNAS_SELECT = "p.mat_professor, p.cpf, u.nome, p.departamento, p.formacao, p.data_admissao, p.tipo_jornada_trabalho, p.salario"
FROM_PROFESSOR_COM_USUARIO = f"{SCHEMA_UNIVERSIDADE}.professor p LEFT JOIN {SCHEMA_UNIVERSIDADE}.usuario u ON u.cpf = p.cpf"


class ProfessorRepositorio(RepositorioSQL):
    def __init__(self, conn: Connection, gravador: GravadorEvidencia | None = None) -> None:
        super().__init__(conn, TABELA, ("mat_professor",), CAMPOS, gravador=gravador)

    def _dependentes(self, chave: Chave) -> dict[str, Any]:
        matricula = self._valores_chave(chave)[0]
        return {
            "leciona": self.conn.execute(
                f"SELECT id_turma, mat_professor FROM {SCHEMA_UNIVERSIDADE}.leciona WHERE mat_professor = %s",
                (matricula,),
            ).fetchall(),
            "departamento": self.conn.execute(
                f"SELECT cod_depto, chefe FROM {SCHEMA_UNIVERSIDADE}.departamento WHERE chefe = %s",
                (matricula,),
            ).fetchall(),
            "plano": self.conn.execute(
                f"SELECT id_projeto, mat_professor, mat_estudante, ano FROM {SCHEMA_UNIVERSIDADE}.plano WHERE mat_professor = %s",
                (matricula,),
            ).fetchall(),
        }

    def buscar(self, chave: Chave) -> Linha | None:
        sql = f"SELECT {COLUNAS_SELECT} FROM {FROM_PROFESSOR_COM_USUARIO} WHERE p.mat_professor = %s"
        linha = self.conn.execute(sql, (chave,)).fetchone()
        linha = formatar_cpf_na_linha(linha)
        self._registrar("get", None, sql, {"mat_professor": chave}, linha)
        return linha

    def listar(self, filtros: dict[str, Any], limit: int, offset: int) -> list[Linha]:
        filtros = {k: v for k, v in filtros.items() if k in self.campos and v is not None}
        where = " AND ".join(f"p.{k} = %s" for k in filtros)
        sql = f"SELECT {COLUNAS_SELECT} FROM {FROM_PROFESSOR_COM_USUARIO}"
        if where:
            sql += " WHERE " + where
        sql_exec = sql + " ORDER BY p.mat_professor LIMIT %s OFFSET %s"
        rows = self.conn.execute(sql_exec, (*filtros.values(), limit, offset)).fetchall()
        rows_apresentadas = [formatar_cpf_na_linha(row) for row in rows]
        self._registrar("get_lista", None, sql_exec, {**filtros, "limit": limit, "offset": offset}, rows_apresentadas)
        return rows_apresentadas
