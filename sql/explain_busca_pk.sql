EXPLAIN (ANALYZE, BUFFERS)
SELECT cpf, nome, data_nascimento, email, telefone, login
FROM universidade.usuario
WHERE cpf = 11111111100;
