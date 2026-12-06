from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from psycopg import Connection

from app.constantes import SCHEMA_UNIVERSIDADE
from app.evidencia import Evidencia, GravadorEvidencia
from app.repositorios.base import Chave, Linha, Repositorio


def formatar_cpf(valor: Any) -> str | None:
    return None if valor is None else str(int(valor)).zfill(11)


def sem_senha(linha: Linha | None) -> Linha | None:
    if linha is None:
        return None
    return {chave: valor for chave, valor in linha.items() if chave != "senha"}


def formatar_cpf_na_linha(linha: Linha | None) -> Linha | None:
    if linha is None:
        return None
    apresentada = dict(linha)
    if apresentada.get("cpf") is not None:
        apresentada["cpf"] = formatar_cpf(apresentada["cpf"])
    return apresentada


class RepositorioSQL(Repositorio):
    """CRUD SQL parametrizado; identificadores vêm somente de código interno."""

    def __init__(
        self,
        conn: Connection,
        tabela: str,
        chave: tuple[str, ...],
        campos: tuple[str, ...],
        *,
        segredos: bool = False,
        gravador: GravadorEvidencia | None = None,
    ) -> None:
        self.conn = conn
        self.tabela = tabela
        self.chave = chave
        self.campos = campos
        self.segredos = segredos
        self.gravador = gravador

    def _registrar(
        self,
        operacao: str,
        antes: Any,
        sql: str,
        parametros: Any,
        depois: Any,
        dependentes: Any = None,
    ) -> None:
        if self.gravador is None:
            return
        self.gravador(Evidencia(
            titulo=f"{self.tabela}: {operacao}",
            operacao=f"{self.tabela}_{operacao}",
            antes=antes,
            comando=sql,
            parametros=parametros,
            depois=depois,
            dependentes=dependentes,
        ))

    def _dependentes(self, chave: Chave) -> dict[str, Any]:
        return {}

    @property
    def projecao(self) -> str:
        campos_resposta = tuple(campo for campo in self.campos if not (self.segredos and campo == "senha"))
        return ", ".join(campos_resposta)

    def _apresentar(self, linha: Linha | None) -> Linha | None:
        apresentada = sem_senha(linha) if self.segredos else linha
        return formatar_cpf_na_linha(apresentada)

    def _valores_chave(self, chave: Chave) -> tuple[int | str, ...]:
        return chave if isinstance(chave, tuple) else (chave,)

    def _condicao_chave(self) -> str:
        return " AND ".join(f"{campo} = %s" for campo in self.chave)

    def _parametros_chave(self, valores: tuple[int | str, ...]) -> dict[str, int | str]:
        return dict(zip(self.chave, valores))

    def _campos_atualizaveis(self, campos: dict[str, Any]) -> dict[str, Any]:
        return {
            campo: valor
            for campo, valor in campos.items()
            if campo in self.campos and self._campo_pode_ser_atualizado(campo, valor)
        }

    def _campo_pode_ser_atualizado(self, campo: str, valor: Any) -> bool:
        return campo not in self.chave or valor is not None

    def _normalizar_campos(self, campos: dict[str, Any]) -> dict[str, Any]:
        valores = dict(campos)
        if valores.get("cpf") is not None:
            valores["cpf"] = int(valores["cpf"])
        return valores

    def _nova_chave(
        self,
        chave: Chave,
        valores: dict[str, Any],
        valores_chave: tuple[int | str, ...],
    ) -> Chave:
        nova_chave = tuple(
            valores.get(campo, anterior)
            for campo, anterior in zip(self.chave, valores_chave)
        )
        return nova_chave if isinstance(chave, tuple) else nova_chave[0]

    def _registrar_ciclo_evidencia(
        self,
        operacao: str,
        chave: Chave,
        antes: Linha | None,
        dependentes_antes: dict[str, Any],
        registro: dict[str, Any],
    ) -> None:
        if "sql" not in registro:
            return
        chave_depois = registro.get("chave_depois", chave)
        dependentes_depois = self._dependentes(chave_depois)
        self._registrar(
            operacao,
            antes,
            registro["sql"],
            registro["parametros"],
            registro["linha"],
            {"antes": dependentes_antes, "depois": dependentes_depois},
        )

    def _capturar_estado_evidencia(
        self, chave: Chave
    ) -> tuple[Linha | None, dict[str, Any]]:
        return self.buscar(chave), self._dependentes(chave)

    @contextmanager
    def _ciclo_evidencia(self, operacao: str, chave: Chave) -> Iterator[dict[str, Any] | None]:
        if self.gravador is None:
            yield None
            return

        antes, dependentes_antes = self._capturar_estado_evidencia(chave)
        registro: dict[str, Any] = {}
        yield registro
        self._registrar_ciclo_evidencia(operacao, chave, antes, dependentes_antes, registro)

    def inserir(self, dados: Linha) -> Linha:
        valores = {chave: valor for chave, valor in dados.items() if chave in self.campos and valor is not None}
        if "cpf" in dados and dados["cpf"] is not None:
            valores["cpf"] = int(dados["cpf"])
        colunas = tuple(valores)
        placeholders = ", ".join(["%s"] * len(colunas))
        sql = f"INSERT INTO {SCHEMA_UNIVERSIDADE}.{self.tabela} ({', '.join(colunas)}) VALUES ({placeholders}) RETURNING {self.projecao}"
        linha = self.conn.execute(sql, tuple(valores[coluna] for coluna in colunas)).fetchone()
        self._registrar("post", None, sql, valores, linha)
        return self._apresentar(linha)

    def buscar(self, chave: Chave) -> Linha | None:
        valores_chave = self._valores_chave(chave)
        sql = f"SELECT {self.projecao} FROM {SCHEMA_UNIVERSIDADE}.{self.tabela} WHERE {self._condicao_chave()}"
        linha = self.conn.execute(sql, valores_chave).fetchone()
        self._registrar("get", None, sql, self._parametros_chave(valores_chave), linha)
        return self._apresentar(linha)

    def listar(self, filtros: dict[str, Any], limit: int, offset: int) -> list[Linha]:
        filtros_validos = {chave: valor for chave, valor in filtros.items() if chave in self.campos and valor is not None}
        where = " AND ".join(f"{campo} = %s" for campo in filtros_validos)
        sql = f"SELECT {self.projecao} FROM {SCHEMA_UNIVERSIDADE}.{self.tabela}"
        if where:
            sql += " WHERE " + where
        sql += f" ORDER BY {', '.join(self.chave)} LIMIT %s OFFSET %s"
        parametros = (*filtros_validos.values(), limit, offset)
        linhas = self.conn.execute(sql, parametros).fetchall()
        self._registrar("get_lista", None, sql, {**filtros_validos, "limit": limit, "offset": offset}, linhas)
        return [self._apresentar(linha) for linha in linhas]

    def atualizar(self, chave: Chave, campos: dict[str, Any]) -> Linha | None:
        with self._ciclo_evidencia("patch", chave) as registro:
            campos_validos = self._campos_atualizaveis(campos)
            if not campos_validos:
                return self.buscar(chave)
            valores = self._normalizar_campos(campos_validos)
            valores_chave = self._valores_chave(chave)
            where = self._condicao_chave()
            assignments = ", ".join(f"{campo} = %s" for campo in valores)
            sql = f"UPDATE {SCHEMA_UNIVERSIDADE}.{self.tabela} SET {assignments} WHERE {where} RETURNING {self.projecao}"
            parametros = (*valores.values(), *valores_chave)
            linha = self.conn.execute(sql, parametros).fetchone()
            if registro is not None:
                registro.update(
                    sql=sql,
                    parametros={**valores, **self._parametros_chave(valores_chave)},
                    linha=linha,
                    chave_depois=self._nova_chave(chave, valores, valores_chave),
                )
            return self._apresentar(linha)

    def remover(self, chave: Chave) -> Linha | None:
        with self._ciclo_evidencia("delete", chave) as registro:
            valores_chave = self._valores_chave(chave)
            sql = f"DELETE FROM {SCHEMA_UNIVERSIDADE}.{self.tabela} WHERE {self._condicao_chave()} RETURNING {self.projecao}"
            linha = self.conn.execute(sql, valores_chave).fetchone()
            if registro is not None:
                registro.update(sql=sql, parametros=self._parametros_chave(valores_chave), linha=linha)
            return self._apresentar(linha)
