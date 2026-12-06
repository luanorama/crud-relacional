from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

from app.constantes import MAX_SMALLINT

CPF = Annotated[str, StringConstraints(pattern=r"^\d{1,13}$")]
Matricula = Annotated[str, StringConstraints(min_length=1, max_length=7)]
TextoCurto = Annotated[str, StringConstraints(min_length=1, max_length=100)]
Login = Annotated[str, StringConstraints(max_length=45)]
Senha = Annotated[str, StringConstraints(max_length=32)]
Departamento = Annotated[str, StringConstraints(max_length=5)]
CodDisciplina = Annotated[str, StringConstraints(min_length=1, max_length=8)]


class Entrada(BaseModel):
    model_config = ConfigDict(extra="forbid")


class UsuarioCriar(Entrada):
    cpf: CPF
    nome: TextoCurto | None = None
    data_nascimento: date | None = None
    email: list[str] | None = None
    telefone: list[str] | None = None
    login: Login | None = None
    senha: Senha | None = None


class UsuarioPatch(Entrada):
    cpf: CPF | None = None
    nome: TextoCurto | None = None
    data_nascimento: date | None = None
    email: list[str] | None = None
    telefone: list[str] | None = None
    login: Login | None = None
    senha: Senha | None = None


class UsuarioProfessor(UsuarioCriar):
    pass


class ProfessorCriar(Entrada):
    mat_professor: Matricula
    cpf: CPF | None = None
    usuario: UsuarioProfessor | None = None
    departamento: Departamento | None = None
    formacao: Literal["Graduação", "Especialização", "Mestrado", "Doutorado"] | None = None
    data_admissao: date | None = None
    tipo_jornada_trabalho: Literal["20h", "40h", "DE"] | None = None
    salario: float | None = None


class ProfessorPatch(Entrada):
    mat_professor: Matricula | None = None
    cpf: CPF | None = None
    departamento: Departamento | None = None
    formacao: Literal["Graduação", "Especialização", "Mestrado", "Doutorado"] | None = None
    data_admissao: date | None = None
    tipo_jornada_trabalho: Literal["20h", "40h", "DE"] | None = None
    salario: float | None = None


class TurmaCriar(Entrada):
    id_turma: int | None = None
    cod_disc: CodDisciplina
    numero: int
    ano: int = Field(ge=1, le=MAX_SMALLINT)
    semestre: int = Field(ge=1, le=MAX_SMALLINT)


class TurmaPatch(Entrada):
    id_turma: int | None = None
    cod_disc: CodDisciplina | None = None
    numero: int | None = None
    ano: int | None = Field(default=None, ge=1, le=MAX_SMALLINT)
    semestre: int | None = Field(default=None, ge=1, le=MAX_SMALLINT)


class LecionaCriar(Entrada):
    id_turma: int
    mat_professor: Matricula


class LecionaPatch(Entrada):
    id_turma: int | None = None
    mat_professor: Matricula | None = None


class SemestreCriar(Entrada):
    ano: int = Field(ge=1, le=MAX_SMALLINT)
    semestre: int = Field(ge=1, le=MAX_SMALLINT)
    data_inicio: date | None = None
    data_fom: date | None = None

    @field_validator("semestre")
    @classmethod
    def semestre_valido(cls, valor: int) -> int:
        if valor not in (1, 2):
            raise ValueError("semestre deve ser 1 ou 2")
        return valor
