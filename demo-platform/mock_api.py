"""API SIMULADA, solo para desarrollo y tests. No usa IA."""
import json, os, re, uuid
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from server import DATA, LESSONS


def make_mock(port, key):
    history, quizzes = {}, {}

    def progress(sid):
        done = history.get(sid, [])
        topics = [{"topic": l["title"], "lesson_id": i,
                   "mastery": next((h["score"] for h in reversed(done) if h["lesson_id"] == i), 0)}
                  for i, l in LESSONS.items()]
        weak = [f"Repasa {t['topic']}" for t in topics if t["mastery"] < 0.7]
        return {"topics": topics, "history": done, "recommendations": weak}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send(self, status, body):
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(body).encode())

        def handle_any(self):
            if self.headers.get("X-API-Key") != key:
                return self.send(401, {})
            size = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(size) or b"{}")
            m = re.fullmatch(r"/students/([\w-]+)/(.+)", self.path)
            if not m:
                return self.send(404, {})
            sid, route = m.groups()
            if route == "progress":
                return self.send(200, progress(sid))
            if route == "next-step":
                for t in progress(sid)["topics"]:
                    if t["mastery"] < 0.7:
                        return self.send(200, {"lesson_id": t["lesson_id"],
                                               "reason": f"Aún no dominas {t['topic']}."})
                return self.send(200, {"lesson_id": None, "reason": "Curso dominado."})
            if route == "chat":
                return self.send(200, {"reply": f"(Simulado) Sobre {data['lesson_id']}: ¿qué parte te cuesta?"})
            if route == "quizzes":
                qid = uuid.uuid4().hex
                quizzes[qid] = (sid, data["lesson_id"])
                title = LESSONS[data["lesson_id"]]["title"]
                return self.send(200, {"quiz_id": qid, "questions": [
                    {"id": "q1", "prompt": f"Explica con tus palabras: {title}"}]})
            qid = route.split("/")[1] if route.count("/") == 2 else ""
            if quizzes.get(qid, ("",))[0] != sid:
                return self.send(404, {})
            lesson = quizzes.pop(qid)[1]
            good = any(a["answer"] == LESSONS[lesson]["model_answer"] for a in data["answers"])
            score = 0.9 if good else 0.3
            history.setdefault(sid, []).append(
                {"date": date.today().isoformat(), "lesson_id": lesson, "score": score})
            self.send(200, {"score": score, "feedback": "(Simulado) Respuesta evaluada."})

        do_GET = do_POST = handle_any

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    make_mock(8000, os.environ.get("TUTOR_API_KEY", "dev-key")).serve_forever()
