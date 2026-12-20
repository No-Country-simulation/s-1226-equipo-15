-- CAT-26 · datos sintéticos con perfiles variados (sin datos personales reales).
INSERT INTO institutions (id, name)
VALUES ('11111111-1111-1111-1111-111111111111', 'Institución sintética demo')
ON CONFLICT (id) DO NOTHING;

INSERT INTO students (id, institution_id, student_code, name, email) VALUES
  ('33333333-3333-3333-3333-333333333331', '11111111-1111-1111-1111-111111111111', 'SYN-002', 'Estudiante sintético 2', 's2@sintetico.edu'),
  ('33333333-3333-3333-3333-333333333332', '11111111-1111-1111-1111-111111111111', 'SYN-003', 'Estudiante sintético 3', 's3@sintetico.edu'),
  ('33333333-3333-3333-3333-333333333333', '11111111-1111-1111-1111-111111111111', 'SYN-004', 'Estudiante sintético 4', 's4@sintetico.edu'),
  ('33333333-3333-3333-3333-333333333334', '11111111-1111-1111-1111-111111111111', 'SYN-005', 'Estudiante sintético 5', 's5@sintetico.edu')
ON CONFLICT (id) DO NOTHING;

INSERT INTO courses (id, institution_id, title, description)
VALUES ('cccccccc-cccc-cccc-cccc-cccccccccccc', '11111111-1111-1111-1111-111111111111', 'SQL básico', 'Curso sintético de referencia')
ON CONFLICT (id) DO NOTHING;

INSERT INTO topics (id, course_id, title, position) VALUES
  ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1', 'cccccccc-cccc-cccc-cccc-cccccccccccc', 'SELECT básico', 1),
  ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa2', 'cccccccc-cccc-cccc-cccc-cccccccccccc', 'WHERE y filtros', 2),
  ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa3', 'cccccccc-cccc-cccc-cccc-cccccccccccc', 'JOINs', 3)
ON CONFLICT (id) DO NOTHING;

-- Perfiles variados: alto, medio, bajo y mixto (nivel 0–1 = nota/10, D14).
INSERT INTO mastery (student_id, topic_id, level, attempts_count) VALUES
  ('33333333-3333-3333-3333-333333333331', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1', 0.9200, 8),
  ('33333333-3333-3333-3333-333333333331', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa2', 0.8600, 6),
  ('33333333-3333-3333-3333-333333333332', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1', 0.6800, 5),
  ('33333333-3333-3333-3333-333333333332', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa2', 0.5500, 7),
  ('33333333-3333-3333-3333-333333333333', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1', 0.4200, 9),
  ('33333333-3333-3333-3333-333333333333', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa3', 0.3100, 4),
  ('33333333-3333-3333-3333-333333333334', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1', 0.7500, 3),
  ('33333333-3333-3333-3333-333333333334', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa3', 0.8800, 5)
ON CONFLICT (student_id, topic_id) DO NOTHING;