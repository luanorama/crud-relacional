# CRUD Relacional — Universidade

API REST em Python/FastAPI para executar CRUD de `usuario`, `professor`, `turma` e `leciona` no PostgreSQL 16. O script original cria as 16 tabelas usadas nas três partes do trabalho. A API abre uma transação por requisição, deixa constraints de integridade no banco e usa SQL parametrizado via psycopg 3.

## Evidência e limites das decisões

- **[A]** artigo do conjunto do grupo que foi lido. Os artigos sustentam direções no contexto medido; não são benchmarks deste projeto.
- **[W]** documentação oficial, padrão ou artigo público consultado e conferido; fontes ao fim deste documento.
- **[J]** escolha de engenharia sem fonte publicada. A lista de escolhas está também em `docs/decisoes.md`.

| ID | Decisão | Evidência / limite |
|---|---|---|
| D1 | Integridade definida por PK, UNIQUE, FK, CHECK e NOT NULL do PostgreSQL. A API valida formato e traduz violações. | [W] Bailis et al.; [A] Faraj 2022 e Yedilkhan 2023. Os trabalhos não demonstram concorrência desta aplicação. |
| D2 | Python, FastAPI, psycopg 3, Docker e SQL explícito, sem ORM. | [A] Mabotha 2024, Bonteanu 2023 e Nasr et al. 2026 medem ambientes próprios. [J] SQL explícito foi escolhido por clareza didática; os estudos não provam que ORM seria inadequado aqui. |
| D3 | Interface `Repositorio` comum para a versão relacional e a futura versão MongoDB. | [A] Montolalu 2023 discute mapeamento CRUD entre bancos; não elimina diferenças de consultas. |
| D4 | SQLSTATE → HTTP: `23505`/`23503` em 409; `23502`/`23514`/`22xxx` mapeados em 422; ausência em 404. | [W] PostgreSQL, psycopg 3 e RFC 9110. A associação específica é [J], pois o RFC não fixa a tabela. |
| D5 | Chave `X-API-Key`, `senha` excluída de respostas, limite de páginas/corpo/tempo, Swagger opcional e SSL para o banco. | [W] OWASP API Security Top 10; [A] Ed-Daoudi 2025. [J] chave compartilhada serve à demonstração acadêmica. |
| D6 | Pool `psycopg_pool` configurável e uma transação por requisição. | [W] guia HikariCP é orientação de Java/JDBC. [J] defaults de 2 a 10 são ponto de partida, não dimensionamento medido. |
| D7 | Nginx é opcional e fora do caminho padrão. | [A] Mabotha 2024; [W] documentação Nginx; [J] custo-benefício, pois o enunciado não pede proxy. |
| D8 | Sem índices novos no schema `universidade`; demonstração de índices fica no schema `bench`. | [A] Jung 2015 e Bose 2025; [W] Cybertec e Percona. Os artigos e exemplos não preveem o plano do seed pequeno. |
| D9 | Medições registram ambiente, descartam aquecimento, repetem rodadas e mostram percentis. | [W] pgbench, Leitner e Cito 2016 e documentação AWS; [A] Dean e Barroso 2013 por analogia limitada. Repetições mínimas são [J]. |
| D10 | EXPLAIN ANALYZE de escrita dentro de transação revertida; ANALYZE depois de carga em lote. | [W] documentação PostgreSQL. |
| D11 | ETL incremental é extra; carga completa atende ao roteiro da avaliação. | [W] documentação Apache Hop sobre marcas d'água; escolha de escopo [J]. |

Os números de artigos são os da bibliografia fornecida pelo grupo; não são medições locais. Não se usa a comparação Kafka/CRUD como argumento sobre ORM. Não usamos Kafka, Cassandra, Snowflake, Firebase ou ORM.

## Estrutura

- `sql/universidade.sql`: cópia byte a byte do dump recebido. SHA-256: `947F086DFAAAD1092831AD6FC677DEFD806E779631FA3BB4414BB7B333DFC9F6`.
- `sql/pre_carga.sql`, `pos_carga.sql`, `papeis.sql`, `dw.sql`: preparação, ajuste idempotente das sequências e papéis.
- `src/app`: API (`main.py`, `config.py`, `db.py`), validação e segurança (`esquemas.py`, `erros.py`, `seguranca.py`), rotas em `rotas/`, regras de criação em `servicos.py`, repositórios em `repositorios/` e registro sanitizado em `evidencia.py`.
- `scripts/demo_crud.py`: demonstra operações somente sobre registros criados pela demonstração; grava snapshots sem `senha` em `evidencias/` e lista os registros criados/excluídos em `linhas_inseridas.csv`.
- `docs/contrato_parte3.md`: interfaces com Apache Hop e chaves sugeridas.
- `sql/bench_*`, `bench/`: experimento opcional isolado no schema `bench`.

A Parte 2/MongoDB está fora desta entrega. O RDS PostgreSQL não hospeda MongoDB; EC2 ou outro serviço é uma hipótese que o grupo deve confirmar com o professor.

## Preparar PostgreSQL no AWS RDS

1. Crie uma instância **RDS for PostgreSQL 16** e o database inicial `universidade_db`. Escolha uma classe pequena e região próxima à equipe. Esta entrega roda a API localmente em Docker; para ela acessar o RDS diretamente do computador, marque **Public access = Yes**. Isso expõe o endpoint à internet, então restrinja o acesso no Security Group ao IP atual da equipe. Para manter o banco privado, hospede a API dentro da mesma VPC (ou configure VPN/túnel) e permita o tráfego vindo do Security Group da API.
2. No Security Group do RDS, crie entrada TCP 5432 com origem **My IP** para o computador de desenvolvimento. No dia, atualize a regra para o IP público de saída do computador da apresentação. Para acesso de outros computadores, adicione somente IPs autorizados. Nunca libere `0.0.0.0/0`.
3. Confirme conectividade do computador autorizado usando `psql` com `sslmode=require`. O campo Public access habilita a rota externa; o Security Group ainda precisa autorizar o IP de saída correspondente.
4. Defina variáveis protegidas no terminal do Git Bash/WSL, sem as gravar no repositório: `DB_HOST`, `DB_PORT`, `DB_NAME=universidade_db`, `DB_ADMIN_USER`, `DB_ADMIN_PASSWORD`, `APP_PASSWORD`, `HOP_READER_PASSWORD`, `HOP_ETL_PASSWORD` e `DB_SSLMODE=require`.
5. Rode `bash scripts/carga_inicial.sh` uma vez. O script prepara o schema vazio, executa o SQL original, ajusta as sequências, cria os papéis e cria `dw_turmas` vazio. Depois confirme a matriz com `python scripts/gerar_matriz_restricoes.py` usando `DATABASE_URL` e `DB_SSLMODE`.
6. A carga verifica `universidade.turma`: uma segunda execução é recusada. Para reconstruir o seed e apagar dados da API, use `bash scripts/carga_inicial.sh --recriar` e digite o nome exato do database quando solicitado. O `DROP SCHEMA ... CASCADE` original é destrutivo.
7. RDS PostgreSQL 15+ usa `rds.force_ssl=1` por padrão; a aplicação e o Hop devem conectar com TLS. Antes da avaliação, verifique se a instância está ligada: um RDS parado volta a iniciar automaticamente após o período máximo de parada configurado pela AWS.

O script do professor nunca é editado. `pos_carga.sql` é necessário porque o seed fornece IDs explícitos para `turma`, `curso` e `vinculo`, sem avançar suas sequências.

## Configurar e iniciar a API

Copie `.env.example` para `.env` e informe os valores de conexão e uma chave aleatória longa em `API_KEY`. O `.env` está ignorado pelo Git. Para avaliação, configure `DOCS_ATIVO=true`; fora da apresentação, mantenha `false`. Para registrar evidências durante a demonstração, configure `EVIDENCIAS_ATIVAS=true`; o compose monta `evidencias/` para persistir os arquivos no projeto.

### Docker

```bash
docker compose up --build -d
```

O compose sobe apenas a API, na porta 8000; o PostgreSQL fica no RDS. Abra `http://localhost:8000/docs`, pressione **Authorize** e informe a chave configurada. Teste `/healthz` para confirmar que o processo iniciou. O endpoint não testa o banco.

### Execução local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=src
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

No PowerShell, ative `.venv\Scripts\Activate.ps1` e use `$env:PYTHONPATH='src'`. Variáveis da conexão seguem `.env.example`.

## Endpoints

| Recurso | Rotas |
|---|---|
| Usuários | `POST/GET /usuarios`; `GET/PATCH/DELETE /usuarios/{cpf}` |
| Professores | `POST/GET /professores`; `GET/PATCH/DELETE /professores/{mat_professor}`. O POST aceita `cpf` existente ou `usuario` aninhado na mesma transação. |
| Turmas | `POST/GET /turmas`; `GET/PATCH/DELETE /turmas/{id_turma}`; filtros `ano`, `semestre`, `cod_disc`. |
| Leciona | `POST/GET /leciona`; `GET/PATCH/DELETE /leciona/{id_turma}/{mat_professor}`. |
| Auxiliares | `GET /departamentos`, `GET /disciplinas`, `GET /semestres`, `POST /semestres`. |

CPF trafega como string; zeros à esquerda são repostos até onze dígitos. A senha pode entrar na gravação, mas nunca é retornada. O PATCH pode alterar chaves e deixa as regras `ON UPDATE CASCADE` do banco propagarem as referências. Campos JSON conservam os nomes originais, inclusive `data_fom` e `tipo_jornada_trabalho`. `cod_disc`, `numero`, `ano` e `semestre` são obrigatórios na criação de turma; cadastre um semestre novo antes de inserir turma em período ausente. Relações e cascatas seguem o dump sem reescrita.

## Testes locais (nunca contra o RDS)

```bash
docker compose -f docker-compose.test.yml down --volumes --remove-orphans
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit --exit-code-from tests
docker compose -f docker-compose.test.yml down --volumes --remove-orphans
```

O primeiro comando remove somente os contêineres e o volume nomeado do ambiente local de teste, garantindo banco limpo por rodada. O compose cria PostgreSQL 16, carrega o dump original e roda os testes em outro container na rede local. Os testes cobrem contagens do seed, CRUD, arrays, erros, cascatas, concorrência, chave da API, SQL parametrizado, não exposição de senha e privilégios de leitura. Não apontam para o RDS.

## Evidências da demonstração

Com `EVIDENCIAS_ATIVAS=true` definido no `.env` da API antes de iniciá-la, e `API_URL`/`API_KEY` definidos no terminal:

```bash
python scripts/demo_crud.py
```

Cada operação escreve um Markdown com snapshots, SQL parametrizado e parâmetros sanitizados em `evidencias/AAAA-MM-DD_HHMMSS_<operacao>.md`; `evidencias/linhas_inseridas.csv` registra tabelas, chaves e horários. A demonstração cria usuário/professor/turma/leciona próprios e só atualiza ou apaga esses registros. Usa o semestre 2026.1, cadastrando-o se ainda não existir; o seed só contém 2017.2 e 2019.1.

## EXPLAIN de busca por chave primária

Execute no database carregado e guarde a saída observada:

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT cpf, nome, data_nascimento, email, telefone, login
FROM universidade.usuario
WHERE cpf = 11111111100;
```

O SQL também está em `sql/explain_busca_pk.sql`; `python scripts/explain_busca.py` executa e imprime o plano conectado pelo `DATABASE_URL`.

No banco de teste PostgreSQL 16.16, o plano observado foi `Index Scan using pk_usuario on usuario`, com `Index Cond` para o CPF, uma linha real e duas páginas de buffer compartilhado em cache. A busca por igualdade usa a chave primária. O tempo observado foi de 0,253 ms, apenas naquela execução local; planejamento e execução variam entre máquinas e rodadas. Compare com a saída que aparecer no RDS e reporte o plano real. Esse é um plano de leitura; `EXPLAIN ANALYZE` em escrita executa a alteração. Os scripts do benchmark revertem exclusões com `ROLLBACK`.

## Checklist no dia da avaliação

- [ ] RDS ligado (confira na véspera e no dia).
- [ ] Security Group inclui o IP de saída do computador de apresentação.
- [ ] Conexão testada de outra rede autorizada com SSL.
- [ ] `evidencias/linhas_inseridas.csv` confere com as linhas de demonstração no banco.
- [ ] `dw_turmas` continua vazio antes de rodar o ETL; `hop_reader` e `hop_etl` conectam com as permissões definidas.
- [ ] Snapshot do RDS feito.
- [ ] `universidade.sql` mantém o hash registrado acima.

## Referências [W]

- Bailis, P.; Fekete, A.; Franklin, M. J.; Ghodsi, A.; Hellerstein, J. M.; Stoica, I. *Feral Concurrency Control: An Empirical Investigation of Modern Application Integrity*. ACM SIGMOD 2015.
- Leitner, P.; Cito, J. *Patterns in the Chaos — A Study of Performance Variation and Predictability in Public IaaS Clouds*. ACM Transactions on Internet Technology 16(3), 2016.
- PostgreSQL 16, [EXPLAIN](https://www.postgresql.org/docs/16/sql-explain.html), [ANALYZE](https://www.postgresql.org/docs/16/sql-analyze.html), [pgbench](https://www.postgresql.org/docs/16/pgbench.html) e [códigos de erro](https://www.postgresql.org/docs/16/errcodes-appendix.html).
- Psycopg 3, [exceções e diagnóstico de constraints](https://www.psycopg.org/psycopg3/docs/api/errors.html).
- [RFC 9110 — HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110).
- [OWASP API Security Top 10 (2023)](https://api-security.owasp.org/editions/2023/en/0x00-header/).
- [HikariCP — About Pool Sizing](https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing).
- [Nginx — limit_req](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html).
- Cybertec, [Index your foreign key](https://www.cybertec-postgresql.com/en/index-your-foreign-key/); Percona, [PostgreSQL indexes can hurt you](https://www.percona.com/blog/postgresql-indexes-can-hurt-you-negative-effects-and-the-costs-involved/).
- Apache Hop, [Change Data Capture](https://hop.apache.org/manual/latest/how-to-guides/change-data-capture.html).
- AWS, [SSL com RDS PostgreSQL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL.Concepts.General.SSL.html), [instâncias burstable](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html) e [parar/iniciar instâncias](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_StopInstance.html).

## Artigos [A] do conjunto do grupo

- Bonteanu, A.-M.; Tudose, C.; Anghel, A. M. *Multi-Platform Performance Analysis for CRUD Operations in Relational Databases from Java Programs using Spring Data JPA*. ATEE 2023. DOI: 10.1109/ATEE58038.2023.10108212.
- Bonteanu, A.-M.; Tudose, C.; Anghel, A. M. *Performance analysis for CRUD operations in relational databases from Java programs using Hibernate*. CSCS 2023. DOI não confirmado no PDF do grupo.
- Mabotha, E.; Mabunda, N. E. *Performance Evaluation of a Dynamic RESTful API Using FastAPI, Docker and Nginx*. IEEE GEC 2024. DOI: 10.1109/GEC61857.2024.10881712.
- Montolalu, B. *SQL And NoSQL Object Database Mapping To Support CRUD Operation*. ICITCOM 2023. DOI: 10.1109/ICITCOM60176.2023.10442056.
- Faraj, H. A. *Moving RDBMS to NoSQL Paradigms*. CSCI 2022. DOI: 10.1109/CSCI58124.2022.00125.
- Yedilkhan, D.; Mukasheva, A. et al. *Performance Analysis of Scaling NoSQL vs SQL: A Comparative Study of MongoDB, Cassandra, and PostgreSQL*. IEEE SIST 2023. DOI: 10.1109/SIST58284.2023.10223568.
- Jung, M.-G.; Youn, S.-A.; Bae, J.; Choi, Y.-L. *A Study on Data Input and Output Performance Comparison of MongoDB and PostgreSQL in the Big Data Environment*. DTA 2015. DOI: 10.1109/DTA.2015.14.
- Bose, S.; Rao, S. S. et al. *A Comparative Analysis on the Differences Between Client-Side Databases and Server-Side Databases*. ICACRS 2025. DOI truncado no PDF do grupo.
- Ed-Daoudi, M.; Moumane, K. *Performance and Security in AI-Driven mHealth: a Comparative Evaluation of PostgreSQL, MongoDB, and Firebase for Endometriosis Management*. WINCOM 2025. DOI truncado no PDF do grupo.
- Nasr, M.; El-Ramly, M.; Abdelqawy, D. *How Portable is ORM Query Performance? Evidence from Four Database Systems*. IJACSA 17(10), 2026. PDF do grupo lido e valores conferidos no texto.
- Dean, J.; Barroso, L. A. *The Tail at Scale*. Communications of the ACM 56(2), 2013, p. 74–80. DOI: 10.1145/2408776.2408794.
- Akshay R. et al. *Event Sourcing with Kafka Streams: A Comprehensive Benchmark Against CRUD for Financial Workloads*. COMSNETS 2026 (poster). DOI: 10.1109/COMSNETS67989.2026.11418216. O resultado ali citado compara Kafka com CRUD, não mede ORM.

Os contextos e limites da evidência estão detalhados em `docs/decisoes.md`.
