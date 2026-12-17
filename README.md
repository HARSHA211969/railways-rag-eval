# Evaluating a RAG system on Indian Railways rules

A retrieval-augmented assistant for Indian Railways passenger rules (refunds, Tatkal,
luggage, concessions), and, mainly, **an evaluation harness that measures how well it
works and finds why it fails**.

The interesting part of this domain: **rules change**. The 2015 refund rules were amended
in January 2026 (for Vande Bharat Sleeper trains only) and replaced in March 2026 (for all
trains). A system that retrieves the 2015 page confidently gives an answer that *was*
correct. This project measures that failure, fixes it, and shows the effect in numbers.

> **Status:** final. Both versions are scored on all 82 questions.

## Results

**All 82 questions, same questions for both versions:**

| | Correct | Faithful | Refusal accuracy | Version traps | Source conflicts |
|---|---|---|---|---|---|
| v1: hybrid search + reranker | 84% | 91% | 98% | 3 / 6 | 1 / 3 |
| **v2: + cleaned data + date/trust-aware ranking** | **91%** | **91%** | **99%** | **6 / 6** | **2 / 3** |

By category, v2 gets every version-trap, history, train-specific, multi-hop and unanswerable
question right; plain fact lookups hold at 90%.

v2 fixed 9 questions and broke 3. The 3 regressions are worth reading:
- **q26** (which trains the January 2026 amendment covers): the answer named one of the two
  train types and left out the other, though both were in the retrieved sources.
- **q61** (largest suitcase in the compartment): the answer added size limits that are not in
  the sources, a faithfulness failure the judge caught.
- **q72** (cancer-patient concession in sleeper class): the answer gave 50% instead of the
  100% in the source.

None of the three is caused by the re-ranking change: the right sources were retrieved, and the
model misused them. Single runs also vary, so a ±1–2 question swing is within noise.

**Retrieval (all 76 answerable questions, no LLM):**

| Setup | hit@5 | MRR | Outdated doc ranked first (version traps) |
|---|---|---|---|
| Vector only (bge-small) | 91% | 0.78 | 4 / 6 |
| Keyword only (BM25) | 93% | 0.86 | 4 / 6 |
| Hybrid (RRF) | 92% | 0.84 | 4 / 6 |
| Hybrid + cross-encoder reranker | 95% | 0.86 | 4 / 6 |
| **v2: + date/trust-aware ranking** | **100%** | **0.92** | **2 / 6** |

## What the evaluation found

1. **A parsing bug.** The official 2015 page is a two-column table, *pre-revised* vs
   *revised*. PDF parsing merged the columns, so answers quoted **pre-2015** values
   (e.g. a ₹60 sleeper cancellation charge instead of ₹120). Found by reading failures,
   fixed with a documented hand-cleaned file (`data/manual/`).
2. **Retrieval can't tell old from new.** On 4 of 6 version-trap questions every retrieval
   setup ranked the 2015 rules above the 2026 ones, and the model trusted them.
   Fix: each document carries an effective date, a status (`partly_superseded`) and a trust
   level (official / news / exam-prep). After reranking, superseded and low-trust chunks get
   a score penalty, unless the question explicitly asks about the past ("under the 2015
   rules…"). Each source is shown to the model with a short status note.
3. **Train-specific rules leak.** With older rules demoted, the January 2026 *Vande Bharat
   Sleeper* rules started ranking first for general cancellation questions: recent,
   official and full of the same words, but they apply to two train types only.
4. **Source quality matters.** An exam-prep page contradicts the official rules
   (₹240 vs ₹120 sleeper charge; senior-citizen concessions absent from the official
   2025 list). The system still sometimes trusts it.
5. **The measuring tools had bugs too.** A question I labelled "unanswerable" (electric
   scooters) was partly answered by the documents; another ("who signed it?") had two valid
   answers; the grader wasn't shown the status notes the system saw. All found by
   reading failures, all fixed.

## How it's evaluated

**Test set:** 82 questions (`eval/questions.jsonl`), each with a reference answer, the key
facts a correct answer must contain, and its source documents. Every key fact was checked
programmatically against its source text.

| Category | n | Tests |
|---|---|---|
| Fact lookup | 58 | exact charges, timings, limits |
| Version trap | 6 | the 2015 rule gives a *different* answer from the 2026 rule |
| Train-specific | 5 | Vande Bharat Sleeper rules differ from other trains |
| History | 3 | explicitly asks about the 2015 rules (shouldn't refuse) |
| Source conflict | 3 | exam-prep page vs official rules |
| Unanswerable / partial | 6 | should say "I couldn't find this" (or answer only the covered part) |
| Multi-hop | 1 | e.g. 5 travellers, max 4 per Tatkal PNR |

**Metrics**
- *Retrieval*: hit@5, MRR (document-level), and how often an outdated document outranks
  every current source.
- *Answers*: **correct** and **faithful** (every claim supported by the retrieved text),
  graded by an LLM judge; **refusal accuracy**; and a deterministic **keyword** check.
- The judge (`qwen3.8-27b`) is a **different model** from the one answering
  (`gpt-oss-120b`), to avoid a model grading itself too kindly.
- The keyword check scores far lower than the judge (76% vs 91% for v2) because it misses valid
  rephrasings. That's why both are reported, and judge verdicts were spot-checked by hand.

## Pipeline

```
12 documents (official pages, gazette notification, Railway Board circular,
              news reports of the March 2026 announcement, exam-prep summaries)
  -> Docling parsing (OCR off), banner/ad filtering, section-aware chunks (145)
     each tagged with topic, effective date, status and trust level
  -> Qdrant: dense vectors (bge-small-en-v1.5) + BM25, fused with RRF
  -> cross-encoder rerank (ms-marco-MiniLM-L-12)  [+ v2: status/trust penalty]
  -> gpt-oss-120b (Groq) answers only from the top 5, cites sources,
     prefers the newest official rule, refuses when the answer isn't there
```

## Run it

```bash
pip install -r requirements.txt
echo "GROQ_API_KEY=your_key" > .env            # free key: console.groq.com
# documents: see download_links.html (save into raw/), then:
python scripts/01_parse.py && python scripts/02_index.py
python eval/run_eval.py retrieval                                   # free, local
python eval/run_eval.py answers --configs v2_current --max-seconds 150   # resumable
python eval/run_eval.py report                                      # eval/results/summary.md
```

## Limitations

- Small corpus (12 documents) and one run per question; LLM answers vary between runs,
  so differences of one or two questions aren't significant.
- An LLM judge can be wrong; its explanations are saved with every verdict for checking.
- The March 2026 rules come from an official broadcaster's report, not the gazette text,
  which couldn't be downloaded.
- Downloaded PDFs aren't included in the repo (third-party pages); `download_links.html`
  lists every source.

*Not legal or travel advice: always check current rules on indianrail.gov.in.*
