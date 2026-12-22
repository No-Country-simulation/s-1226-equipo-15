# Mini-plataforma de demo

Navegador → server.py (sesión) → API pública del tutor (clave de institución).
Solo usa la librería estándar de Python 3.10+.

## Local, con API simulada
    TUTOR_API_KEY=dev-key python mock_api.py
    # otra terminal
    export TUTOR_API_URL=http://localhost:8000 TUTOR_API_KEY=dev-key DEMO_PASSWORD=demo
    python seed.py && python server.py     # http://localhost:8080

## Tests
    python -m unittest -v

## Contrato asumido (cabecera X-API-Key, prefijo /students/{id})
| Ruta | Envía | Recibe |
|---|---|---|
| POST /chat | lesson_id, message | reply |
| POST /quizzes | lesson_id | quiz_id, questions[{id, prompt, options?}] |
| POST /quizzes/{quiz_id}/answers | answers[{question_id, answer}] | score (0-1), feedback |
| GET /progress | | topics[{topic, mastery 0-1}], history[{date, lesson_id, score}], recommendations[str] |
| GET /next-step | | lesson_id o null, reason |

Las dos rutas GET vienen del issue F4; sus campos y las rutas POST son supuestos.
Ajustar en `tutor_api.py` (rutas) y `static/index.html` (campos).

## Staging
1. Desplegar el Dockerfile con las variables de `.env.example` y `COOKIE_SECURE=1`.
2. Ejecutar `python seed.py` una vez contra la API de staging.
3. Recorrer: entrar → lección → chat → quiz → progreso → siguiente paso.
