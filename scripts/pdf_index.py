#!/usr/bin/env python3
"""双通道 PDF 文本索引：pymupdf 与 pypdf 各出一份逐页逐行 JSONL。"""
import argparse
import json
import os
import sys


def pymupdf_lines(path):
    import pymupdf
    doc = pymupdf.open(path)
    out = []
    for i, page in enumerate(doc, 1):
        lines = []
        for blk in page.get_text("dict")["blocks"]:
            for ln in blk.get("lines", []):
                txt = "".join(s["text"] for s in ln["spans"]).strip()
                if txt:
                    lines.append({"text": txt, "bbox": [round(v, 1) for v in ln["bbox"]]})
        out.append({"page": i, "lines": lines})
    return out, doc.page_count


def pypdf_lines(path):
    from pypdf import PdfReader
    reader = PdfReader(path)
    out = []
    for i, page in enumerate(reader.pages, 1):
        lines = [t.strip() for t in (page.extract_text() or "").splitlines() if t.strip()]
        out.append({"page": i, "lines": [{"text": t} for t in lines]})
    return out, len(reader.pages)


def dump(records, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    if not os.path.exists(args.pdf):
        sys.exit(f"PDF not found: {args.pdf}")
    os.makedirs(args.out_dir, exist_ok=True)

    a, na = pymupdf_lines(args.pdf)
    b, nb = pypdf_lines(args.pdf)
    dump(a, os.path.join(args.out_dir, "fulltext.pymupdf.jsonl"))
    dump(b, os.path.join(args.out_dir, "fulltext.pypdf.jsonl"))

    print(f"pymupdf pages={na}  pypdf pages={nb}")
    if na != nb:
        print("WARNING: page counts differ between channels", file=sys.stderr)
    for i in range(min(na, nb)):
        la = sum(len(x["text"]) for x in a[i]["lines"])
        lb = sum(len(x["text"]) for x in b[i]["lines"])
        if la and abs(la - lb) / max(la, 1) > 0.35:
            print(f"page {i+1}: large text-length gap (pymupdf {la} vs pypdf {lb})")


if __name__ == "__main__":
    main()
