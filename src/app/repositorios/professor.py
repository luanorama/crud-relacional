from app.repositorios.comum import RepositorioSQL

TABELA = "professor"
CAMPOS = ("mat_professor", "cpf", "departamento", "formacao", "data_admissao", "tipo_jornada_trabalho", "salario")


class ProfessorRepositorio(RepositorioSQL):
    def __init__(self, conn):
        super().__init__(conn, TABELA, ("mat_professor",), CAMPOS)

    def buscar(self, chave):
        sql = (
            "SELECT p.mat_professor, p.cpf, u.nome, p.departamento, p.formacao, p.data_admissao, p.tipo_jornada_trabalho, p.salario "
            "FROM universidade.professor p LEFT JOIN universidade.usuario u ON u.cpf = p.cpf WHERE p.mat_professor = %s"
        )
        row = self.conn.execute(
            sql, (chave,),
        ).fetchone()
        if row and row.get("cpf") is not None:
            from app.repositorios.comum import cpf_saida
            row["cpf"] = cpf_saida(row["cpf"])
        self._registrar("get", None, sql, {"mat_professor": chave}, row)
        return row

    def listar(self, filtros, limit, offset):
        filtros = {k: v for k, v in filtros.items() if k in self.campos and v is not None}
        where = " AND ".join(f"p.{k} = %s" for k in filtros)
        sql = "SELECT p.mat_professor, p.cpf, u.nome, p.departamento, p.formacao, p.data_admissao, p.tipo_jornada_trabalho, p.salario FROM universidade.professor p LEFT JOIN universidade.usuario u ON u.cpf = p.cpf"
        if where:
            sql += " WHERE " + where
        sql_exec = sql + " ORDER BY p.mat_professor LIMIT %s OFFSET %s"
        rows = self.conn.execute(sql_exec, (*filtros.values(), limit, offset)).fetchall()
        from app.repositorios.comum import cpf_saida
        for row in rows:
            if row.get("cpf") is not None:
                row["cpf"] = cpf_saida(row["cpf"])
        self._registrar("get_lista", None, sql_exec, {**filtros, "limit": limit, "offset": offset}, rows)
        return rows
