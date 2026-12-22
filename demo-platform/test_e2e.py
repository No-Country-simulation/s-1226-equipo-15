import json, threading, unittest
from http.cookiejar import CookieJar
from urllib import request, error

from mock_api import make_mock
from seed import seed
from server import make_server
from tutor_api import TutorAPI

KEY = "clave-institucion-test"


def start(server):
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}"


class Browser:
    def __init__(self, base):
        self.base = base
        self.opener = request.build_opener(request.HTTPCookieProcessor(CookieJar()))

    def call(self, path, body=None):
        req = request.Request(self.base + path, headers={"Content-Type": "application/json"},
                              data=None if body is None else json.dumps(body).encode())
        try:
            with self.opener.open(req) as res:
                return res.status, res.read().decode()
        except error.HTTPError as e:
            return e.code, e.read().decode()

    def json(self, path, body=None):
        status, text = self.call(path, body)
        assert status == 200, (path, status, text)
        return json.loads(text)

    def login(self, sid, password="demo"):
        return self.call("/app/login", {"student_id": sid, "password": password})[0]


class FlowTest(unittest.TestCase):
    def setUp(self):
        self.mock = make_mock(0, KEY)
        api = TutorAPI(start(self.mock), KEY)
        seed(api)
        self.web = make_server(0, api, "demo", "secreto-test")
        self.web.RequestHandlerClass.log_message = lambda *a: None
        self.url = start(self.web)

    def tearDown(self):
        for server in (self.web, self.mock):
            server.shutdown()
            server.server_close()

    def test_flujo_principal(self):
        b = Browser(self.url)
        self.assertEqual(b.login("demo-carla"), 200)
        lesson = b.json("/app/course")["course"]["lessons"][0]
        self.assertTrue(b.json("/app/chat", {"lesson_id": lesson["id"], "message": "Ayuda"})["reply"])
        quiz = b.json("/app/quiz", {"lesson_id": lesson["id"]})
        result = b.json("/app/answers", {"quiz_id": quiz["quiz_id"], "answers": [
            {"question_id": "q1", "answer": lesson["model_answer"]}]})
        self.assertEqual(result["score"], 0.9)
        self.assertEqual(len(b.json("/app/progress")["history"]), 2)
        self.assertEqual(b.json("/app/next-step")["lesson_id"], "condicionales")

    def test_perfiles_distintos_y_aislados(self):
        steps, sizes = [], []
        for sid in ("demo-ana", "demo-bruno", "demo-carla"):
            b = Browser(self.url)
            b.login(sid)
            sizes.append(len(b.json("/app/progress")["history"]))
            steps.append(b.json("/app/next-step")["lesson_id"])
        self.assertEqual(sizes, [3, 2, 1])
        self.assertEqual(steps, [None, "condicionales", "variables"])

    def test_no_responde_quiz_ajeno(self):
        ana, bruno = Browser(self.url), Browser(self.url)
        ana.login("demo-ana")
        bruno.login("demo-bruno")
        quiz = ana.json("/app/quiz", {"lesson_id": "bucles"})
        status, _ = bruno.call("/app/answers", {"quiz_id": quiz["quiz_id"], "answers": []})
        self.assertEqual(status, 502)

    def test_acceso_y_clave(self):
        b = Browser(self.url)
        self.assertEqual(b.call("/app/progress")[0], 401)
        self.assertEqual(b.login("demo-ana", "mala"), 401)
        self.assertEqual(b.login("otro"), 401)
        b.login("demo-ana")
        for path in ("/", "/app/course", "/app/progress"):
            self.assertNotIn(KEY, b.call(path)[1])
        self.assertEqual(b.call("/../server.py")[0], 404)


if __name__ == "__main__":
    unittest.main()
