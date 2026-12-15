#!/usr/bin/env python3
"""审稿意见语言自检：口吻禁词、AI 腔句式、句长、标点、Unicode 上下标、因果断言、页号冗余。

硬规则（退出码 1）：Please 祈使句、Unicode 上下标、残留标记、重复词、禁词表命中、
长破折号、单句超过 --max-words（默认 30 词）。
提示项（不影响退出码）：冒号与分号逐条列出（冒号不作常规连接，分号不串句）；
因果连接词逐条列出，供与 claims 对照；同时出现图表号与 (p.N) 的条目。

禁词与句法依据见 references/writing-voice.md。
"""
import argparse
import re
import sys

HARD_PATTERNS = [
    (r"\bPlease\b", "Please 祈使句"),
    (r"[\u2080-\u2089\u00b9\u00b2\u00b3\u207b\u2070-\u2079]", "Unicode 上下标字符"),
    (r"[_^]\{", "残留 _{ } / ^{ } 标记"),
    (r"\b([A-Za-z]{2,})\s+\1\b", "重复词"),
    (r"\u2014", "长破折号 em dash"),
]

# 点名与 AI 腔高频词：命中即硬失败
BANNED = [
    (r"\bso that\b", "so that"),
    (r",\s*so\b", ", so"),
    (r"\byet\b", "yet"),
    (r"\bcarry(?:ing)? out\b", "carry out"),
    (r"\bcarries\b", "carries"),
    (r"to a degree that", "to a degree that"),
    (r"quantities that enter", "quantities that enter"),
    (r"under-?specified", "under-specified"),
    (r"\bIn addition\b", "In addition"),
    (r"\bMoreover\b", "Moreover"),
    (r"\bFurthermore\b", "Furthermore"),
    (r"\bIt is worth noting\b", "It is worth noting"),
    (r"\bwe note that\b", "we note that"),
    (r"\bit should be (?:noted|emphasized)\b", "it should be noted/emphasized"),
    (r"\bdelve(?:s|d)?\b", "delve"),
    (r"\bleverag(?:e|es|ed|ing)\b", "leverage"),
    (r"\bpivotal\b", "pivotal"),
    (r"\bcrucial\b", "crucial"),
    (r"\brobust(?:ly)?\b", "robust"),
    (r"\bcomprehensive\b", "comprehensive"),
    (r"\bunprecedented\b", "unprecedented"),
    (r"\bconclusively\b", "conclusively"),
    (r"\bsuperior\b", "superior"),
]
CAUSAL = re.compile(r"\b(attribut\w*|because|due to|therefore|thus|driven by|resulting from|"
                    r"stems? from|owing to|as a result)\b", re.I)
POINTER = re.compile(r"\b(Table|Figure|Fig\.?|Eq\.?|Section)\b")
PAGE = re.compile(r"\(p{1,2}\.?\s?\d+")
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(\[])")
ITEM = re.compile(r"^(\d{1,2})\)\s")


def sentences(t):
    return [s.strip() for s in SENT_SPLIT.split(t) if s.strip()]


def word_count(s):
    """按空白切分、只计含字母或数字的片段。5.5、398–401、0.5 各算一个词。"""
    return sum(1 for tok in s.split() if re.search(r"[A-Za-z0-9\u00c0-\u024f]", tok))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--docx", required=True)
    ap.add_argument("--max-words", type=int, default=30, help="单句词数上限，默认 30")
    args = ap.parse_args()

    from docx import Document
    doc = Document(args.docx)
    paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    item_paras = [p for p in doc.paragraphs if ITEM.match(p.text.strip())]
    items = [(int(m.group(1)), t) for t in paras if (m := ITEM.match(t))]
    prose = [t for t in paras if not ITEM.match(t) and not re.match(r"^(Reviewer Comments|\d\.\s)", t)]

    hard, soft = [], []
    for p in item_paras:
        n = int(ITEM.match(p.text.strip()).group(1))
        for run in p.runs:
            if run.bold:
                hard.append(f"{n}) 条目内加粗引导词：“{run.text[:30]}”")
    for n, t in items:
        for pat, label in HARD_PATTERNS + BANNED:
            m = re.search(pat, t)
            if m:
                hard.append(f"{n}) {label}: “{m.group(0)[:30]}”")
        for m in CAUSAL.finditer(t):
            soft.append(f"{n}) 因果词 “{m.group(0)}”：需有逐字原文支撑，否则改为纯事实陈述")
        if POINTER.search(t) and PAGE.search(t):
            soft.append(f"{n}) 同条既指图表又写页号：删页号（保留 (p.N) 仅限无可指代物处）")
        if ":" in t:
            soft.append(f"{n}) 冒号：确认只用于引出清单或定义，不作常规连接")
        if ";" in t:
            soft.append(f"{n}) 分号：确认只用于括号内坐标列表，不串两个独立判断")

    for t in prose:
        for pat, label in BANNED:
            m = re.search(pat, t)
            if m:
                hard.append(f"总体段 {label}: “{m.group(0)[:30]}”")
        if "\u2014" in t:
            hard.append("总体段 长破折号 em dash")

    long_sent = []
    for tag, t in [(f"{n})", t) for n, t in items] + [("总体段", t) for t in prose]:
        for s in sentences(t):
            k = word_count(s)
            if k > args.max_words:
                long_sent.append((tag, k, s))
                hard.append(f"{tag} 单句 {k} 词，超过 {args.max_words}：{s[:90]}")

    print(f"items={len(items)} hard={len(hard)} soft={len(soft)} "
          f"longest={max((k for _, k, _ in long_sent), default=0)} words")
    for h in hard:
        print(" HARD -", h)
    for s in soft:
        print(" note -", s)
    sys.exit(1 if hard else 0)


if __name__ == "__main__":
    main()
