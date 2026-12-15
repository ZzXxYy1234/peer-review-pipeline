#!/usr/bin/env python3
"""逐条核验事实串：在 pymupdf 与 pypdf 两通道同时定位，报告页码与零命中。

claims.json:
[{"id": "1", "anchor": "separately printed and assembled molds", "note": "排除判据"},
 ...]

状态：BOTH=两通道同页命中；PARTIAL=仅一通道命中；SOFT=去空格后命中（出版行号插入所致）；ZERO=未命中。
"""
import argparse
import csv
import json
import os
import re
import sys


def norm(s):
    s = s.replace("\u00ad", "")
    s = re.sub(r"([A-Za-z])-\s+([a-z])", r"\1\2", s)   # 断词连字符：direc- tions -> directions
    return re.sub(r"\s+", " ", s).strip()


EDGE = "\"'“”‘’()[]{}.,;:!?‑–—/\\"


def _tok(w):
    return w.strip(EDGE)


def ordered_hit(page_text, anchor, max_gap=4):
    """允许行号数字等插入的按序词元匹配（忽略行首行尾标点，首词逐个起点回溯）。"""
    at = [_tok(w) for w in anchor.split()]
    at = [w for w in at if w]
    pt = [_tok(w) for w in page_text.split()]
    if not at:
        return False
    for start in (i for i, w in enumerate(pt) if w == at[0]):
        last, ok = start, True
        for tok in at[1:]:
            for j in range(last + 1, min(len(pt), last + 1 + max_gap)):
                if pt[j] == tok:
                    last = j
                    break
            else:
                ok = False
                break
        if ok:
            return True
    return False


def soft(s):
    return re.sub(r"\s+", "", s)


def locate_line(pages_lines, page_no, anchor):
    """返回锚点所在行的 y0（跨行锚点取首词所在行）。"""
    at = [_tok(w) for w in anchor.split() if _tok(w)]
    lines = pages_lines.get(page_no, [])
    for target in (" ".join(at[:3]), " ".join(at[-3:])):
        if not target:
            continue
        for ln in lines:
            if target in norm(ln["text"]):
                return ln["bbox"][1]
    return 0.0


def section_of(sections, page_no, y):
    hit = None
    for sec in sections:
        if (sec["page"], sec["y"]) <= (page_no, y):
            hit = sec
    return hit


def load(pymupdf_jsonl, pypdf_jsonl):
    chans = {}
    for name, path in (("pymupdf", pymupdf_jsonl), ("pypdf", pypdf_jsonl)):
        pages = {}
        with open(path, encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                pages[rec["page"]] = norm(" ".join(x["text"] for x in rec["lines"]))
        chans[name] = pages
    return chans


def locate(pages, anchor):
    n = norm(anchor)
    exact = [p for p, t in pages.items() if n in t]
    if exact:
        return exact, False
    s = soft(anchor)
    loose = [p for p, t in pages.items() if s and s in soft(t)]
    if loose:
        return loose, True
    order = [p for p, t in pages.items() if ordered_hit(t, n)]
    return order, bool(order)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--claims", required=True)
    ap.add_argument("--dir", help="containing fulltext.pymupdf.jsonl / fulltext.pypdf.jsonl")
    ap.add_argument("--out", default="claims_check.csv")
    ap.add_argument("--sections", help="section_map.py 产出的 JSON，用于核对节号与图表页码")
    args = ap.parse_args()

    pdf_dir = args.dir or os.path.dirname(args.out) or "."
    chans = load(os.path.join(pdf_dir, "fulltext.pymupdf.jsonl"),
                 os.path.join(pdf_dir, "fulltext.pypdf.jsonl"))

    with open(args.claims, encoding="utf-8") as f:
        claims = json.load(f)

    smap = {"sections": [], "floats": []}
    if args.sections:
        with open(args.sections, encoding="utf-8") as f:
            smap = json.load(f)

    raw_lines = {}
    with open(os.path.join(pdf_dir, "fulltext.pymupdf.jsonl"), encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            raw_lines[rec["page"]] = rec["lines"]

    rows, bad = [], 0
    for c in claims:
        pa, sa = locate(chans["pymupdf"], c["anchor"])
        pb, sb = locate(chans["pypdf"], c["anchor"])
        if pa and pb and set(pa) & set(pb):
            status = "BOTH"
        elif pa or pb:
            status = "SOFT" if (sa or sb) else "PARTIAL"
        else:
            status = "ZERO"
            bad += 1
        sec = None
        if pa and smap["sections"]:
            y = locate_line(raw_lines, pa[0], c["anchor"])
            found = section_of(smap["sections"], pa[0], y)
            sec = found["num"] if found else None
            want = c.get("section")
            if want and sec != want:
                status = f"SECTION:{sec}"
        fp = None
        if c.get("float") and smap["floats"]:
            kind, num = c["float"].split()
            for fl in smap["floats"]:
                if fl["kind"].lower() == kind.lower() and str(fl["num"]) == num:
                    fp = fl["page"]
                    if c.get("float_page") and int(c["float_page"]) != fp:
                        status = f"FLOAT_PAGE:{fp}"

        rows.append(dict(id=c.get("id", ""), anchor=c["anchor"],
                         section=sec, float_page=fp,
                         pymupdf_pages=";".join(map(str, pa)),
                         pypdf_pages=";".join(map(str, pb)),
                         status=status, note=c.get("note", "")))
        flag = "" if status == "BOTH" else "  <-- " + status
        print(f"[{status:7}] {c.get('id',''):>3} p{pa or pb}  {c['anchor'][:70]}{flag}")

    with open(args.out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "anchor", "pymupdf_pages", "pypdf_pages",
                                         "section", "float_page", "status", "note"])
        w.writeheader()
        w.writerows(rows)
    print(f"\n{len(rows)} claims, {bad} zero-hit -> {args.out}")
    if bad:
        print("零命中项必须删除或改写成不带事实的提问句，不得保留。", file=sys.stderr)


if __name__ == "__main__":
    main()
