"""Ingesta y recuperación del material del curso (Markdown -> SQLite + embeddings).

  python rag.py ingest content/
  python rag.py search "¿qué es una variable?" --topic python -k 5
  python rag.py check preguntas.tsv      # líneas: pregunta<TAB>fuente_esperada
"""
import argparse
import hashlib
import re
import sqlite3
from functools import lru_cache
from pathlib import Path

import numpy as np

DB = "rag.db"
MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MAX_CHARS = 450  # el modelo trunca cerca de 128 tokens


class FastEmbedder:
    name = MODEL

    def __init__(self):
        from fastembed import TextEmbedding
        self.model = TextEmbedding(MODEL)

    def __call__(self, texts):
        return list(self.model.embed(texts))


@lru_cache(maxsize=1)
def default_embedder():
    return FastEmbedder()


def _pieces(text, max_chars):
    """Agrupa párrafos hasta max_chars; corta por palabras los que no caben."""
    buf = ""
    for par in re.split(r"\n\s*\n", text.strip()):
        while len(par) > max_chars:
            cut = max(par.rfind(" ", 0, max_chars), par.rfind("\n", 0, max_chars))
            cut = cut if cut > 0 else max_chars
            if buf:
                yield buf
                buf = ""
            yield par[:cut].strip()
            par = par[cut:].strip()
        if buf and len(buf) + len(par) + 2 > max_chars:
            yield buf
            buf = ""
        buf = f"{buf}\n\n{par}" if buf else par
    if buf:
        yield buf


def chunk_markdown(raw, source, default_topic, max_chars=MAX_CHARS):
    topic = default_topic
    front = re.match(r"---\n(.*?)\n---\n", raw, re.S)
    if front:
        m = re.search(r"^topic:\s*(.+)$", front[1], re.M)
        topic = m[1].strip().strip("\"'") if m else topic
        raw = raw[front.end():]

    sections, headings, lines, fenced = [], [], [], False

    def flush():
        heading = " > ".join(title for _, title in headings)
        sections.append((heading, "\n".join(lines)))
        lines.clear()

    for line in raw.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        m = None if fenced else re.match(r"(#{1,6})\s+(.+)", line)
        if m:
            flush()
            level = len(m[1])
            headings[:] = [h for h in headings if h[0] < level] + [(level, m[2].strip())]
        else:
            lines.append(line)
    flush()

    return [
        {"topic": topic, "source": source, "heading": heading, "text": piece}
        for heading, body in sections
        for piece in _pieces(body, max_chars)
    ]


def _connect(db_path):
    db = sqlite3.connect(db_path)
    db.execute("""CREATE TABLE IF NOT EXISTS chunks(
        id TEXT PRIMARY KEY, model TEXT, topic TEXT, source TEXT,
        heading TEXT, text TEXT, vector BLOB)""")
    return db


def _normalize(vector):
    v = np.asarray(vector, dtype=np.float32)
    return v / (np.linalg.norm(v) or 1.0)


def ingest(content_dir, db_path=DB, embedder=None):
    """Sincroniza el índice con la carpeta: agrega lo nuevo y borra lo obsoleto."""
    root = Path(content_dir)
    files = sorted(root.rglob("*.md"))
    if not files:
        raise ValueError(f"No hay archivos .md en {root}; el índice no se modifica")
    embedder = embedder or default_embedder()

    chunks = {}
    for path in files:
        rel = path.relative_to(root)
        topic = rel.parts[0] if len(rel.parts) > 1 else rel.stem
        for c in chunk_markdown(path.read_text(encoding="utf-8-sig"), rel.as_posix(), topic):
            key = "\x00".join([embedder.name, c["topic"], c["source"], c["heading"], c["text"]])
            chunks[hashlib.sha256(key.encode()).hexdigest()] = c

    db = _connect(db_path)
    try:
        existing = {row[0] for row in db.execute("SELECT id FROM chunks")}
        new = [i for i in chunks if i not in existing]
        stale = existing - chunks.keys()
        texts = [f"{chunks[i]['heading']}\n{chunks[i]['text']}" for i in new]
        vectors = embedder(texts) if new else []
        with db:  # una sola transacción
            db.executemany("DELETE FROM chunks WHERE id = ?", [(i,) for i in stale])
            db.executemany(
                "INSERT INTO chunks VALUES (?,?,?,?,?,?,?)",
                [(i, embedder.name, chunks[i]["topic"], chunks[i]["source"],
                  chunks[i]["heading"], chunks[i]["text"], _normalize(v).tobytes())
                 for i, v in zip(new, vectors)])
    finally:
        db.close()
    return {"added": len(new), "deleted": len(stale), "total": len(chunks)}


def retrieve(query, topic=None, k=5, *, db_path=DB, embedder=None):
    """Devuelve los k fragmentos más similares, de mayor a menor score (coseno)."""
    if not query.strip() or k <= 0:
        return []
    embedder = embedder or default_embedder()
    sql = "SELECT topic, source, heading, text, vector FROM chunks WHERE model = ?"
    params = [embedder.name]
    if topic:
        sql += " AND topic = ?"
        params.append(topic)
    db = _connect(db_path)
    try:
        rows = db.execute(sql, params).fetchall()
    finally:
        db.close()
    if not rows:
        return []
    matrix = np.stack([np.frombuffer(r[4], dtype=np.float32) for r in rows])
    scores = matrix @ _normalize(embedder([query])[0])
    return [
        {"topic": rows[i][0], "source": rows[i][1], "heading": rows[i][2],
         "text": rows[i][3], "score": float(scores[i])}
        for i in np.argsort(-scores)[:k]
    ]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["ingest", "search", "check"])
    p.add_argument("arg", help="carpeta, pregunta o archivo de preguntas")
    p.add_argument("--topic")
    p.add_argument("-k", type=int, default=5)
    p.add_argument("--db", default=DB)
    a = p.parse_args()

    if a.command == "ingest":
        print(ingest(a.arg, a.db))
    elif a.command == "search":
        for r in retrieve(a.arg, a.topic, a.k, db_path=a.db):
            print(f"\n[{r['score']:.3f}] {r['source']} :: {r['heading']}\n{r['text']}")
    else:
        lines = Path(a.arg).read_text(encoding="utf-8-sig").splitlines()
        cases = [l.split("\t") for l in lines if l.strip()]
        hits = 0
        for question, expected in cases:
            found = retrieve(question, a.topic, a.k, db_path=a.db)
            ok = expected.strip() in [r["source"] for r in found]
            hits += ok
            print(f"{'OK ' if ok else 'NO '} {question} -> {[r['source'] for r in found]}")
        print(f"\n{hits}/{len(cases)} con la fuente esperada en el top {a.k}")


if __name__ == "__main__":
    main()
