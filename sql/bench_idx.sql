CREATE INDEX IF NOT EXISTS ix_bench_cursa_turma ON bench.cursa(id_turma);
CREATE INDEX IF NOT EXISTS ix_bench_leciona_prof ON bench.leciona(mat_professor);
ANALYZE bench.cursa; ANALYZE bench.leciona;
