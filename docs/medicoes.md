# Plano de medições (hipóteses antes da execução)

As medições são opcionais e somente rodam no schema isolado `bench`; nunca alteram `universidade` nem `dw_turmas`.

- **H1 [W]:** excluir turma/professor pode ficar mais lento sem índice nas colunas de origem das FKs que disparam cascatas; a diferença pode crescer com o volume.
- **H2 [W]:** índices adicionais podem reduzir a vazão de INSERT em `cursa`; a magnitude pode ser pequena e precisa ser medida.
- **H3 [W]:** busca por PK no seed pequeno pode usar Seq Scan, e o plano pode mudar quando o volume cresce.

## Protocolo

1. Registre classe/região do RDS, versão do PostgreSQL, cliente/rede, volume e `shared_buffers`.
2. Carregue dados em `bench` com `psql -v n_prof=2000 -v n_turma=50000 -v n_aluno_por_turma=10 -f sql/bench_schema.sql -f sql/bench_carga.sql`.
3. Descarte aquecimento; use pelo menos 30 execuções para pontos isolados e pelo menos 5 rodadas de pgbench [J].
4. Rode pgbench por 300 segundos ou mais, com `-l`; calcule média, p50, p95, p99 e máximo com `python bench/percentis.py 'pgbench_log.*'`.
5. Repita em dois horários, alterne aleatoriamente os estados com/sem índice e anote créditos de CPU observados. Interprete estes itens como protocolo, não como fatos do RDS.
6. `sql/bench_explain_delete.sql` envolve as exclusões em `BEGIN`/`ROLLBACK`; altere o ID entre repetições.
7. Relate resultados nulos ou contrários à hipótese. Não copie os números de uma execução PostgreSQL local como resultado do RDS.

Nenhuma rodada de benchmark foi feita automaticamente durante a implementação.
