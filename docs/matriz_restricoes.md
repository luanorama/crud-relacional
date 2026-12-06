# Matriz de restrições do schema `universidade`

Gerada do catálogo PostgreSQL; execute `python scripts/gerar_matriz_restricoes.py` após a carga.

## Colunas

| Tabela | Coluna | Tipo | UDT | Nulo? | Default |
|---|---|---|---|---|---|
| alocacao | id_turma | integer | int4 | NO |  |
| alocacao | id_horario | integer | int4 | NO |  |
| alocacao | id_sala | integer | int4 | YES |  |
| cursa | mat_estudante | character varying | varchar | NO |  |
| cursa | id_turma | integer | int4 | NO |  |
| cursa | nota | real | float4 | YES |  |
| curso | idcurso | integer | int4 | NO | nextval('universidade.curso_idcurso_seq'::regclass) |
| curso | nome | character varying | varchar | NO |  |
| curso | grau | USER-DEFINED | tipo_grau | YES |  |
| curso | turno | USER-DEFINED | tipo_turno | NO |  |
| curso | campus | character varying | varchar | YES |  |
| curso | nivel | USER-DEFINED | tipo_nivel | YES |  |
| departamento | cod_depto | character varying | varchar | NO |  |
| departamento | nome | character varying | varchar | NO |  |
| departamento | chefe | character varying | varchar | YES |  |
| departamento | orcamento | real | float4 | YES |  |
| departamento | comissal | double precision | float8 | YES |  |
| disciplina | cod_disc | character varying | varchar | NO |  |
| disciplina | nome | character varying | varchar | NO |  |
| disciplina | pre_req | character varying | varchar | YES |  |
| disciplina | creditos | smallint | int2 | YES |  |
| disciplina | depto_responsavel | character varying | varchar | YES |  |
| estudante | mat_estudante | character varying | varchar | NO |  |
| estudante | cpf | numeric | numeric | YES |  |
| estudante | mc | numeric | numeric | YES |  |
| estudante | ano_ingresso | integer | int4 | YES |  |
| horario | id_horario | integer | int4 | NO | nextval('universidade.horario_id_horario_seq'::regclass) |
| horario | dia | character varying | varchar | NO |  |
| horario | slot | smallint | int2 | NO |  |
| leciona | id_turma | integer | int4 | NO |  |
| leciona | mat_professor | character varying | varchar | NO |  |
| plano | id_projeto | integer | int4 | YES |  |
| plano | mat_professor | character varying | varchar | YES |  |
| plano | mat_estudante | character varying | varchar | NO |  |
| plano | ano | integer | int4 | NO |  |
| professor | mat_professor | character varying | varchar | NO |  |
| professor | cpf | numeric | numeric | YES |  |
| professor | departamento | character varying | varchar | YES |  |
| professor | formacao | USER-DEFINED | tipo_formacao | YES |  |
| professor | data_admissao | date | date | YES |  |
| professor | tipo_jornada_trabalho | USER-DEFINED | tipo_jornada | YES |  |
| professor | salario | double precision | float8 | YES |  |
| projeto | id_projeto | integer | int4 | NO |  |
| projeto | descricao | character varying | varchar | YES |  |
| sala | id_sala | integer | int4 | NO | nextval('universidade.sala_id_sala_seq'::regclass) |
| sala | descricao | character varying | varchar | YES |  |
| semestre | ano | smallint | int2 | NO |  |
| semestre | semestre | smallint | int2 | NO |  |
| semestre | data_inicio | date | date | YES |  |
| semestre | data_fom | date | date | YES |  |
| turma | id_turma | integer | int4 | NO | nextval('universidade.seq_turma'::regclass) |
| turma | cod_disc | character varying | varchar | NO |  |
| turma | numero | integer | int4 | YES |  |
| turma | ano | smallint | int2 | YES |  |
| turma | semestre | smallint | int2 | YES |  |
| usuario | cpf | numeric | numeric | NO |  |
| usuario | nome | character varying | varchar | NO |  |
| usuario | data_nascimento | date | date | YES |  |
| usuario | email | ARRAY | _varchar | YES |  |
| usuario | telefone | ARRAY | _varchar | YES |  |
| usuario | login | character varying | varchar | YES |  |
| usuario | senha | character varying | varchar | YES |  |
| vinculo | idvinculo | integer | int4 | NO | nextval('universidade.vinculo_idvinculo_seq'::regclass) |
| vinculo | mat_estudante | character varying | varchar | YES |  |
| vinculo | curso | integer | int4 | YES |  |
| vinculo | data_entrada | date | date | YES |  |
| vinculo | status | USER-DEFINED | status_estudante | YES |  |
| vinculo | data_saida | date | date | YES |  |

## Restrições

| Tabela | Nome | Tipo | Definição |
|---|---|---|---|
| universidade.usuario | pk_usuario | p | PRIMARY KEY (cpf) |
| universidade.usuario | usuario_login_key | u | UNIQUE (login) |
| universidade.professor | fk_alocacao | f | FOREIGN KEY (departamento) REFERENCES universidade.departamento(cod_depto) ON UPDATE CASCADE ON DELETE SET NULL |
| universidade.professor | fk_usuario | f | FOREIGN KEY (cpf) REFERENCES universidade.usuario(cpf) ON UPDATE CASCADE ON DELETE SET NULL |
| universidade.professor | pk_professor | p | PRIMARY KEY (mat_professor) |
| universidade.professor | professor_cpf_key | u | UNIQUE (cpf) |
| universidade.departamento | ck_orcamento | c | CHECK ((orcamento > (0)::double precision)) |
| universidade.departamento | fk_chefia | f | FOREIGN KEY (chefe) REFERENCES universidade.professor(mat_professor) ON UPDATE CASCADE ON DELETE SET NULL |
| universidade.departamento | pk_departamento | p | PRIMARY KEY (cod_depto) |
| universidade.curso | curso_pkey | p | PRIMARY KEY (idcurso) |
| universidade.curso | uq_curso | u | UNIQUE (nome, turno, campus, nivel) |
| universidade.estudante | fk_usuario | f | FOREIGN KEY (cpf) REFERENCES universidade.usuario(cpf) ON UPDATE CASCADE ON DELETE SET NULL |
| universidade.estudante | pk_estudante | p | PRIMARY KEY (mat_estudante) |
| universidade.estudante | uq_cpf | u | UNIQUE (cpf) |
| universidade.vinculo | fk_curso | f | FOREIGN KEY (curso) REFERENCES universidade.curso(idcurso) ON UPDATE CASCADE ON DELETE SET NULL |
| universidade.vinculo | fk_estudabte | f | FOREIGN KEY (mat_estudante) REFERENCES universidade.estudante(mat_estudante) ON UPDATE CASCADE ON DELETE SET NULL |
| universidade.vinculo | vinculo_pkey | p | PRIMARY KEY (idvinculo) |
| universidade.projeto | pk_projeto | p | PRIMARY KEY (id_projeto) |
| universidade.plano | fk_mat_estudante | f | FOREIGN KEY (mat_estudante) REFERENCES universidade.estudante(mat_estudante) ON UPDATE CASCADE ON DELETE SET NULL |
| universidade.plano | fk_professor | f | FOREIGN KEY (mat_professor) REFERENCES universidade.professor(mat_professor) ON UPDATE CASCADE ON DELETE SET NULL |
| universidade.plano | fk_projeto | f | FOREIGN KEY (id_projeto) REFERENCES universidade.projeto(id_projeto) ON UPDATE CASCADE ON DELETE CASCADE |
| universidade.plano | pk_plano | p | PRIMARY KEY (mat_estudante, ano) |
| universidade.disciplina | ck_creditos | c | CHECK (((1 <= creditos) AND (creditos < 12))) |
| universidade.disciplina | fk_pre_req | f | FOREIGN KEY (pre_req) REFERENCES universidade.disciplina(cod_disc) ON UPDATE CASCADE ON DELETE SET NULL |
| universidade.disciplina | fk_responsavel | f | FOREIGN KEY (depto_responsavel) REFERENCES universidade.departamento(cod_depto) ON UPDATE CASCADE ON DELETE SET NULL |
| universidade.disciplina | pk_disciplina | p | PRIMARY KEY (cod_disc) |
| universidade.semestre | pk_semestre | p | PRIMARY KEY (ano, semestre) |
| universidade.sala | pk_sala | p | PRIMARY KEY (id_sala) |
| universidade.horario | pk_horario | p | PRIMARY KEY (id_horario) |
| universidade.turma | fk_disciplina | f | FOREIGN KEY (cod_disc) REFERENCES universidade.disciplina(cod_disc) ON UPDATE CASCADE ON DELETE CASCADE |
| universidade.turma | fk_semestre | f | FOREIGN KEY (ano, semestre) REFERENCES universidade.semestre(ano, semestre) ON UPDATE CASCADE |
| universidade.turma | pk_turma | p | PRIMARY KEY (id_turma) |
| universidade.turma | uq_turma | u | UNIQUE (cod_disc, numero, semestre, ano) |
| universidade.leciona | fk_professor | f | FOREIGN KEY (mat_professor) REFERENCES universidade.professor(mat_professor) ON UPDATE CASCADE ON DELETE CASCADE |
| universidade.leciona | fk_turma | f | FOREIGN KEY (id_turma) REFERENCES universidade.turma(id_turma) ON UPDATE CASCADE ON DELETE CASCADE |
| universidade.leciona | pk_leciona | p | PRIMARY KEY (id_turma, mat_professor) |
| universidade.alocacao | pk_alocacao | p | PRIMARY KEY (id_turma, id_horario) |
| universidade.alocacao | uq_alocacao | u | UNIQUE (id_horario, id_sala) |
| universidade.cursa | fk_estudante | f | FOREIGN KEY (mat_estudante) REFERENCES universidade.estudante(mat_estudante) ON UPDATE CASCADE ON DELETE CASCADE |
| universidade.cursa | fk_turma | f | FOREIGN KEY (id_turma) REFERENCES universidade.turma(id_turma) ON UPDATE CASCADE ON DELETE CASCADE |
| universidade.cursa | pk_cursa | p | PRIMARY KEY (mat_estudante, id_turma) |
