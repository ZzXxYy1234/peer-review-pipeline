#!/usr/bin/env python3
"""按句子边界裁剪证据图：整栏宽度、完整句子、排除页边行号。

默认行为
- 锚点所在 block 的 x 范围决定左右边界（不把页边行号带进图，也不切右缘）
- 上下按句读边界扩展：向上补到句首，向下补到句末（最多 6 行）
- 可选 --stitch-page / --stitch-anchor 把跨页切断的句子拼成一张上下拼接图
"""
import argparse
import os
import sys

SENT_END = (".", "!", "?", "。", "！", "？")


def collect(page):
    import pymupdf
    blocks = []
    for blk in page.get_text("dict")["blocks"]:
        lines = []
        for ln in blk.get("lines", []):
            txt = "".join(s["text"] for s in ln["spans"]).strip()
            if txt:
                lines.append((pymupdf.Rect(ln["bbox"]), txt))
        if lines:
            blocks.append({"rect": pymupdf.Rect(blk["bbox"]), "lines": lines})
    return blocks


def margin_limits(page):
    """识别页边行号栏，返回 (左界, 右界)：正文不应越过这两条线。"""
    import collections
    cnt = collections.Counter()
    for blk in page.get_text("dict")["blocks"]:
        for ln in blk.get("lines", []):
            for sp in ln["spans"]:
                t = sp["text"].strip()
                if t.isdigit() and len(t) <= 4:
                    cnt[round(sp["bbox"][0] / 10) * 10] += 1
    width = page.rect.width
    right = left = None
    for x, c in cnt.items():
        if c >= 8 and x > width * 0.82:
            right = min(right, x) if right else x
        if c >= 8 and x < width * 0.18:
            left = max(left, x) if left else x
    return (left + 18 if left else 0), (right - 4 if right else width)


def find(blocks, anchor):
    for bi, blk in enumerate(blocks):
        for li, (r, t) in enumerate(blk["lines"]):
            if anchor in " ".join(t.split()):
                return bi, li
    # 跨行锚点：跳过纯数字行（出版行号）后按序拼接
    packed = [(bi, li, t.replace(" ", "")) for bi, b in enumerate(blocks)
              for li, (r, t) in enumerate(b["lines"]) if not (t.isdigit() and len(t) <= 4)]
    a = anchor.replace(" ", "")
    acc = ""
    for bi, li, t in packed:
        acc += t
        if a in acc:
            return bi, li
    return -1, -1


def starts_new(txt):
    """该行是否新起一句（大写/数字/引号/括号开头）。"""
    t = txt.lstrip()
    return bool(t) and (t[0].isupper() or t[0].isdigit() or t[0] in "\u201c\"'([")


def span(blk, li, use_sentence, margin):
    lines = blk["lines"]
    if not use_sentence:
        return max(0, li - margin), min(len(lines) - 1, li + margin)
    start = end = li
    # 向上：前一行收句且当前行另起一句才算句首；行尾连字符、小写续行都继续上溯
    while start > 0 and li - start < 12:
        if lines[start - 1][1].rstrip().endswith(SENT_END) and starts_new(lines[start][1]):
            break
        start -= 1
    # 向下：本行收句且下一行另起一句才算句末
    while end < len(lines) - 1 and end - li < 12:
        if lines[end][1].rstrip().endswith(SENT_END) and starts_new(lines[end + 1][1]):
            break
        end += 1
    return start, end


def crop(pdf, page_no, anchor, out, use_sentence, pad, dpi, margin):
    import pymupdf
    doc = pymupdf.open(pdf)
    page = doc[page_no - 1]
    blocks = collect(page)
    bi, li = find(blocks, anchor)
    if bi < 0:
        sys.exit(f"anchor not found on page {page_no}: {anchor!r}")
    blk = blocks[bi]
    s, e = span(blk, li, use_sentence, margin)
    y0 = blk["lines"][s][0].y0
    y1 = blk["lines"][e][0].y1
    lo, hi = margin_limits(page)
    x0 = max(blk["rect"].x0 - 4, lo)
    x1 = min(blk["rect"].x1 + 4, hi)
    clip = pymupdf.Rect(x0, y0 - 0.5, x1, y1 + 0.5) & page.rect
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    page.get_pixmap(dpi=dpi, clip=clip).save(out)
    print(f"{out}  p{page_no} lines {s + 1}-{e + 1}/{len(blk['lines'])}  "
          f"{round(clip.width)}x{round(clip.height)}pt")
    return out


def stitch(top, bottom, out):
    from PIL import Image
    a, b = Image.open(top), Image.open(bottom)
    w = max(a.width, b.width)
    canvas = Image.new("RGB", (w, a.height + b.height + 8), "white")
    canvas.paste(a, (0, 0))
    canvas.paste(b, (0, a.height + 8))
    canvas.save(out)
    print(f"stitched -> {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--page", type=int, required=True)
    ap.add_argument("--anchor", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--margin", type=int, default=3, help="--no-sentence 时的上下文行数")
    ap.add_argument("--no-sentence", action="store_true", help="改用固定行数上下文")
    ap.add_argument("--pad", type=float, default=3, help="上下留白，太大会带进相邻行")
    ap.add_argument("--dpi", type=int, default=200)
    ap.add_argument("--stitch-page", type=int, help="跨页续句所在页")
    ap.add_argument("--stitch-anchor", help="续页上的锚点")
    args = ap.parse_args()

    crop(args.pdf, args.page, args.anchor, args.out,
         not args.no_sentence, args.pad, args.dpi, args.margin)

    if args.stitch_page and args.stitch_anchor:
        second = os.path.splitext(args.out)[0] + "_cont.png"
        crop(args.pdf, args.stitch_page, args.stitch_anchor, second,
             not args.no_sentence, args.pad, args.dpi, args.margin)
        stitch(args.out, second, os.path.splitext(args.out)[0] + "_full.png")


if __name__ == "__main__":
    main()
