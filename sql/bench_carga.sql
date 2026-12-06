SELECT setseed(0.42);
INSERT INTO bench.professor SELECT 'P' || lpad(g::text, 6, '0') FROM generate_series(1, :n_prof) g;
INSERT INTO bench.turma
  SELECT g, 'DISC' || lpad(((g % 500) + 1)::text, 3, '0'), (g / 500) + 1,
         (2020 + (g % 7))::smallint, ((g % 2) + 1)::smallint
  FROM generate_series(1, :n_turma) g;
INSERT INTO bench.leciona
  SELECT g, 'P' || lpad((1 + (g % :n_prof))::text, 6, '0') FROM generate_series(1, :n_turma) g;
INSERT INTO bench.leciona
  SELECT g, 'P' || lpad((1 + ((g * 7) % :n_prof))::text, 6, '0') FROM generate_series(1, :n_turma, 2) g
  ON CONFLICT DO NOTHING;
INSERT INTO bench.cursa
  SELECT 'E' || lpad(((t * 31 + a) % 1000000)::text, 6, '0'), t,
         CASE WHEN random() < 0.1 THEN NULL ELSE round((random() * 10)::numeric, 1)::real END
  FROM generate_series(1, :n_turma) t, generate_series(1, :n_aluno_por_turma) a
  ON CONFLICT DO NOTHING;
ANALYZE bench.professor; ANALYZE bench.turma; ANALYZE bench.leciona; ANALYZE bench.cursa;
