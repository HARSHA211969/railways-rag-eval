"""
Parse the PDFs in raw/ (listed in data/docs.json) with Docling and chunk them.

    python scripts/01_parse.py            # resumable: skips docs already done
    python scripts/01_parse.py --redo     # parse everything again

Output: data/markdown/<name>.md, data/chunks_per_doc/<name>.jsonl, data/chunks.jsonl
"""
import argparse
import json
import re

from docling.chunking import HybridChunker
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions, TableFormerMode
from docling.document_converter import DocumentConverter, PdfFormatOption

from common import CHUNKS, DATA, DENSE_MODEL, RAW, ROOT

MD_DIR = DATA / "markdown"
PER_DOC = DATA / "chunks_per_doc"

# Web pages saved as PDF carry menus, share buttons and ads. Drop chunks that are mostly that.
NOISE = re.compile(r"(advertisement|subscribe|follow us|share this|whatsapp|telegram|"
                   r"cookie|sign in|log in|download app|related (news|post)|read more|copyright)", re.I)


def converter():
    opts = PdfPipelineOptions(do_ocr=False, do_table_structure=True)
    opts.table_structure_options.mode = TableFormerMode.FAST
    return DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)})


def chunker():
    try:
        from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
        from transformers import AutoTokenizer
        return HybridChunker(tokenizer=HuggingFaceTokenizer(
            tokenizer=AutoTokenizer.from_pretrained(DENSE_MODEL), max_tokens=400), merge_peers=True)
    except ImportError:
        return HybridChunker(tokenizer=DENSE_MODEL, max_tokens=400, merge_peers=True)


# Site banners that the saved web pages repeat on every page.
BANNERS = re.compile(r"8th CPC Pay Calculator \d{4}\s*-?\s*|\bHome\s+(Railways|News)\s+", re.I)


def clean(text: str) -> str:
    return re.sub(r"[ \t]+", " ", BANNERS.sub("", text)).strip()


def is_junk(text: str) -> bool:
    words = text.split()
    if len(words) < 12:
        return True
    noise_hits = len(NOISE.findall(text))
    return noise_hits >= 3 or (noise_hits >= 1 and len(words) < 40)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--redo", action="store_true")
    args = ap.parse_args()

    docs = json.loads((DATA / "docs.json").read_text())
    MD_DIR.mkdir(parents=True, exist_ok=True)
    PER_DOC.mkdir(parents=True, exist_ok=True)
    conv, chk = converter(), chunker()

    for d in docs:
        name = d["file"].rsplit(".", 1)[0]
        out = PER_DOC / f"{name}.jsonl"
        if out.exists() and not args.redo:
            print(f"done already  {d['file']}")
            continue
        meta = {"doc": d["file"], "title": d["title"], "topic": d["topic"], "effective": d["effective"],
                "source_type": d["source_type"], "url": d["url"], "status": d.get("status", "current"),
                "trust": d.get("trust", "official"), "status_note": d.get("status_note")}
        if d.get("text_override"):  # hand-cleaned text replaces a badly parsed PDF (documented in the file)
            md = re.sub(r"<!--.*?-->", "", (ROOT / d["text_override"]).read_text(encoding="utf-8"), flags=re.S)
            title, *sections = re.split(r"\n(?=## )", md.strip())
            rows = []
            for n, sec in enumerate(sections, 1):
                head, _, body = sec.partition("\n")
                head = head.lstrip("# ").strip()
                rows.append({"chunk_id": f"{name}-{n:03d}", **meta, "headings": [head],
                             "text": f"{d['title']}\n{head}\n{body.strip()}"})
            (MD_DIR / f"{name}.md").write_text(md, encoding="utf-8")
            out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
            print(f"manual   {d['file']}: {len(rows)} chunks from {d['text_override']}", flush=True)
            continue
        print(f"parsing  {d['file']}", flush=True)
        doc = conv.convert(RAW / d["file"]).document
        (MD_DIR / f"{name}.md").write_text(doc.export_to_markdown(), encoding="utf-8")
        rows, dropped = [], 0
        for n, c in enumerate(chk.chunk(dl_doc=doc), 1):
            text = clean(chk.contextualize(chunk=c))
            if is_junk(text):
                dropped += 1
                continue
            rows.append({"chunk_id": f"{name}-{n:03d}", **meta,
                         "headings": [clean(h) for h in (c.meta.headings or []) if clean(h)], "text": text})
        out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        print(f"   {len(rows)} chunks kept, {dropped} junk dropped", flush=True)

    total = 0
    with CHUNKS.open("w", encoding="utf-8") as f:
        for d in docs:
            p = PER_DOC / (d["file"].rsplit(".", 1)[0] + ".jsonl")
            if p.exists():
                lines = p.read_text(encoding="utf-8")
                total += lines.count("\n")
                f.write(lines)
    print(f"\n{total} chunks -> {CHUNKS}")


if __name__ == "__main__":
    main()
