import zlib

import numpy as np
import pytest

from rag import chunk_markdown, ingest, retrieve


class FakeEmbedder:
    """Bolsa de palabras determinista: sin red ni modelo."""
    name = "fake"

    def __call__(self, texts):
        out = []
        for t in texts:
            v = np.zeros(256)
            for w in t.lower().split():
                v[zlib.crc32(w.encode()) % 256] += 1
            out.append(v)
        return out


@pytest.fixture
def env(tmp_path):
    content = tmp_path / "content"
    (content / "python").mkdir(parents=True)
    (content / "python" / "bucles.md").write_text("# Bucles\n\nfor repite un bloque", encoding="utf-8")
    (content / "git.md").write_text("# Git\n\ncommit guarda cambios", encoding="utf-8")
    return content, {"db_path": tmp_path / "t.db", "embedder": FakeEmbedder()}


def test_idempotente(env):
    content, kw = env
    assert ingest(content, **kw) == {"added": 2, "deleted": 0, "total": 2}
    assert ingest(content, **kw) == {"added": 0, "deleted": 0, "total": 2}


def test_actualiza_y_borra(env):
    content, kw = env
    ingest(content, **kw)
    (content / "git.md").write_text("# Git\n\nbranch crea ramas", encoding="utf-8")
    assert ingest(content, **kw) == {"added": 1, "deleted": 1, "total": 2}
    (content / "git.md").unlink()
    assert ingest(content, **kw) == {"added": 0, "deleted": 1, "total": 1}


def test_carpeta_vacia_no_borra(env, tmp_path):
    content, kw = env
    ingest(content, **kw)
    with pytest.raises(ValueError):
        ingest(tmp_path / "no-existe", **kw)
    assert len(retrieve("for", **kw)) == 2


def test_retrieve_relevancia_tema_y_k(env):
    content, kw = env
    ingest(content, **kw)
    top = retrieve("commit guarda cambios", k=1, **kw)
    assert [r["source"] for r in top] == ["git.md"]
    only = retrieve("commit", topic="python", **kw)
    assert [r["source"] for r in only] == ["python/bucles.md"]
    assert retrieve("commit", topic="nada", **kw) == []
    assert retrieve("  ", **kw) == []
    assert retrieve("commit", k=0, **kw) == []


def test_fragmentos_conservan_tema_y_seccion():
    raw = "---\ntopic: redes\n---\n# A\n## B\n```\n# comentario\n```\n\n" + "palabra " * 200
    chunks = chunk_markdown(raw, "x.md", "otro", max_chars=100)
    assert len(chunks) > 1
    assert all(c["topic"] == "redes" and c["heading"] == "A > B" for c in chunks)
    assert all(len(c["text"]) <= 100 for c in chunks)
    assert "# comentario" in chunks[0]["text"]
