#!/usr/bin/env python3
"""在自备论文库中检索可推荐引用的论文（可选库，用 --db 指定）。"""
import argparse
import os
import re
import sys

STOP = set("a an the of for and in on to with using based via from into is are "
           "研究 方法 我们 本文 论文 一个 一种".split())


def find_db(start="."):
    cur = os.path.abspath(start)
    for _ in range(6):
        cand = os.path.join(cur, "group_publications.md")
        if os.path.exists(cand):
            return cand
        cur = os.path.dirname(cur)
    return None


def score(entry, terms):
    low = entry.lower()
    hits = sum(1 for t in terms if t in low)
    return hits


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--topic", required=True, help="英文关键词，空格分隔")
    ap.add_argument("--db", help="自备论文库路径；默认向上查找 group_publications.md")
    ap.add_argument("--top", type=int, default=5)
    args = ap.parse_args()

    db = args.db or find_db()
    if not db or not os.path.exists(db):
        sys.exit("group_publications.md not found; pass --db")

    terms = [t.lower() for t in re.split(r"[^A-Za-z0-9-]+", args.topic) if t and t.lower() not in STOP]

    with open(db, encoding="utf-8") as f:
        lines = [l.rstrip() for l in f]

    entries = [l.lstrip("-* ") for l in lines if re.match(r"^\s*(-|\*|\d+\.)\s", l) and len(l) > 40]
    ranked = sorted(((score(e, terms), e) for e in entries), key=lambda x: -x[0])
    for s, e in ranked[: args.top]:
        if s == 0:
            continue
        print(f"[{s}] {e[:220]}")

    if not ranked or ranked[0][0] == 0:
        print("no candidate above zero; do not force a citation")


if __name__ == "__main__":
    main()
