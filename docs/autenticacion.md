# Autenticación y autorización (CAT-39)

Implementado en `joseM/cat-feat`. Sigue D7: **clave de API por institución +
`student_id` validado en el servidor**. Decisiones ya confirmadas por el equipo
al final de la primera entrega.

## Contrato

Cabeceras:

| Cabecera | Valor | Uso |
| -- | -- | -- |
| `Authorization` | `Bearer alm_<token>` | Todas las rutas protegidas |
| `X-Student-Id` | UUID del estudiante | Rutas de estudiante |

El servidor resuelve la institución desde la clave y verifica que el
estudiante pertenezca a ella. El cliente nunca envía `institution_id` para
decidir el tenant.

```bash
curl -H 'Authorization: Bearer alm_xxx' \
     -H 'X-Student-Id: 33333333-3333-3333-3333-333333333333' \
     http://localhost:8000/auth/me
```

Rutas públicas: `GET /`, `/docs`, `GET /health`.

### Errores (formato único)

| Código | HTTP | Cuándo |
| -- | -- | -- |
| `unauthorized` | 401 | Falta/es inválida la clave, esquema distinto de Bearer, falta `X-Student-Id` o no es UUID |
| `forbidden` | 403 | El estudiante no pertenece a la institución de la clave |
| `not_found` | 404 | La clave a rotar/revocar no pertenece a la institución |
| `rate_limited` | 429 | Límite superado; incluye `Retry-After` |
| `rate_limit_unavailable` | 503 | Redis no disponible: **fallo cerrado**, se rechaza la petición |

Todas las respuestas incluyen `X-Request-ID` y `error.request_id`.

## Seguridad

- Clave `alm_<token>` generada con `secrets.token_urlsafe(32)`.
- Se guarda solo `sha256(clave)` (64 hex) y un prefijo público de 12 caracteres
  indexado. El token en claro se muestra una sola vez al emitirlo.
- Comparación con `hmac.compare_digest` (tiempo constante). Ningún log guarda la clave.

## Límite de peticiones (Redis)

`RedisRateLimiter` usa `INCR` + `EXPIRE` por id de clave, compartido entre
workers: 60 peticiones / 60 s por defecto (`rate_limit_per_minute`,
`rate_limit_window_seconds`, `redis_url`, `rate_limit_redis_prefix`).
Solo consumen cuota las claves válidas. Si Redis falla, la petición se rechaza
(fail closed) con 503. `FixedWindowRateLimiter` queda como alternativa en memoria
para tests y ejecución local.

## Administración de claves

Los endpoints usan **la misma clave de la institución**; no hay rol adicional.
La institución solo puede gestionar sus propias claves.

| Método | Ruta | Respuesta |
| -- | -- | -- |
| `POST` | `/admin/api-keys` | 201 + `{token, key_id}` |
| `POST` | `/admin/api-keys/{key_id}/rotate` | 200 + `{token, key_id}` |
| `POST` | `/admin/api-keys/{key_id}/revoke` | 204 |

Para la clave inicial (no se puede llamar al endpoint sin clave) existe el
script de arranque:

```bash
python -m scripts.api_keys create <institution_id>
python -m scripts.api_keys rotate <key_id>
python -m scripts.api_keys revoke <key_id>
```

El token devuelto por cualquiera de estas vías debe guardarse: no se muestra
dos veces.

## MCP

`AuthService` no depende de FastAPI. Expone `authenticate(token, student_id)`,
`authenticate_institution(token)` y los métodos de gestión. El servidor MCP
reutilizará este mismo servicio y contrato, sin lógica duplicada.

## Base de datos

`migrations/0001_auth_up.sql` crea `institutions` y `students` con
`IF NOT EXISTS` (CAT-15 puede haberlas creado) y es dueña de
`institution_api_keys`. `0001_auth_down.sql` elimina solo esa tabla.

```bash
psql "$DATABASE_URL" -f migrations/0001_auth_up.sql
psql "$DATABASE_URL" -f migrations/0001_auth_down.sql
```

## Capas

```
routes/{auth,admin}.py    HTTP y contrato OpenAPI
deps.py                   inyección de repositorios, Redis y principals
controllers/api_keys.py   traducción a respuestas (sin dominio)
services/auth.py          autenticación, autorización y gestión de claves
repositories/auth.py      consultas a institution_api_keys / students
core/security.py          generación, hash y comparación
core/rate_limit.py        limitadores en memoria y Redis
```

## Verificación

Local (sin servicios): `ruff check`, `ruff format --check`, `mypy app` y
`pytest`: **21 passed, 6 skipped**. Los 6 omitidos son los de integración;
necesitan Postgres y Redis y se ejecutan en CI (`ci.yml` ya levanta ambos
servicios y define `DATABASE_URL` y `REDIS_URL`). En local se omiten con un
mensaje, no fallan.

Tests de integración (`tests/test_auth_integration.py`, marcados
`@pytest.mark.integration`): aislamiento entre dos instituciones y dos
estudiantes con filas reales, clave revocada, rotación que invalida la clave
anterior, rate limit con Redis real, admin que no puede tocar otra
institución y migración `up`/`down` reversible en un schema aparte.

## Prueba en Postman

Archivos en `postman/`:

- `CAT-39.postman_collection.json`: 9 requests con tests (`pm.test`).
- `local.postman_environment.json`: variables `base_url`, `api_key`,
  `student_id`, `other_student_id`, `key_id`.

Arranque local:

```bash
docker run -d --name pg-cat39 -e POSTGRES_USER=test -e POSTGRES_PASSWORD=test -e POSTGRES_DB=test -p 5432:5432 pgvector/pgvector:pg16
docker run -d --name redis-cat39 -p 6379:6379 redis:7-alpine
cd backend
copy .env.example .env
psql "$DATABASE_URL" -f migrations/0001_auth_up.sql
psql "$DATABASE_URL" -f seeds/001_auth_demo.sql
python -m scripts.api_keys create 11111111-1111-1111-1111-111111111111
uvicorn app.main:create_app --factory --reload
```

Importa ambos JSON en Postman, selecciona el entorno y pega el token impreso
por el script en la variable `api_key` (tipo `secret`). El request de crear
clave guarda `key_id` y `new_api_key` automáticamente. Para ver el 429, pon
`RATE_LIMIT_PER_MINUTE=2` en `.env`, reinicia y envía tres veces el request de
rate limit.