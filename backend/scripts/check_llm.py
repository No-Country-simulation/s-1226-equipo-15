from __future__ import annotations

import asyncio

from app.core.config import get_settings
from app.core.llm import create_text_generator


async def main() -> None:
    settings = get_settings()
    generator = create_text_generator(settings)
    if settings.llm_api_key is None:
        print("LLM_API_KEY vacía: se usa el generador de demo (sin llamada real).")
    response = await generator.generate(
        [
            {
                "role": "user",
                "content": 'Responde solo JSON: {"score": 8, "feedback": "ok", "rubric_result": {}}',
            }
        ]
    )
    print(f"modelo: {settings.llm_model}")
    print(f"respuesta: {response}")


if __name__ == "__main__":
    asyncio.run(main())
