"""Cliente de la API pública del tutor. Las rutas del contrato viven SOLO aquí."""
import json
from urllib import request, error
from urllib.parse import quote


class TutorError(Exception):
    def __init__(self, status):
        super().__init__(f"API del tutor: {status}")
        self.status = status


class TutorAPI:
    def __init__(self, base_url, api_key, timeout=60):
        self.base, self.key, self.timeout = base_url.rstrip("/"), api_key, timeout

    def _call(self, method, path, body=None):
        req = request.Request(
            self.base + path, method=method,
            data=None if body is None else json.dumps(body).encode(),
            headers={"X-API-Key": self.key, "Content-Type": "application/json"})
        try:
            with request.urlopen(req, timeout=self.timeout) as res:
                return json.load(res)
        except error.HTTPError as e:
            raise TutorError(e.code) from None
        except (OSError, ValueError):
            raise TutorError(502) from None

    def _student(self, sid):
        return f"/students/{quote(sid, safe='')}"

    # GET confirmados en el issue F4
    def progress(self, sid):
        return self._call("GET", self._student(sid) + "/progress")

    def next_step(self, sid):
        return self._call("GET", self._student(sid) + "/next-step")

    # SUPUESTOS: ajustar al contrato real de chat y quiz
    def chat(self, sid, lesson_id, message):
        return self._call("POST", self._student(sid) + "/chat",
                          {"lesson_id": lesson_id, "message": message})

    def quiz(self, sid, lesson_id):
        return self._call("POST", self._student(sid) + "/quizzes", {"lesson_id": lesson_id})

    def answer(self, sid, quiz_id, answers):
        path = f"{self._student(sid)}/quizzes/{quote(quiz_id, safe='')}/answers"
        return self._call("POST", path, {"answers": answers})
