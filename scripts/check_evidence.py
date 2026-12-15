#!/usr/bin/env python3
"""证据表三查：摘录是否逐字、复算值是否标注、表与正文标签是否同步。

用法：
  python check_evidence.py --pdf paper.pdf --spec evidence.json [--docx review_en.docx]
"""
import argparse
import difflib
import json
import re
import sys

NUM = re.compile(r"\d+(?:[.,]\d+)?")
LABEL = re.compile(r"§\s?\d+(?:\.\d+)*")


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\u00ad", "")).strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--quote-index", type=int, default=-1, help="摘录所在列，默认最后一列")
    ap.add_argument("--docx", help="对照正文，检查 §标签 是否同步")
    ap.add_argument("--min-ratio", type=float, default=0.92)
    args = ap.parse_args()

    import pymupdf
    doc = pymupdf.open(args.pdf)
    pages = {i: norm(p.get_text()) for i, p in enumerate(doc, 1)}
    full = " ".join(pages.values())

    with open(args.spec, encoding="utf-8") as f:
        spec = json.load(f)

    problems = []
    for row in spec["rows"]:
        cells = row["cells"]
        quote = cells[args.quote_index]
        q = norm(quote)
        as_quote = bool(re.search(r"[A-Za-z]{4,}", q)) and "复算" not in q
        if as_quote and q not in full:
            best = (0.0, None)
            for pg, t in pages.items():
                for i in range(0, max(1, len(t) - len(q)), max(1, len(q) // 4)):
                    r = difflib.SequenceMatcher(None, q, t[i:i + len(q)]).ratio()
                    if r > best[0]:
                        best = (r, pg)
            tag = "PARAPHRASE" if best[0] >= 0.45 else "NOT_FOUND"
            problems.append(f"{row['no']}）{tag}: 摘录非逐字 (best {best[0]:.2f} p{best[1]})「{quote[:70]}…」")
        for cell in cells:
            for n in NUM.findall(cell):
                if n not in full and "复算" not in cell:
                    problems.append(f"{row['no']}）UNMARKED_COMPUTED: {n} 原文无此值，且未标注（复算）")

    if args.docx:
        from docx import Document
        body = "\n".join(p.text for p in Document(args.docx).paragraphs)
        table_labels = set()
        for row in spec["rows"]:
            for cell in row["cells"]:
                table_labels |= set(m.group(0).replace(" ", "") for m in LABEL.finditer(cell))
        docx_labels = set(m.group(0).replace(" ", "") for m in LABEL.finditer(body))
        for lb in sorted(table_labels - docx_labels):
            problems.append(f"SYNC: 证据表有 {lb}，正文没有（或已改名）")
        for lb in sorted(docx_labels - table_labels):
            problems.append(f"SYNC: 正文有 {lb}，证据表没有")

    print(f"rows={len(spec['rows'])} problems={len(problems)}")
    for p in problems:
        print(" -", p)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
