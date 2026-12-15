#!/usr/bin/env python3
"""审稿 DOCX 自检：事实串、禁用词、字体、斜体、上下标 run、条目编号连续性。"""
import argparse
import re
import sys

from docx import Document


def run_audit(docx_path, keys, require_math=False):
    doc = Document(docx_path)
    paras = [p for p in doc.paragraphs if p.text.strip()]
    text = "\n".join(p.text for p in paras)

    problems = []
    keys = [re.sub(r"[_^]\{(.+?)\}", r"\1", k) for k in keys]
    for k in keys:
        if k not in text:
            problems.append(f"missing key: {k}")

    if re.search(r"\bPlease\b", text):
        problems.append("found 'Please' imperative")

    italic = sum(1 for p in paras for r in p.runs if r.font.italic)
    if italic:
        problems.append(f"{italic} italic run(s) present")

    names = {r.font.name for p in paras for r in p.runs if r.text.strip()}
    bad_font = {n for n in names if n and "Times New Roman" not in n}
    if bad_font:
        problems.append(f"non-TNR fonts: {sorted(bad_font)}")

    subs = sum(1 for p in paras for r in p.runs if r.font.subscript)
    sups = sum(1 for p in paras for r in p.runs if r.font.superscript)
    if subs == 0 and sups == 0:
        if require_math:
            problems.append("no subscript/superscript run found (check formula rendering)")
        else:
            print("note: no sub/superscript run (text-only paper; pass --expect-math to enforce)")

    items = [p.text for p in paras if re.match(r"^\d{1,2}\)\s", p.text)]
    nums = [int(re.match(r"^(\d{1,2})\)", t).group(1)) for t in items]
    if nums != list(range(1, len(nums) + 1)):
        problems.append(f"item numbering not continuous: {nums}")

    print(f"paragraphs={len(paras)} items={len(nums)} sub={subs} sup={sups} italic={italic}")
    print(f"item numbers: {nums}")
    if problems:
        print("\nFAILED:")
        for p in problems:
            print(" -", p)
        return 1
    print("\nPASSED")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--docx", required=True)
    ap.add_argument("--keys", help="文本文件，一行一个必须出现的事实串")
    ap.add_argument("--expect-math", action="store_true", help="要求存在上下标 run")
    args = ap.parse_args()

    keys = []
    if args.keys:
        with open(args.keys, encoding="utf-8") as f:
            keys = [line.strip() for line in f if line.strip()]
    sys.exit(run_audit(args.docx, keys, args.expect_math))


if __name__ == "__main__":
    main()
