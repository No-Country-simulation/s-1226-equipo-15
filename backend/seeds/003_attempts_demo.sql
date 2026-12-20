-- CAT-28 · intentos sintéticos con errores repetidos por tema.
INSERT INTO attempts (id, student_id, topic_id, answer, score, error_type) VALUES
  ('99999999-9999-9999-9999-999999999991', '33333333-3333-3333-3333-333333333331', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa3', 'SELECT * FROMventas JOIN clientes', 4.5, 'join_sin_condicion'),
  ('99999999-9999-9999-9999-999999999992', '33333333-3333-3333-3333-333333333331', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa3', 'JOIN sin ON', 5.0, 'join_sin_condicion'),
  ('99999999-9999-9999-9999-999999999993', '33333333-3333-3333-3333-333333333331', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1', 'SELECT columnas', 7.0, NULL)
ON CONFLICT (id) DO NOTHING;