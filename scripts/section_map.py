#!/usr/bin/env python3
"""抽取章节与图表位置（按字体/编号/字号判定，不看"页上紧挨哪个标题"）。

输出 JSON：{"body_size": 12.0,
             "sections": [{num,title,page,y}],
             "floats":   [{kind,num,page,y,caption}]}

节号判定规则：
  1. 有编号（`3`、`3.2`、`3.2.1`）+ 加粗/斜体 + 行短 + 不以句号结尾 → 标题；
  2. 无编号但命中已知节名（Abstract/Introduction/Methods/Results/Discussion/Conclusion/References…）；
  3. 其余加粗短行不算标题，避免把项目符号首句、图表内标签、页眉当成节。

图/表页码取 caption 所在页（float 真实位置），不是正文提到它的那一页。
caption 判定排除正文引用句（`Figure 5 suggests that…`、`Figure 3-4 show…`）。

用法：
  python section_map.py --pdf paper.pdf --out sections.json
"""
import argparse
import json
import re
import statistics

HEAD = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+(\S.*)$")
CAPTION = re.compile(r"^(Table|Figure)\s+(\d+)\s*[.:\-–]\s*([A-Z(][^\n]*)$")
KNOWN = re.compile(
    r"^(Abstract|Introduction|Background|Related Work|Literature Review|Methods?|"
    r"Materials and Methods|Experimental|Results?|Discussion|Conclusions?|"
    r"References|Bibliography|Acknowledg(e)?ments|Appendix|Supplementary)", re.I)


def clean(title):
    return title.strip(" .:;-–")[:90]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    import pymupdf
    doc = pymupdf.open(args.pdf)

    sizes = []
    for page in doc:
        for blk in page.get_text("dict")["blocks"]:
            for ln in blk.get("lines", []):
                for sp in ln["spans"]:
                    if sp["text"].strip():
                        sizes.append(round(sp["size"], 1))
    body = statistics.median(sizes) if sizes else 10.0

    sections, floats = [], []
    for pno, page in enumerate(doc, 1):
        for blk in page.get_text("dict")["blocks"]:
            for ln in blk.get("lines", []):
                txt = "".join(sp["text"] for sp in ln["spans"]).strip()
                if not txt or len(txt) > 220:
                    continue
                sp0 = ln["spans"][0]
                y = round(ln["bbox"][1], 1)
                face = sp0.get("font", "")
                emphasized = (bool(sp0.get("flags", 0) & 16) or "Bold" in face
                              or "Ital" in face or bool(sp0.get("flags", 0) & 2))
                big = sp0["size"] >= body * 1.06

                m = CAPTION.match(txt)
                if m:
                    floats.append({"kind": m.group(1).title(), "num": int(m.group(2)),
                                   "page": pno, "y": y,
                                   "caption": f"{m.group(1).title()} {m.group(2)} {m.group(3)}"[:160]})
                    continue

                hm = HEAD.match(txt)
                if hm:
                    title = clean(hm.group(2))
                    if len(title) < 3:
                        continue
                    letters = sum(c.isalpha() or c.isspace() for c in title)
                    if letters / len(title) < 0.6:      # 排除 "3.14159" 之类数值行
                        continue
                    if emphasized and len(txt) <= 85 and not txt.rstrip().endswith((".", ";")):
                        sections.append({"num": hm.group(1), "title": title,
                                         "page": pno, "y": y})
                    continue

                if emphasized and KNOWN.match(txt) and len(txt) <= 40:
                    sections.append({"num": None, "title": clean(txt), "page": pno, "y": y})

    seen, keep = set(), []
    for s in sections:
        key = (s["num"], s["title"].lower())
        if key in seen:
            continue
        seen.add(key)
        keep.append(s)
    sections = keep

    out = {"body_size": body, "sections": sections, "floats": floats}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    print(f"body={body}  sections={len(sections)}  floats={len(floats)}")
    for s in sections[:8]:
        print(f"  §{s['num']} {s['title'][:60]}  p{s['page']} y={s['y']}")
    for f in floats[:6]:
        print(f"  {f['kind']} {f['num']}  p{f['page']} y={f['y']}")


if __name__ == "__main__":
    main()
