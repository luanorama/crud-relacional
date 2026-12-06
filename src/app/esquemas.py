from datetime import date
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

CPF = Annotated[str, StringConstraints(pattern=r"^\d{1,13}$")]
Matricula = Annotated[str, StringConstraints(min_length=1, max_length=7)]
TextoCurto = Annotated[str, StringConstraints(min_length=1, max_length=100)]


class Entrada(BaseModel):
    model_config = ConfigDict(extra="forbid")


class UsuarioCriar(Entrada):
    cpf: CPF
    nome: TextoCurto | None = None
    data_nascimento: date | None = None
    email: list[str] | None = None
    telefone: list[str] | None = None
    login: Annotated[str, StringConstraints(max_length=45)] | None = None
    senha: Annotated[str, StringConstraints(max_length=32)] | None = None


class UsuarioPatch(Entrada):
    cpf: CPF | None = None
    nome: TextoCurto | None = None
    data_nascimento: date | None = None
    email: list[str] | None = None
    telefone: list[str] | None = None
    login: Annotated[str, StringConstraints(max_length=45)] | None = None
    senha: Annotated[str, StringConstraints(max_length=32)] | None = None


class UsuarioProfessor(UsuarioCriar):
    pass


class ProfessorCriar(Entrada):
    mat_professor: Matricula
    cpf: CPF | None = None
    usuario: UsuarioProfessor | None = None
    departamento: Annotated[str, StringConstraints(max_length=5)] | None = None
    formacao: Literal["Graduação", "Especialização", "Mestrado", "Doutorado"] | None = None
    data_admissao: date | None = None
    tipo_jornada_trabalho: Literal["20h", "40h", "DE"] | None = None
    salario: float | None = None


class ProfessorPatch(Entrada):
    mat_professor: Matricula | None = None
    cpf: CPF | None = None
    departamento: Annotated[str, StringConstraints(max_length=5)] | None = None
    formacao: Literal["Graduação", "Especialização", "Mestrado", "Doutorado"] | None = None
    data_admissao: date | None = None
    tipo_jornada_trabalho: Literal["20h", "40h", "DE"] | None = None
    salario: float | None = None


class TurmaCriar(Entrada):
    id_turma: int | None = None
    cod_disc: Annotated[str, StringConstraints(min_length=1, max_length=8)]
    numero: int
    ano: int = Field(ge=1, le=32767)
    semestre: int = Field(ge=1, le=32767)


class TurmaPatch(Entrada):
    id_turma: int | None = None
    cod_disc: Annotated[str, StringConstraints(min_length=1, max_length=8)] | None = None
    numero: int | None = None
    ano: int | None = Field(default=None, ge=1, le=32767)
    semestre: int | None = Field(default=None, ge=1, le=32767)


class LecionaCriar(Entrada):
    id_turma: int
    mat_professor: Matricula


class LecionaPatch(Entrada):
    id_turma: int | None = None
    mat_professor: Matricula | None = None


class SemestreCriar(Entrada):
    ano: int = Field(ge=1, le=32767)
    semestre: int = Field(ge=1, le=32767)
    data_inicio: date | None = None
    data_fom: date | None = None

    @field_validator("semestre")
    @classmethod
    def semestre_valido(cls, valor: int) -> int:
        if valor not in (1, 2):
            raise ValueError("semestre deve ser 1 ou 2")
        return valor
