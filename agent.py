"""Agente tutor: prompt socrático, pistas escalonadas y citas."""
import re
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from typing import AsyncIterator, Protocol, Sequence

PROMPT_VERSION = "tutor_v1"
_PROMPT = (Path(__file__).parent / "prompts" / f"{PROMPT_VERSION}.md").read_text(encoding="utf-8")

NO_CONTEXT = "No encuentro información suficiente en el material del curso para responder eso."

# El nivel lo decide el código, no el modelo.
LEVELS = {
    1: "PISTA 1 de 3: orienta con una pregunta sobre el concepto clave. No des pasos ni resultados.",
    2: "PISTA 2 de 3: indica la estrategia o el primer paso. No des resultados.",
    3: "PISTA 3 de 3: muestra un ejemplo análogo con otros datos. No resuelvas el ejercicio pedido.",
    4: "SOLUCIÓN: ya se dieron las 3 pistas. Puedes explicar la solución paso a paso.",
}


@dataclass(frozen=True)
class Chunk:
    text: str
    source: str   # p. ej. "Unidad 2, p. 14"
    score: float  # similitud: mayor es mejor


@dataclass(frozen=True)
class Profile:
    level: str | None = None
    recurrent_errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class TutorRequest:
    message: str
    chunks: Sequence[Chunk]
    profile: Profile | None = None
    hints_given: int = 0  # pistas ya dadas sobre ESTE ejercicio (estado del servidor)
    history: Sequence[tuple[str, str]] = field(default_factory=tuple)  # (rol, texto)


@dataclass(frozen=True)
class Token:
    text: str


@dataclass(frozen=True)
class Done:
    citations: dict[str, str]  # {"F1": fuente}
    grounded: bool             # citó al menos una fuente válida y ninguna inventada
    no_context: bool
    hint_level: int
    prompt_version: str = PROMPT_VERSION


class LLMClient(Protocol):
    def stream(self, system: str, user: str) -> AsyncIterator[str]: ...


def hint_level(hints_given: int) -> int:
    return min(max(hints_given, 0) + 1, 4)


def build_prompt(req: TutorRequest, chunks: Sequence[Chunk]) -> tuple[str, str]:
    system = _PROMPT.replace("{no_context}", NO_CONTEXT).replace(
        "{level_instruction}", LEVELS[hint_level(req.hints_given)])

    parts = ["<fragmentos>"]
    parts += [f'<fragmento id="F{i}" fuente="{escape(c.source)}">{escape(c.text)}</fragmento>'
              for i, c in enumerate(chunks, 1)]
    parts.append("</fragmentos>")

    p = req.profile
    if p and (p.level or p.recurrent_errors):
        errors = "; ".join(p.recurrent_errors) or "ninguno"
        parts.append(f"<perfil>nivel: {escape(p.level or 'desconocido')}. "
                     f"errores recurrentes: {escape(errors)}</perfil>")
    if req.history:
        turns = "\n".join(f"{escape(r)}: {escape(t)}" for r, t in req.history[-6:])
        parts.append(f"<historial>\n{turns}\n</historial>")
    parts.append(f"<mensaje>{escape(req.message)}</mensaje>")
    return system, "\n".join(parts)


async def answer(req: TutorRequest, llm: LLMClient,
                 min_score: float = 0.35) -> AsyncIterator[Token | Done]:
    """Emite Token en streaming y termina con un Done.

    min_score depende del modelo de embeddings: hay que calibrarlo con los evals.
    """
    level = hint_level(req.hints_given)
    chunks = [c for c in req.chunks if c.score >= min_score]
    if not chunks:  # sin contexto no se llama al LLM
        yield Token(NO_CONTEXT)
        yield Done({}, grounded=False, no_context=True, hint_level=level)
        return

    text = ""
    async for piece in llm.stream(*build_prompt(req, chunks)):
        text += piece
        yield Token(piece)

    sources = {f"F{i}": c.source for i, c in enumerate(chunks, 1)}
    cited = [x for group in re.findall(r"\[(F\d+(?:\s*,\s*F\d+)*)\]", text)
             for x in re.findall(r"F\d+", group)]
    valid = {x: sources[x] for x in cited if x in sources}
    no_context = NO_CONTEXT in text
    grounded = bool(valid) and not no_context and all(x in sources for x in cited)
    yield Done(valid, grounded, no_context, level)
