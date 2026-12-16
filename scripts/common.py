"""Shared settings and the RAG pipeline for the Railways project.

Every pipeline step is a switch, so the evaluation can compare setups:
    answer(question, mode="hybrid"|"dense"|"sparse", rerank=True|False, k=5)
"""
import os
import re
import time
from functools import lru_cache
from pathlib import Path

import requests
from qdrant_client import QdrantClient, models

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
DATA = ROOT / "data"
CHUNKS = DATA / "chunks.jsonl"
QDRANT_PATH = Path(os.getenv("QDRANT_PATH", DATA / "qdrant_index"))
COLLECTION = "railways"
DENSE_MODEL = "BAAI/bge-small-en-v1.5"
SPARSE_MODEL = "Qdrant/bm25"
RERANK_MODEL = "Xenova/ms-marco-MiniLM-L-12-v2"

PROVIDERS = {
    "groq": {"url": "https://api.groq.com/openai/v1/chat/completions",
             "key_env": "GROQ_API_KEY", "model": "openai/gpt-oss-120b"},
    "gemini": {"url": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
               "key_env": "GEMINI_API_KEY", "model": "gemini-3.8-flash"},
}

SYSTEM_PROMPT = """You answer questions about Indian Railways passenger rules.
Answer ONLY from the numbered sources. Rules:
- Cite every claim with its source number, like [1] or [2][3].
- Sources carry an "effective" date. When sources give different rules for the same thing,
  use the most recent one and say which date it applies from; mention the older rule only as "earlier".
- Prefer official rules and notifications over exam-prep or news summaries when they disagree.
- If the sources don't contain the answer, say exactly: "I couldn't find this in the documents." Do not guess.
- Keep amounts, percentages, hours and dates exactly as written. Be concise."""


def get_client() -> QdrantClient:
    return QdrantClient(path=str(QDRANT_PATH))


def load_env():
    for env_file in (ROOT / ".env", ROOT.parent / "rbi-rag" / ".env"):  # reuse project 1's key
        if env_file.exists():
            for line in env_file.read_text().splitlines():
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


@lru_cache(maxsize=1)
def embedders():
    from fastembed import SparseTextEmbedding, TextEmbedding
    return TextEmbedding(DENSE_MODEL), SparseTextEmbedding(SPARSE_MODEL)


@lru_cache(maxsize=1)
def reranker():
    from fastembed.rerank.cross_encoder import TextCrossEncoder
    return TextCrossEncoder(RERANK_MODEL)


# Questions that explicitly ask about the past should still get the old rules first.
HISTORY_Q = re.compile(r"\b(19|20)\d\d rules|\b2015\b|\bbefore the 2026|\bearlier\b|\bold(er)? rule|\bprevious(ly)?\b|\bused to\b", re.I)
# Score penalties applied after reranking (cross-encoder scores are roughly -10..10).
PENALTY = {"partly_superseded": 3.0, "low": 3.0, "news": 0.5}


def source_penalty(payload):
    return PENALTY.get(payload.get("status"), 0) + PENALTY.get(payload.get("trust"), 0)


def retrieve(client, query, mode="hybrid", rerank=True, k=5, candidates=20, prefer_current=False):
    dense, sparse = embedders()
    qd = next(dense.query_embed(query)).tolist()
    s = next(sparse.query_embed(query))
    qs = models.SparseVector(indices=s.indices.tolist(), values=s.values.tolist())
    n = candidates if rerank else k
    if mode == "dense":
        pts = client.query_points(COLLECTION, query=qd, using="dense", limit=n, with_payload=True).points
    elif mode == "sparse":
        pts = client.query_points(COLLECTION, query=qs, using="bm25", limit=n, with_payload=True).points
    else:
        pts = client.query_points(
            COLLECTION,
            prefetch=[models.Prefetch(query=qd, using="dense", limit=candidates),
                      models.Prefetch(query=qs, using="bm25", limit=candidates)],
            query=models.FusionQuery(fusion=models.Fusion.RRF), limit=n, with_payload=True).points
    if rerank:
        scores = list(reranker().rerank(query, [p.payload["text"] for p in pts]))
        if prefer_current and not HISTORY_Q.search(query):
            # Demote superseded and low-trust sources: they still appear if nothing better matches.
            scores = [sc - source_penalty(p.payload) for sc, p in zip(scores, pts)]
        pts = [p for _, p in sorted(zip(scores, pts), key=lambda x: x[0], reverse=True)]
    return [p.payload for p in pts[:k]]


def generate(question, sources, provider=None, model=None):
    load_env()
    provider = (provider or os.getenv("LLM_PROVIDER", "groq")).lower()
    cfg = PROVIDERS[provider]
    key = os.getenv(cfg["key_env"])
    if not key:
        raise RuntimeError(f"No {cfg['key_env']} found in .env")
    model = model or os.getenv("LLM_MODEL", cfg["model"])
    context = "\n\n".join(
        f"[{i}] {s['title']} (effective: {s.get('effective') or 'not stated'}"
        + (f"; NOTE: {s['status_note']}" if s.get("status_note") else "") + f")\n{s['text']}"
        for i, s in enumerate(sources, 1))
    for attempt in range(8):
        r = requests.post(cfg["url"], timeout=90,
                          headers={"Authorization": f"Bearer {key}"},
                          json={"model": model, "temperature": 0.1, "messages": [
                              {"role": "system", "content": SYSTEM_PROMPT},
                              {"role": "user", "content": f"Sources:\n{context}\n\nQuestion: {question}"}]})
        if r.status_code != 429:
            break
        wait = float(r.headers.get("retry-after", 15))
        if wait > 90:  # daily request quota used up: give up, the caller saves progress
            r.raise_for_status()
        time.sleep(wait + 1)  # per-minute token limit: wait and retry
    r.raise_for_status()
    return re.sub(r"【(\d+)】", r"[\1]", r.json()["choices"][0]["message"]["content"])


def answer(client, question, mode="hybrid", rerank=True, k=5, prefer_current=True):
    sources = retrieve(client, question, mode, rerank, k, prefer_current=prefer_current)
    return {"answer": generate(question, sources), "sources": sources}
