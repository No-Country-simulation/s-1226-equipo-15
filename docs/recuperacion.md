# Contenido vectorial, sesiones y mensajes (CAT-20)

Implementado en `joseM/cat-feat` sobre el modelo de `docs/modelo-datos.dbml`.

## Esquema (`migrations/0002_rag_*`)

- Habilita la extensión `vector` (pgvector). La extensión pertenece a CAT-15,
  por eso el `down` no la elimina.
- `courses` y `topics` se crean con `IF NOT EXISTS` para no chocar con CAT-15.
- `content_chunks`: `topic_id`, `resource_id`, `text`, `embedding vector(1536)`,
  `source_ref`, `created_at`.
- Índice HNSW por similitud coseno:
  `USING hnsw (embedding vector_cosine_ops)`.
- `sessions`: `student_id`, `course_id`, `topic_id`, `started_at`, `ended_at`,
  `status`, `end_reason`, `last_activity_at` (D17).
- `messages`: `session_id`, `role` con check `user|assistant`, `content`, `created_at`.
- `resources` se crea en versión mínima (D16) y `content_chunks.resource_id` la referencia con FK. `teacher_id` y `group_id` se guardan sin FK hasta que existan esas tablas.

## Recuperación

`RetrievalService.retrieve(query, topic_id?, k)`:

1. Convierte la pregunta a vector con un `Embedder` inyectado.
2. Valida la dimensión (1536) antes de consultar.
3. `ContentChunkRepository.search` ordena por `cosine_distance` y limita a `k`
   (1–100), con filtro opcional por tema.

El proveedor de embeddings es un protocolo, no una librería concreta: cuando
CAT-18 cierre D5 se cambia la implementación sin tocar la consulta. Mientras
tanto `FakeEmbedder` da vectores deterministas para tests y desarrollo.

```python
service = RetrievalService(ContentChunkRepository(session), FakeEmbedder())
chunks = await service.retrieve("¿qué es una transacción?", topic_id=topic, k=5)
```

## Capas

```
app/services/retrieval.py     Servicio de recuperación (sin FastAPI)
app/repositories/content.py   Consulta vectorial top-k
app/db/models/                content_chunk, session, message
migrations/0002_rag_*.sql     Up/down reversibles
```

## Verificación

- Unitarios: filtro por tema, `k`, dimensión del embedding, `FakeEmbedder`.
- Integración (requieren Postgres + pgvector, se omiten si no hay servicio):
  top-k global y por tema, uso del índice HNSW vía `EXPLAIN` con
  `enable_seqscan = off`, y migración `up`/`down` en un schema aparte.
- Local: 25 passed, 9 skipped. En CI corren los 9 con la imagen pgvector
  configurada en `ci.yml`.

## Decisiones pendientes

- D5 sigue abierta: la dimensión 1536 debe confirmarse contra el modelo de
  embeddings elegido en CAT-18.
- Tipo de índice: HNSW (mejor recall/latencia, más memoria) vs IVFFlat.
- Completar `resources` (archivo, grupo, visibilidad por docente) cuando se implemente la carga de material.