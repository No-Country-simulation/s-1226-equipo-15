# Dominio por tema: `mastery` (CAT-26)

Implementado en `joseM/cat-feat`. La tabla usa `student_id` y no `user_id`
(D10: cada rol es su propia tabla) y el nivel va de 0 a 1 (D14: `nota / 10`).

## Esquema (`migrations/0003_mastery_*`)

```text
mastery
  student_id      uuid  NOT NULL  FK students(id) ON DELETE CASCADE
  topic_id        uuid  NOT NULL  FK topics(id)   ON DELETE CASCADE
  level           numeric(5,4)   CHECK 0 <= level <= 1
  attempts_count  integer        CHECK >= 0
  updated_at      timestamptz
  PRIMARY KEY (student_id, topic_id)
  INDEX ix_mastery_student_id (student_id)
```

La clave compuesta resuelve la relación N a M entre estudiantes y temas.
Los borrados en cascada evitan huérfanos si se elimina un estudiante o tema.

## Seeds

`seeds/002_mastery_demo.sql` carga datos **sintéticos** con perfiles variados
(alto, medio, bajo y mixto) sobre el curso SQL básico. Es idempotente
(`ON CONFLICT DO NOTHING`).

```bash
psql "$DATABASE_URL" -f seeds/002_mastery_demo.sql
```

## Lectura

`MasteryRepository.list_for_student(student_id)` devuelve el perfil completo;
`get(student_id, topic_id)` un tema concreto. Las escrituras (cálculo del
nivel y errores recurrentes) llegan con CAT-27.

```python
repo = MasteryRepository(session)
perfil = await repo.list_for_student(student_id)
```

## Derivados en Figma

Con el nivel en 0–1: **Bueno ≥ 0.8**, **Medio 0.6–0.79**, **Bajo < 0.6**
(equivalente a las notas 8 / 6–7.9 / < 6 de la pantalla de estudiantes).

## Verificación

Tests de integración (requieren Postgres; se omiten si no hay servicio):
clave compuesta y restricción de nivel, existencia del índice, seeds variados
y migración `up`/`down` en un schema aparte. En local: 25 passed, 13 skipped;
en CI corren los 13 con la imagen pgvector de `ci.yml`.