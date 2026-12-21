# F1 · Sesiones y mensajes

## Ejecutar
    pip install -r requirements.txt
    export JWT_SECRET="$(python -c 'import secrets;print(secrets.token_hex(32))')"
    uvicorn app.main:create_app --factory --reload
    python -m pytest -q

Documentación interactiva: /docs. Contrato exportado: openapi.json.
Base de datos: DATABASE_URL (por defecto SQLite; PostgreSQL requiere instalar su driver y no está probado).

## Autenticación
`Authorization: Bearer <JWT HS256>` con `sub` (id del estudiante) y `exp`.
La emisión del token (login) queda fuera de este sub-issue.

## Endpoints
| Método | Ruta | Cuerpo | Respuesta |
|---|---|---|---|
| POST | /sessions | {"course_id"} | 201 sesión |
| POST | /sessions/{id}/messages | {"content"} (1-4000) | 200 SSE |
| GET | /sessions/{id} | - | 200 sesión con mensajes |

SSE: `token` {text}; al final `done` {message_id, input_tokens, output_tokens} o `error` {error}.
El cliente web debe leerlo con fetch (EventSource no admite POST).
Errores: `{"error": {"code", "message", "details"}}`. Una sesión ajena devuelve 404.

## Conectar el tutor real
Implementar `Tutor` (app/tutor.py) y pasarlo a `create_app(tutor=...)`.

## Limitaciones
- El tutor actual es un placeholder: sin RAG ni modelo, registra 0 tokens.
- Un mensaje puede quedar en `pending` si el proceso muere durante la respuesta.
- Tablas creadas con create_all, sin migraciones.
- El acceso a base de datos es síncrono; suficiente para el MVP, no probado con carga.
- No se valida que course_id exista ni que el estudiante esté inscrito.
- Sin límite de peticiones ni bloqueo de mensajes simultáneos en una sesión.
