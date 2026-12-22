"""Plataforma educativa de demo. Guarda la clave de institución en el servidor."""
import hashlib, hmac, json, os, secrets, time
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tutor_api import TutorAPI, TutorError

ROOT = Path(__file__).parent
DATA = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
STUDENTS = {s["id"]: s["name"] for s in DATA["students"]}
LESSONS = {l["id"]: l for l in DATA["course"]["lessons"]}
MAX_BODY = 20_000


def make_server(port, api, password, secret, secure=False):
    def sign(value):
        return hmac.new(secret.encode(), value.encode(), hashlib.sha256).hexdigest()

    class Handler(BaseHTTPRequestHandler):
        def send(self, status, body, ctype="application/json", cookie=None):
            raw = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", ctype + "; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            if cookie is not None:
                flags = "; HttpOnly; SameSite=Strict; Path=/" + ("; Secure" if secure else "")
                self.send_header("Set-Cookie", cookie + flags)
            self.end_headers()
            self.wfile.write(raw)

        def student(self):
            """El alumno sale de la sesión firmada, nunca de lo que envía el navegador."""
            morsel = SimpleCookie(self.headers.get("Cookie", "")).get("session")
            try:
                sid, expires, mac = morsel.value.split(".")
                valid = hmac.compare_digest(mac.encode(), sign(f"{sid}.{expires}").encode())
                return sid if valid and int(expires) > time.time() and sid in STUDENTS else None
            except (AttributeError, ValueError):
                return None

        def body(self):
            if "application/json" not in self.headers.get("Content-Type", ""):
                raise ValueError
            size = int(self.headers.get("Content-Length", 0))
            if not 0 <= size <= MAX_BODY:
                raise ValueError
            data = json.loads(self.rfile.read(size) or b"{}")
            if not isinstance(data, dict):
                raise ValueError
            return data

        def do_GET(self):
            if self.path == "/":
                return self.send(200, (ROOT / "static/index.html").read_bytes(), "text/html")
            if self.path == "/health":
                return self.send(200, {"ok": True})
            if self.path == "/app/students":
                return self.send(200, DATA["students"])
            sid = self.student()
            if not sid:
                return self.send(401, {"error": "Inicia sesión"})
            if self.path == "/app/course":
                return self.send(200, {"student": STUDENTS[sid], "course": DATA["course"]})
            if self.path == "/app/progress":
                return self.proxy(lambda: api.progress(sid))
            if self.path == "/app/next-step":
                return self.proxy(lambda: api.next_step(sid))
            self.send(404, {"error": "No existe"})

        def do_POST(self):
            try:
                data = self.body()
            except ValueError:
                return self.send(400, {"error": "Petición no válida"})
            if self.path == "/app/login":
                sid = data.get("student_id")
                ok = hmac.compare_digest(str(data.get("password", "")).encode(), password.encode())
                if not ok or sid not in list(STUDENTS):
                    return self.send(401, {"error": "Contraseña o alumno incorrectos"})
                value = f"{sid}.{int(time.time()) + 8 * 3600}"
                return self.send(200, {"ok": True}, cookie=f"session={value}.{sign(value)}")
            if self.path == "/app/logout":
                return self.send(200, {"ok": True}, cookie="session=; Max-Age=0")
            sid = self.student()
            if not sid:
                return self.send(401, {"error": "Inicia sesión"})
            lesson = data.get("lesson_id")
            text = data.get("message")
            if self.path == "/app/chat" and lesson in list(LESSONS) and isinstance(text, str) and text.strip():
                return self.proxy(lambda: api.chat(sid, lesson, text))
            if self.path == "/app/quiz" and lesson in list(LESSONS):
                return self.proxy(lambda: api.quiz(sid, lesson))
            qid, answers = data.get("quiz_id"), data.get("answers")
            if self.path == "/app/answers" and isinstance(qid, str) and isinstance(answers, list):
                return self.proxy(lambda: api.answer(sid, qid, answers))
            self.send(400, {"error": "Petición no válida"})

        def proxy(self, call):
            try:
                self.send(200, call())
            except TutorError as e:
                self.log_error("%s", e)
                self.send(502, {"error": "El tutor no respondió. Inténtalo de nuevo."})

    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


if __name__ == "__main__":
    env = os.environ
    api = TutorAPI(env["TUTOR_API_URL"], env["TUTOR_API_KEY"])
    server = make_server(int(env.get("PORT", 8080)), api, env["DEMO_PASSWORD"],
                         env.get("SESSION_SECRET") or secrets.token_hex(32),
                         env.get("COOKIE_SECURE") == "1")
    print("Demo en el puerto", server.server_port)
    server.serve_forever()
