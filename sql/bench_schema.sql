DROP SCHEMA IF EXISTS bench CASCADE;
CREATE SCHEMA bench;

CREATE TABLE bench.professor (mat_professor varchar(7) PRIMARY KEY);
CREATE TABLE bench.turma (
  id_turma int PRIMARY KEY,
  cod_disc varchar(8) NOT NULL,
  numero int,
  ano smallint,
  semestre smallint,
  CONSTRAINT uq_turma UNIQUE (cod_disc, numero, semestre, ano)
);
CREATE TABLE bench.leciona (
  id_turma int NOT NULL REFERENCES bench.turma(id_turma) ON DELETE CASCADE,
  mat_professor varchar(7) NOT NULL REFERENCES bench.professor(mat_professor) ON DELETE CASCADE,
  PRIMARY KEY (id_turma, mat_professor)
);
CREATE TABLE bench.cursa (
  mat_estudante varchar(32) NOT NULL,
  id_turma int NOT NULL REFERENCES bench.turma(id_turma) ON DELETE CASCADE,
  nota real,
  PRIMARY KEY (mat_estudante, id_turma)
);
