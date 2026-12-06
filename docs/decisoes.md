# Decisões técnicas

## Etiquetas de evidência

- **[A]** artigo fornecido ao grupo e lido. Seus resultados sustentam direções no contexto medido, não são benchmark desta API.
- **[W]** documentação oficial, padrão ou artigo científico público consultado. Referências listadas no README.
- **[J]** julgamento de engenharia sem fonte. É escolha deste projeto, não resultado publicado.

## Decisões

| ID | Decisão | Evidência e limite |
|---|---|---|
| D1 | Constraints no PostgreSQL são a fonte de integridade; a API valida forma e traduz violações. | [W] Bailis et al. discutem limites de validações de unicidade/associação na aplicação sob concorrência; [A] Faraj e Yedilkhan contextualizam integridade relacional/NoSQL. Não inferimos concorrência de produção. |
| D2 | Python, FastAPI, PostgreSQL, Docker e SQL parametrizado com psycopg 3, sem ORM. | [A] Mabotha avalia FastAPI/PostgreSQL/Docker em ambiente local; Bonteanu e Nasr medem ORMs em Java/Python e contextos próprios. [J] SQL explícito foi escolhido por clareza didática; os artigos não provam que ORM seria inadequado aqui. |
| D3 | O repositório segue uma interface CRUD reaproveitável na Parte 2. | [A] Montolalu discute mapeamentos CRUD entre modelos de banco; as diferenças de consulta entre bancos continuam explícitas. |
| D4 | Violações de unicidade/FK retornam 409; dados inválidos retornam 422; ausência retorna 404. | [W] códigos PostgreSQL, psycopg 3 e RFC 9110. A associação de cada SQLSTATE a HTTP é [J], pois o RFC não prescreve esta tabela. |
| D5 | A API omite `senha`, exige `X-API-Key`, limita página/corpo/tempo, esconde documentação por padrão e usa conexão TLS. | [W] OWASP API Security Top 10. [A] Ed-Daoudi mede risco em aplicações mHealth. [J] chave compartilhada simples é adequada apenas à demonstração acadêmica. |
| D6 | Pool psycopg_pool configurável, com uma transação por requisição. | [W] HikariCP orienta cautela com pools grandes; é orientação Java/JDBC. [J] valores padrão 2–10 são um ponto inicial para instância pequena. |
| D7 | Nginx não participa do caminho principal; compose sobe somente a API. | [A] Mabotha inclui Nginx e discute requisições limitadas. [W] documentação do Nginx. [J] o proxy foi deixado como extra por não ser requisito do enunciado. |
| D8 | Não criamos índice no schema do professor; o experimento usa schema `bench`. | [A] Jung e Bose comparam padrões de leitura em contextos próprios; [W] Cybertec e Percona documentam custo de FKs sem índice e manutenção de índices. O seed é pequeno, portanto não afirmamos que o planner escolherá índice. |
| D9 | Medições descartam aquecimento, repetem rodadas e reportam percentis e ambiente. | [W] pgbench, Leitner e Cito, documentação AWS; [A] Dean e Barroso motivam percentis em serviços de escala muito maior. A analogia não prevê latência do RDS desta aplicação. Repetições mínimas são [J]. |
| D10 | EXPLAIN ANALYZE de escrita fica dentro de BEGIN/ROLLBACK; ANALYZE segue carga em lote. | [W] documentação PostgreSQL: EXPLAIN ANALYZE executa a instrução e estatísticas devem refletir a carga. |
| D11 | ETL incremental é extra; carga completa atende à avaliação descrita. | [W] documentação Apache Hop sobre captura por marca d'água; deletes não são detectados sem marca. A prioridade da carga completa segue o enunciado [J]. |

## Premissas específicas do dump

- O SQL do professor é copiado sem alteração; `pre_carga.sql` cria o schema antes, e `pos_carga.sql` corrige sequências de chaves explícitas.
- `turma` exige disciplina e semestre existentes; o CRUD não cria esses relacionamentos implicitamente. `POST /semestres` permite cadastrar períodos.
- `PATCH` permite alterar chaves primárias dos quatro recursos, deixando as ações `ON UPDATE CASCADE` do dump propagarem as referências. O CPF continua trafegando como string na API.
- CPF é recebido como texto numérico e convertido para `NUMERIC(13)`. Zeros à esquerda são preservados na representação da API por preenchimento até 11 dígitos; não se valida dígito verificador.
- `senha` existe em texto puro no seed original, mas não é incluída em projeções de leitura, retorno de escrita, erros ou evidências.
- `DELETE` respeita exclusivamente as ações FK definidas no script. Nenhum índice, coluna, trigger ou tabela é adicionado ao schema `universidade`.
- O database estrela `dw_turmas` é criado vazio. Nenhuma coluna de auditoria é aplicada, pois requer autorização docente.
- MongoDB não é um serviço do RDS PostgreSQL. A Parte 2 fica fora desta implementação; EC2 ou outro serviço é apenas uma hipótese a confirmar com o professor.
- A carga de seed do dump atual contém 16 tabelas, 27 turmas e 77 inscrições em `cursa`; valide as contagens no banco antes da apresentação.
