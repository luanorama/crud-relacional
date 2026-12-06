# Contrato de dados para a Parte 3

## Acesso

- Fonte relacional: `universidade_db`, usuário `hop_reader`, TLS (`sslmode=require`), apenas `SELECT` no schema `universidade`.
- Destino: `dw_turmas`, usuário `hop_etl`, proprietário do database estrela. O DW deve permanecer vazio até a execução do pipeline na avaliação.
- O usuário da API `app_crud` tem DML no schema de origem, sem DDL.

## Chaves de dimensão e armadilhas

- Professor: `mat_professor`; nomes não são únicos (por exemplo, Prof A, Prof F, Prof I e Prof G).
- Departamento: `cod_depto`; DCOMP e DCOM2 compartilham nome.
- Disciplina: `cod_disc`.
- Semestre: chave composta `(ano, semestre)`.
- Turma: `id_turma`; uma turma se relaciona com docentes via `leciona`, portanto o grão da fato depende da decisão de modelagem da Parte 3.

## Consultas de referência

Métricas por turma; notas ausentes não contam para média/aprovação/reprovação:

```sql
SELECT t.id_turma, t.cod_disc, t.numero, t.ano, t.semestre,
       COALESCE(m.matriculados, 0) AS matriculados,
       m.media, m.aprovados, m.reprovados
FROM universidade.turma t
LEFT JOIN (
    SELECT id_turma,
           COUNT(*) AS matriculados,
           ROUND(AVG(nota)::numeric, 2) AS media,
           CASE WHEN COUNT(nota) = 0 THEN NULL
                ELSE COUNT(*) FILTER (WHERE nota >= 5) END AS aprovados,
           CASE WHEN COUNT(nota) = 0 THEN NULL
                ELSE COUNT(*) FILTER (WHERE nota < 5) END AS reprovados
    FROM universidade.cursa
    GROUP BY id_turma
) m USING (id_turma)
ORDER BY t.id_turma;
```

Dados de professor sem assumir nome único:

```sql
SELECT p.mat_professor, u.nome, p.tipo_jornada_trabalho, p.formacao, p.departamento
FROM universidade.professor p
LEFT JOIN universidade.usuario u ON u.cpf = p.cpf;
```

O seed tem períodos 2017.2 e 2019.1; turmas inseridas para demonstração podem cobrir um período adicional cadastrado pela API. Os CSVs de ensino cobrem turmas de 2020 a 2026; alinhe caixa, acentuação, siglas e códigos antes de unir fontes. A carga original continua disponível e as linhas adicionadas pelo CRUD são identificáveis em `evidencias/linhas_inseridas.csv`.
