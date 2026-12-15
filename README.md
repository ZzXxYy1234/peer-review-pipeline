# peer-review-pipeline

一套可移植的期刊审稿流水线：事实双通道核验、按句裁剪取证、生成 EN/CN 双版审稿意见 Word、逐页验收、飞书证据对照表三查。脚本只依赖公开库，路径全部相对工作目录。

## 安装

```bash
python -m pip install pymupdf pypdf python-docx Pillow
```

导出 PDF 时：Windows 走 Word COM；其它平台需装 LibreOffice（`soffice`），并自行确认字体未被替换。

## 目录

```text
SKILL.md                              流程与硬规则（先读这个）
config.example.json                   可选配置模板
references/mdpi-format.md             MDPI 排版规格与 review.json 结构
references/verification-protocol.md   核验通道、常见陷阱与裁剪规范
references/writing-voice.md            语域、句长、段落与条目结构
references/error-catalog.md           已发生的错误模式与自检顺序
references/regression-baseline.md      自建回归基线的方法与期望行为
references/group-publications.example.md  自备论文库格式示例（可选）
scripts/*.py                          11 个脚本，每个都有 --help
```

## 五分钟上手

```bash
# 1) 准备工作目录，放入投稿或返修稿 PDF
mkdir review_workspace && cd review_workspace

# 2) 建文本索引与章节映射
python ../scripts/pdf_index.py --pdf manuscript.pdf --out-dir .
python ../scripts/section_map.py --pdf manuscript.pdf --out sections.json

# 3) 写 claims.json 后核验（锚点必须逐字）
python ../scripts/verify_claims.py --claims claims.json --dir . --out evidence/claims_check.csv --sections sections.json

# 4) 按句裁证据图
python ../scripts/crop_evidence.py --pdf manuscript.pdf --page 5 --anchor "<verbatim fragment>" --out evidence/i1.png

# 5) 按 review.json 出稿（EN + CN）
python ../scripts/build_review_docx.py --spec review.json --out-en Review_EN.docx --out-cn Review_CN.docx

# 6) 自检与逐页验收
python ../scripts/lint_review.py --docx Review_EN.docx --max-words 30
python ../scripts/audit_docx.py --docx Review_EN.docx --keys keys.txt
python ../scripts/export_render.py --docx Review_EN.docx --pdf review.pdf --png-dir render

# 7) 证据对照表（飞书）
python ../scripts/feishu_evidence_xml.py --spec evidence.json --evidence-dir evidence --out draft.xml
python ../scripts/check_evidence.py --pdf manuscript.pdf --spec evidence.json --docx Review_EN.docx
```

## 可选：自备论文库推荐引用

默认不推荐任何文献。若确有自备论文库，把题录按 `references/group-publications.example.md` 的格式写成一行一条，然后：

```bash
python ../scripts/group_citations.py --topic "keyword one keyword two" --db group_publications.md --top 3
```

只作候选；插入前先确认该文献未出现在稿件参考文献表。没有自然落点就不要硬塞。

## 设计约束

- 节号与图表页码只认结构层（`section_map.py`），不看页面位置。
- 摘录只允许从 PDF 复制，禁止概括生成；复算值必须标"（复算）"并给算式。
- 证据表的 `§` 标签与正文必须同一套，交稿前 `check_evidence.py` problems=0。
- 交付前必须 `export_render.py` 出图并逐页目视。
