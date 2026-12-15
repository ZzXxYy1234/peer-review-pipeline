# 回归测试基线（改脚本前先跑一遍，改完对数字）

两篇已审论文作为固定基准，任何脚本改动后重跑这几条命令，数字应与下表一致；不一致就说明判定规则被改坏了。

## 基准文件

| 简称 | PDF | 已交付成品 |
|---|---|---|
| 基准 A | 一篇 MDPI 双栏综述（23 页，页边有出版行号） | 16 条、5 页审稿意见 |
| 基准 B | 一篇 Wiley 单栏综述（40 页，标题与正文同字号） | 13 条、4 页审稿意见 |

## 期望输出

| 步骤 | 基准 A | 基准 B |
|---|---|---|
| `pdf_index.py` | pymupdf 23 = pypdf 23 | 40 = 40 |
| `section_map.py` | body 9.1，14 节，21 个 float | body 12.0，17 节，6 个 float（Fig1 p7 / Fig2 p13 / Table1 p17 / Fig3 p18 / Fig4 p22 / Fig5 p26） |
| `verify_claims.py`（11 条真锚点 + 2 条负样本） | 11 BOTH + 2 ZERO | — |
| `crop_evidence.py` 摘要句 | `n1.png` p1 lines 1–21，404 pt 宽，无行号 | `a1d.png` p5 lines 4–14，462 pt 宽，句子完整 |
| `lint_review.py` | items=16 hard=0 | items=13 hard=0 |
| `check_evidence.py`（含 1 条改写、1 条未标复算、1 个错 §） | `rows=5 problems=3`（PARAPHRASE 1、UNMARKED_COMPUTED 1、SYNC 1） | — |
| `build_review_docx.py` + `audit_docx.py` | audit PASSED，5 页 | 4 页 |

AIS 的节号反例可固定复现：`"We call this approach hybrid MEX"` 落在 §1（p5 末段，§2 标题在该页底部），任何把它标成 §2.1 的意见都会被打 `SECTION:1`。

## 已抓到的真实缺陷（回归时应持续为 0）

- 基准 A 第 11 条曾写 `under the keyword keyword ‘Robotics’`（重复词），`lint_review.py` 硬失败抓出，已按 run 级替换修正并重导 PDF，现 hard=0。
- 字母间距排印的刊名 `A P P L I E D S C I E N C E S` 会被朴素重复词规则误判，规则已限定为"长度 ≥2 的词重复"，单字母重复不再报。

## 复跑命令

```bash
python scripts/pdf_index.py --pdf <pdf> --out-dir <dir>
python scripts/section_map.py --pdf <pdf> --out <dir>/sections.json
python scripts/verify_claims.py --claims claims.json --dir <dir> --out <dir>/claims_check.csv --sections <dir>/sections.json
python scripts/crop_evidence.py --pdf <pdf> --page <n> --anchor "<逐字片段>" --out <dir>/evidence/x.png
python scripts/lint_review.py --docx <review.docx>
python scripts/check_evidence.py --pdf <pdf> --spec evidence.json --docx <review.docx>
```
