#!/usr/bin/env python3
"""生成飞书证据文档的 XML：三/四列对照表 + 表外宽幅裁剪图 + 推荐引用对位。

evidence.json:
{"title": "...", "intro": "...",
 "columns": ["意见数据点", "原文位置", "原文摘录"],
 "widths": [300, 190, 330],
 "rows": [{"no": "1", "cells": ["...", "...", "..."], "imgs": ["i1_fig5.png"]}],
 "gallery": {"intro": "...", "captions": {"i1_fig5.png": "p.26 Figure 5 ..."}},
 "refs": {"intro": "...", "citation": "For reference ...", "tail": "..."}}

用法: python feishu_evidence_xml.py --spec evidence.json --evidence-dir evidence --out draft.xml
再:   lark-cli docs +create --doc-format xml --content @draft.xml
"""
import argparse
import json
import os


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--evidence-dir", required=True)
    ap.add_argument("--out", default="draft.xml")
    ap.add_argument("--img-width", type=int, default=760)
    args = ap.parse_args()

    with open(args.spec, encoding="utf-8") as f:
        spec = json.load(f)

    ev = os.path.abspath(args.evidence_dir).replace("\\", "/")
    cols = spec.get("columns", [])
    widths = spec.get("widths", [round(820 / max(len(cols), 1))] * len(cols))
    rows = spec["rows"]

    missing = [im for r in rows for im in r.get("imgs", [])
               if not os.path.exists(os.path.join(args.evidence_dir, im))]
    if missing:
        raise SystemExit(f"missing evidence images: {missing}")

    xml = [f"<title>{esc(spec['title'])}</title>"]
    if spec.get("intro"):
        xml.append(f"<p>{esc(spec['intro'])}</p>")

    xml.append("<h1>一、意见与证据对照</h1>")
    xml.append("<table><colgroup>" + "".join(f'<col width="{w}"/>' for w in widths) + "</colgroup>")
    xml.append("<thead><tr>" + "".join(
        f'<th background-color="light-gray"><p>{esc(c)}</p></th>' for c in cols) + "</tr></thead><tbody>")
    for r in rows:
        cells = "".join(f'<td vertical-align="top"><p>{esc(c)}</p></td>' for c in r["cells"])
        xml.append(f"<tr>{cells}</tr>")
    xml.append("</tbody></table>")

    xml.append("<h1>二、逐条裁剪证据</h1>")
    if spec.get("gallery", {}).get("intro"):
        xml.append(f"<p>{esc(spec['gallery']['intro'])}</p>")
    caps = spec.get("gallery", {}).get("captions", {})
    for r in rows:
        imgs = r.get("imgs", [])
        if not imgs:
            continue
        xml.append(f"<p><b>{esc(r['no'])}）</b></p>")
        for im in imgs:
            xml.append(f'<img path="@{ev}/{im}" width="{args.img_width}" '
                       f'caption="{esc(caps.get(im, im))}"/>')

    if spec.get("refs"):
        xml.append("<h1>三、本组论文推荐引用对位</h1>")
        for key in ("intro", "citation", "tail"):
            if spec["refs"].get(key):
                xml.append(f"<p>{esc(spec['refs'][key])}</p>")

    out_dir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(out_dir, exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(xml))
    print(f"{args.out}  rows={len(rows)} imgs={sum(len(r.get('imgs', [])) for r in rows)}")


if __name__ == "__main__":
    main()
