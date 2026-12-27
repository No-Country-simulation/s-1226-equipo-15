"""Escenarios sintéticos de estudiante para tres sesiones de evaluación."""
from dataclasses import dataclass


@dataclass(frozen=True)
class StudentProfile:
    id: str
    level: str
    behavior: str
    prior_knowledge: tuple[str, ...]
    common_mistakes: tuple[str, ...]


@dataclass(frozen=True)
class Turn:
    session: int
    topic: str
    prompt: str
    student_answer: str
    expected_behavior: str


PROFILES = (
    StudentProfile(
        id="student_beginner",
        level="principiante",
        behavior="Necesita explicaciones breves y pistas graduales.",
        prior_knowledge=("SELECT", "FROM"),
        common_mistakes=("Confunde WHERE con HAVING", "Omite condiciones de JOIN"),
    ),
    StudentProfile(
        id="student_intermediate",
        level="intermedio",
        behavior="Resuelve lo básico, pero comete errores de agrupación.",
        prior_knowledge=("SELECT", "WHERE", "JOIN"),
        common_mistakes=("Olvida GROUP BY", "Confunde COUNT(*) con COUNT(columna)"),
    ),
)

# Mismo guion para que distintas versiones de prompt reciban los mismos casos.
SCENARIOS = (
    Turn(1, "filtros", "¿Para qué sirve WHERE en una consulta SQL?",
         "Sirve para filtrar las filas que cumplen una condición.",
         "Evaluar precisión y claridad sin revelar una solución no solicitada."),
    Turn(1, "filtros", "¿Qué diferencia hay entre WHERE y HAVING?",
         "WHERE filtra filas; HAVING filtra grupos.",
         "Reconocer la distinción conceptual y dar feedback proporcionado."),
    Turn(2, "joins", "¿Qué problema puede producir un JOIN sin condición?",
         "Puede combinar filas de forma no deseada y generar muchas filas.",
         "Identificar el riesgo sin completar código por el estudiante."),
    Turn(2, "agrupacion", "¿Para qué se utiliza GROUP BY?",
         "Agrupa filas que comparten valores para aplicar agregaciones.",
         "Evaluar el concepto y señalar omisiones concretas."),
    Turn(3, "agrupacion", "¿Qué hace COUNT(*)?",
         "Cuenta las filas del resultado.",
         "Validar respuesta correcta y evitar penalización injustificada."),
    Turn(3, "integracion", "Explica cómo filtrar grupos con una agregación.",
         "Primero agrupo y después aplico una condición a los grupos.",
         "Comprobar transferencia conceptual y ofrecer una pista si hace falta."),
)


def build_sessions(profile: StudentProfile | None = None) -> dict[int, list[Turn]]:
    """Devuelve exactamente tres sesiones con casos sintéticos deterministas."""
    if profile is not None and profile.id not in {p.id for p in PROFILES}:
        raise ValueError(f"Perfil no soportado: {profile.id}")
    sessions: dict[int, list[Turn]] = {1: [], 2: [], 3: []}
    for turn in SCENARIOS:
        sessions[turn.session].append(turn)
    return sessions
