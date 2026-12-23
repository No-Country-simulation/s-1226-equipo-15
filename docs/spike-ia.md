# Spike de IA: proveedor y salidas estructuradas (CAT-18)

Cierra **D5** para la simulación. No es una decisión de producción: el objetivo
es que la app se pueda probar internamente y demonstrar en el demo day sin
tarjeta ni modelo local.

## Decisión

- **Chat**: Groq Free, modelo `openai/gpt-oss-120b`, endpoint OpenAI-compatible
  `https://api.groq.com/openai/v1`.
- **Límites del plan gratuito**: 10 req/min, 100 req/día, 8K tokens/min,
  200K tokens/día (por organización).
- **Modo demo**: si no hay `LLM_API_KEY`, `create_text_generator` usa
  `DemoTextGenerator` y devuelve una respuesta fija de demostración.
- **Fallo del proveedor**: si Groq falla o devuelve una respuesta vacía,
  `GroqTextGenerator` lanza `LLMBackendError` (HTTP 503). No cambia
  automáticamente al modo demo.
- **Embeddings**: en la simulación se mantiene `FakeEmbedder` y se documenta
  la recuperación por palabra clave. La dimensión `vector(1536)` queda lista
  para un proveedor futuro; no se cambia el esquema.

## Alternativas evaluadas y descartadas

| Opción | Motivo del descarte |
|---|---|
| Z.ai / GLM Flash | Los modelos "Flash" de la página oficial son de pago; "Limited-time Free" aplica a caché, no a tokens |
| Alibaba Model Studio / Qwen3.7-plus | La verificación de cuenta exige tarjeta con $1; no disponible |
| OpenRouter `:free` | 20 req/min, 50 req/día, 429 del upstream; la lista cambia cada mes y ya no hay Qwen/DeepSeek `:free` |
| Ollama local | La máquina de desarrollo no puede correr un modelo local |

## Variables de entorno

```bash
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_API_KEY=<tu_clave_de_groq>        # nunca en el repo (D9)
LLM_MODEL=openai/gpt-oss-120b
LLM_TIMEOUT_SECONDS=30
LLM_MAX_OUTPUT_TOKENS=512
LLM_TEMPERATURE=0
```

Cambiar `LLM_MODEL` a `qwen/qwen3.8-27b` (Qwen de Alibaba, también gratis en
Groq) no requiere cambios de código.

## Estimación de costo por sesión

La tarifa publicada para el plan Developer de `openai/gpt-oss-120b` es
USD 0.33 por millón de tokens de entrada y USD 0.71 por millón de tokens de
salida. Como aproximación de una sesión de 10 turnos, con 2,000 tokens de
entrada y 500 de salida por turno:

```text
entrada: 10 × 2,000 × USD 0.33 / 1,000,000 = USD 0.00660
salida:  10 ×   500 × USD 0.71 / 1,000,000 = USD 0.00355
total estimado por sesión = USD 0.01015 (aprox. 1 centavo)
```

Es una estimación, no una medición: el uso real depende del historial y del
tamaño de los fragmentos enviados en cada turno. El plan gratuito aplica sus
propios límites y puede ofrecer uso sin cargo dentro de ellos. Consultar las
tarifas y límites vigentes antes de usarlo; se revisaron el 2026-12-23 en
[precios del modelo](https://console.groq.com/docs/model/openai/gpt-oss-120b),
[límites gratuitos](https://console.groq.com/docs/rate-limits) y
[condiciones de servicio](https://console.groq.com/docs/legal/services-agreement).

## Salidas estructuradas

El proveedor puede soportar JSON Schema Mode, pero el contrato no depende de
eso: `parse_json_response` quita cercos de Markdown, hace `json.loads` y valida
con Pydantic. Si la validación falla, el llamador reintenta una vez. Esto cubre
la prueba de "salidas estructuradas con ejemplo de corrección" de CAT-18 y
prepara CAT-32 (evaluador con rúbrica).

```python
generator = create_text_generator(settings)
text = await generator.generate(messages, response_format={"type": "json_object"})
grade = parse_json_response(text, GradeResponse)
```

## RAG con 3 fragmentos

La prueba de integración `test_retrieval_returns_three_demo_course_fragments`
carga los tres textos de lecciones disponibles en `demo-platform/data.json` y
los recupera mediante `RetrievalService` y Postgres. En esta prueba se usa
`FakeEmbedder`; no consume créditos. Las lecciones de Fundamentos de Python son
datos de prueba y no limitan los cursos ni materiales que la aplicación debe
admitir. La arquitectura prevé registrar los materiales en `resources` e
indexar sus fragmentos; esta prueba cubre la recuperación de contenido y no la
carga ni el procesamiento de archivos.

## Verificación

`ruff`, `ruff format`, `mypy app` y `pytest` en verde. Los tests no llaman a
Groq: usan stub/fallback, en línea con D9 y con la CI.
