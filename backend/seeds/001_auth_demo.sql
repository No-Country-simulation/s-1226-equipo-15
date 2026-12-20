-- Datos sinteticos para probar CAT-39 en local / Postman.
-- IDs fijos para que coincidan con docs/autenticacion.md y los tests.
INSERT INTO institutions (id, name)
VALUES ('11111111-1111-1111-1111-111111111111', 'Institucion sintetica demo')
ON CONFLICT (id) DO NOTHING;

INSERT INTO students (id, institution_id, student_code, name, email)
VALUES (
  '33333333-3333-3333-3333-333333333333',
  '11111111-1111-1111-1111-111111111111',
  'SYN-001',
  'Estudiante sintetico demo',
  'estudiante@sintetico.edu'
)
ON CONFLICT (id) DO NOTHING;