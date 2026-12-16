"""
Evaluation harness: run the test set through several pipeline setups and score them.

    python eval/run_eval.py retrieval                      # stage 1: local, no API calls
    python eval/run_eval.py answers --configs hybrid_rerank dense --max-seconds 150
                                                           # stage 2: LLM answers + LLM judge (resumable)
    python eval/run_eval.py report                         # stage 3: write eval/results/summary.md

Setups compared:
    dense          vector search only
    sparse         BM25 keyword search only
    hybrid         dense + BM25 fused with RRF
    hybrid_rerank  hybrid, then cross-encoder rerank
    v2_current     hybrid_rerank + demote superseded / low-trust sources (+ cleaned 2015 table)

Metrics
  Retrieval (doc-level: a hit = a chunk from one of the question's source documents)
    hit@5        is any correct source in the top 5?
    MRR          1 / rank of the first correct source (higher = found earlier)
    stale@top    version-trap questions where an OUTDATED 2015 doc outranks every current source
  Answers
    keyword      all key facts appear in the answer (deterministic, cheap)
    correct      LLM judge: matches the reference answer
    faithful     LLM judge: every claim is supported by the retrieved sources (no hallucination)
    refusal_ok   says "couldn't find" exactly when it should (unanswerable) and not otherwise
"""
import argparse
import json
import os
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
from common import PROVIDERS, generate, get_client, load_env, retrieve  # noqa: E402

QUESTIONS = HERE / "questions.jsonl"
OUT = HERE / "results"
CONFIGS = {
    "dense": dict(mode="dense", rerank=False),
    "sparse": dict(mode="sparse", rerank=False),
    "hybrid": dict(mode="hybrid", rerank=False),
    "hybrid_rerank": dict(mode="hybrid", rerank=True),
    "v2_current": dict(mode="hybrid", rerank=True, prefer_current=True),  # + date/trust-aware ranking
}
OUTDATED = {"01_refund_rules_2015.pdf"}  # superseded for timing questions by the March 2026 rules
REFUSAL = re.compile(r"couldn.t find|could not find|not (in|covered by) the (documents|sources)", re.I)

# Equivalent spellings accepted by the keyword check.
SYNONYMS = {
    "30 minutes": ["30 minutes", "half an hour", "thirty minutes", "30 min"],
    "8 hours": ["8 hours", "eight hours", "8 hrs", "8-hour", "8 hour"],
    "4 hours": ["4 hours", "four hours", "4 hrs"],
    "3 hours": ["3 hours", "three hours"],
    "4": ["4", "four"], "one": ["one", "1 "], "six": ["six", "6 times", "6×", "6x"],
    "half": ["half", "50%", "50 %"], "10:15": ["10:15", "1015", "10.15"],
    "1459": ["1459", "1,459"], "no refund": ["no refund", "not refundable", "no refund is"],
    "not permitted": ["not permitted", "not allowed", "cannot", "can't", "no,"],
    "not allowed": ["not allowed", "not permitted", "cannot", "can't"],
    "not admissible": ["not admissible", "not allowed", "not available", "cannot", "no,"],
    "full fare": ["full fare", "full-fare"], "identity": ["identity", " id ", "id proof", "photo id"],
    "automatic": ["automatic", "automatically"], "minimum": ["minimum", "flat"],
}


def load_questions():
    return [json.loads(line) for line in QUESTIONS.open(encoding="utf-8")]


def read_jsonl(path):
    return [json.loads(line) for line in path.open(encoding="utf-8")] if path.exists() else []


# ----------------------------------------------------------------- stage 1: retrieval
def run_retrieval(args):
    OUT.mkdir(exist_ok=True)
    client = get_client()
    qs = [q for q in load_questions() if not q["should_refuse"]]
    for name in args.configs:
        rows = []
        for q in qs:
            docs = [s["doc"] for s in retrieve(client, q["question"], k=5, **CONFIGS[name])]
            rows.append({"id": q["id"], "category": q["category"], "retrieved": docs,
                         "relevant": q["source_docs"]})
        path = OUT / f"retrieval_{name}.jsonl"
        path.write_text("".join(json.dumps(r) + "\n" for r in rows))
        print(f"{name:14} {retrieval_metrics(rows)}")


def retrieval_metrics(rows):
    hits, rr, stale, traps = 0, 0.0, 0, 0
    for r in rows:
        ranks = [i for i, d in enumerate(r["retrieved"], 1) if d in r["relevant"]]
        hits += bool(ranks)
        rr += 1 / ranks[0] if ranks else 0
        if r["category"] == "version_trap":
            traps += 1
            old = [i for i, d in enumerate(r["retrieved"], 1) if d in OUTDATED]
            if old and (not ranks or old[0] < ranks[0]):
                stale += 1
    n = len(rows) or 1
    return {"hit@5": round(hits / n, 3), "MRR": round(rr / n, 3), "stale@top": f"{stale}/{traps}"}


# ----------------------------------------------------------------- stage 2: answers + judge
JUDGE_PROMPT = """You are grading a question-answering system about Indian Railways rules.
Return ONLY a JSON object: {"correct": 0 or 1, "faithful": 0 or 1, "reason": "<one sentence>"}

correct = 1 if the SYSTEM ANSWER gives the same essential answer as the REFERENCE ANSWER
(same numbers/yes-no/rule; extra correct detail is fine; wording may differ). If the reference
says the information is not in the documents, correct = 1 only if the system also declines.
If the system gives an outdated rule where the reference gives the current one, correct = 0.

faithful = 1 if every factual claim in the SYSTEM ANSWER is supported by the SOURCES shown
(a refusal counts as faithful). Claims not found in the sources make it 0, even if true.

QUESTION: {question}
REFERENCE ANSWER: {reference}
GRADER NOTES: {notes}

SOURCES GIVEN TO THE SYSTEM:
{sources}

SYSTEM ANSWER:
{answer}"""


# The judge is a DIFFERENT model from the one answering: it avoids a model grading its own
# work too kindly, and on Groq's free tier each model has its own daily request quota.
JUDGE_MODEL = os.getenv("JUDGE_MODEL", "qwen/qwen3.8-27b")


def call_llm(prompt, model=None):
    load_env()
    cfg = PROVIDERS[os.getenv("LLM_PROVIDER", "groq").lower()]
    model = model or JUDGE_MODEL
    for attempt in range(8):
        r = requests.post(cfg["url"], timeout=90,
                          headers={"Authorization": f"Bearer {os.environ[cfg['key_env']]}"},
                          json={"model": model, "temperature": 0,
                                "messages": [{"role": "user", "content": prompt}]})
        if r.status_code == 429:  # rate limited: wait as told, then retry
            wait = float(r.headers.get("retry-after", 10 * (attempt + 1)))
            if wait > 90:
                raise RateLimited(wait)
            time.sleep(wait + 1)
            continue
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    raise RateLimited(60)


class RateLimited(Exception):
    pass


def keyword_ok(answer, facts):
    a = " " + answer.lower().replace("₹", "rs ") + " "
    return all(any(s.lower() in a for s in SYNONYMS.get(f, [f])) for f in facts)


def judge(q, answer, sources):
    # Show the judge exactly what the system saw, including status notes, so claims taken
    # from a note (e.g. "replaced by the March 2026 rules") aren't wrongly marked as unsupported.
    text = "\n\n".join(f"[{i}] {s['title']} (effective {s.get('effective')}"
                       + (f"; NOTE: {s['status_note']}" if s.get("status_note") else "") + f")\n{s['text'][:1500]}"
                       for i, s in enumerate(sources, 1)) or "(none)"
    prompt = (JUDGE_PROMPT.replace("{question}", q["question"]).replace("{reference}", q["reference_answer"])
              .replace("{notes}", q["notes"] or "-").replace("{sources}", text).replace("{answer}", answer))
    raw = re.sub(r"<think>.*?</think>", "", call_llm(prompt), flags=re.S)
    m = re.search(r"\{.*\}", raw, re.S)
    try:
        return json.loads(m.group(0))
    except Exception:
        return {"correct": None, "faithful": None, "reason": f"unparseable judge output: {raw[:200]}"}


def run_answers(args):
    OUT.mkdir(exist_ok=True)
    cache_path = OUT / "answers.jsonl"
    done = {(r["config"], r["id"]) for r in read_jsonl(cache_path)}
    client, t0 = get_client(), time.time()
    qs = load_questions()
    if args.ids:
        qs = [q for q in qs if q["id"] in set(args.ids)]
    todo = [(c, q) for c in args.configs for q in qs if (c, q["id"]) not in done]
    print(f"{len(done)} already scored, {len(todo)} to go")
    with cache_path.open("a", encoding="utf-8") as out:
        for i, (cfg, q) in enumerate(todo, 1):
            if args.max_seconds and time.time() - t0 > args.max_seconds:
                print("Time limit reached; run again to continue.")
                break
            try:
                sources = retrieve(client, q["question"], k=5, **CONFIGS[cfg])
                ans = generate(q["question"], sources)
                verdict = judge(q, ans, sources)
            except RateLimited as e:
                print(f"Daily API quota reached (resets in ~{e.args[0] / 3600:.1f} h). Progress saved; run again later.")
                break
            except requests.HTTPError as e:
                if e.response is not None and e.response.status_code == 429:
                    reset = e.response.headers.get("x-ratelimit-reset-requests", "a few hours")
                    print(f"Daily API quota for the answering model reached (resets in {reset}). Progress saved.")
                    break
                raise
            refused = bool(REFUSAL.search(ans))
            row = {"config": cfg, "id": q["id"], "category": q["category"], "question": q["question"],
                   "answer": ans, "sources": [s["doc"] for s in sources],
                   "keyword": keyword_ok(ans, q["key_facts"]) if q["key_facts"] else None,
                   "refused": refused, "refusal_ok": refused == q["should_refuse"],
                   "correct": verdict.get("correct"), "faithful": verdict.get("faithful"),
                   "judge_reason": verdict.get("reason")}
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            print(f"[{len(done) + i}] {cfg:13} {q['id']} correct={row['correct']} faithful={row['faithful']}"
                  f" kw={row['keyword']}", flush=True)


# ----------------------------------------------------------------- stage 3: report
def pct(vals):
    vals = [v for v in vals if v is not None]
    return f"{100 * sum(vals) / len(vals):.0f}%" if vals else "-"


def run_report(args):
    lines = ["# Evaluation results", "", "## Retrieval (no LLM)", "",
             "| Setup | hit@5 | MRR | outdated doc on top (version traps) |", "|---|---|---|---|"]
    for name in CONFIGS:
        rows = read_jsonl(OUT / f"retrieval_{name}.jsonl")
        if rows:
            m = retrieval_metrics(rows)
            lines.append(f"| {name} | {m['hit@5']:.0%} | {m['MRR']:.2f} | {m['stale@top']} |")

    ans = read_jsonl(OUT / "answers.jsonl")
    by_cfg = defaultdict(list)
    for r in ans:
        by_cfg[r["config"]].append(r)
    if by_cfg:
        lines += ["", "## Answers (LLM + LLM judge)", "",
                  "| Setup | n | correct | faithful | keyword | refusal ok | version traps correct |",
                  "|---|---|---|---|---|---|---|"]
        for name, rows in by_cfg.items():
            traps = [r["correct"] for r in rows if r["category"] == "version_trap"]
            lines.append(f"| {name} | {len(rows)} | {pct([r['correct'] for r in rows])} | "
                         f"{pct([r['faithful'] for r in rows])} | {pct([r['keyword'] for r in rows])} | "
                         f"{pct([r['refusal_ok'] for r in rows])} | {pct(traps)} |")
        lines += ["", "## Correct by category", ""]
        cats = sorted({r["category"] for r in ans})
        lines += ["| Setup | " + " | ".join(cats) + " |", "|---" * (len(cats) + 1) + "|"]
        for name, rows in by_cfg.items():
            lines.append(f"| {name} | " + " | ".join(
                pct([r["correct"] for r in rows if r["category"] == c]) for c in cats) + " |")
        if len(by_cfg) > 1:
            common = set.intersection(*[{r["id"] for r in rows} for rows in by_cfg.values()])
            lines += ["", f"## Same {len(common)} questions, side by side", "",
                      "| Setup | correct | faithful | version traps | conflicts |", "|---|---|---|---|---|"]
            for name, rows in by_cfg.items():
                rs = [r for r in rows if r["id"] in common]
                lines.append(f"| {name} | {pct([r['correct'] for r in rs])} | {pct([r['faithful'] for r in rs])} | "
                             f"{pct([r['correct'] for r in rs if r['category'] == 'version_trap'])} | "
                             f"{pct([r['correct'] for r in rs if r['category'] == 'conflict'])} |")
        fails = [r for r in ans if r["correct"] == 0 or r["faithful"] == 0]
        lines += ["", f"## Failures to inspect ({len(fails)})", ""]
        for r in fails:
            lines.append(f"- **{r['config']} / {r['id']}** ({r['category']}): {r['question']}  \n"
                         f"  correct={r['correct']} faithful={r['faithful']}. {r['judge_reason']}")
    (OUT / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:40]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["retrieval", "answers", "report"])
    ap.add_argument("--configs", nargs="+", default=list(CONFIGS), choices=list(CONFIGS))
    ap.add_argument("--max-seconds", type=float, default=None)
    ap.add_argument("--ids", nargs="+", help="only these question ids (e.g. a focused rerun)")
    args = ap.parse_args()
    {"retrieval": run_retrieval, "answers": run_answers, "report": run_report}[args.stage](args)


if __name__ == "__main__":
    main()
