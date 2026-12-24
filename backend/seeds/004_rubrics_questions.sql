-- CAT-30 · preguntas y rúbricas sintéticas del curso SQL básico.
INSERT INTO rubrics (id, criteria) VALUES
  ('bbbb0000-0000-0000-0000-000000000001', '[{"nombre":"exactitud","peso":0.6,"descripcion":"La respuesta identifica correctamente la cláusula o concepto SQL"},{"nombre":"claridad","peso":0.4,"descripcion":"La explicación es comprensible y sin rodeos"}]'::jsonb),
  ('bbbb0000-0000-0000-0000-000000000002', '[{"nombre":"sintaxis","peso":0.5,"descripcion":"La consulta usa sintaxis SQL válida"},{"nombre":"resultado","peso":0.5,"descripcion":"La consulta devuelve el conjunto esperado"}]'::jsonb)
ON CONFLICT (id) DO NOTHING;

INSERT INTO questions (id, topic_id, rubric_id, type, prompt, difficulty) VALUES
  ('cccc0000-0000-0000-0000-000000000001', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1', 'bbbb0000-0000-0000-0000-000000000001', 'multiple_choice', '¿Qué cláusula limita las filas devueltas por un SELECT?', 'facil'),
  ('cccc0000-0000-0000-0000-000000000002', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1', 'bbbb0000-0000-0000-0000-000000000001', 'short_answer', 'Explica con tus palabras para qué sirve SELECT DISTINCT.', 'media'),
  ('cccc0000-0000-0000-0000-000000000003', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa2', 'bbbb0000-0000-0000-0000-000000000002', 'short_answer', 'Escribe una consulta que devuelva los pedidos con total mayor a 100.', 'media'),
  ('cccc0000-0000-0000-0000-000000000004', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa2', 'bbbb0000-0000-0000-0000-000000000001', 'multiple_choice', '¿Qué operador combina dos condiciones que ambas deben cumplirse?', 'facil'),
  ('cccc0000-0000-0000-0000-000000000005', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa3', 'bbbb0000-0000-0000-0000-000000000002', 'short_answer', 'Escribe un INNER JOIN entre pedidos y clientes por cliente_id.', 'dificil'),
  ('cccc0000-0000-0000-0000-000000000006', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa3', 'bbbb0000-0000-0000-0000-000000000001', 'short_answer', '¿Qué diferencia hay entre INNER JOIN y LEFT JOIN?', 'dificil')
ON CONFLICT (id) DO NOTHING;