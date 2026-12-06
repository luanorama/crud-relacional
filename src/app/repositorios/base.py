from abc import ABC, abstractmethod
from typing import Any


class Repositorio(ABC):
    """Contrato comum para as implementações relacional e MongoDB da disciplina."""

    @abstractmethod
    def inserir(self, dados: dict[str, Any]) -> dict[str, Any]: ...

    @abstractmethod
    def buscar(self, chave: Any) -> dict[str, Any] | None: ...

    @abstractmethod
    def listar(self, filtros: dict[str, Any], limit: int, offset: int) -> list[dict[str, Any]]: ...

    @abstractmethod
    def atualizar(self, chave: Any, campos: dict[str, Any]) -> dict[str, Any] | None: ...

    @abstractmethod
    def remover(self, chave: Any) -> dict[str, Any] | None: ...
