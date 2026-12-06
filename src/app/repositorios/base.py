from abc import ABC, abstractmethod
from typing import Any, TypeAlias

Chave: TypeAlias = int | str | tuple[int | str, ...]
Linha: TypeAlias = dict[str, Any]


class Repositorio(ABC):
    """Contrato comum para as implementações relacional e MongoDB da disciplina."""

    @abstractmethod
    def inserir(self, dados: Linha) -> Linha: ...

    @abstractmethod
    def buscar(self, chave: Chave) -> Linha | None: ...

    @abstractmethod
    def listar(self, filtros: dict[str, Any], limit: int, offset: int) -> list[Linha]: ...

    @abstractmethod
    def atualizar(self, chave: Chave, campos: dict[str, Any]) -> Linha | None: ...

    @abstractmethod
    def remover(self, chave: Chave) -> Linha | None: ...
