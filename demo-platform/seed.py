"""Crea los 3 perfiles de demo respondiendo quizzes por la API pública.
Ejecutar una sola vez sobre una base limpia: cada ejecución añade intentos."""
import os
from server import DATA
from tutor_api import TutorAPI


def seed(api):
    lessons = DATA["course"]["lessons"]
    for student in DATA["students"]:
        for lesson, level in zip(lessons, student["seed"]):
            quiz = api.quiz(student["id"], lesson["id"])
            text = lesson["model_answer"] if level == "good" else "No lo sé."
            answers = [{"question_id": q["id"], "answer": text} for q in quiz["questions"]]
            result = api.answer(student["id"], quiz["quiz_id"], answers)
            print(student["name"], lesson["id"], result["score"])


if __name__ == "__main__":
    seed(TutorAPI(os.environ["TUTOR_API_URL"], os.environ["TUTOR_API_KEY"]))
