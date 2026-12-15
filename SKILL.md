---
name: peer-review-pipeline
description: 协助完成期刊审稿的标准流水线，覆盖首次审稿与返修再审（minor/major）、事实与数值的双通道核验、审稿意见撰写与 MDPI Word 排版、原文裁剪取证、飞书证据对照表、自备论文库推荐引用插入与逐页验收。当任务涉及 MDPI/Elsevier/Springer 等期刊的 review request、审稿意见、返修稿复核、response letter 评估、审稿证据整理或"帮我评一下这篇""上一轮意见落实情况"时使用。
---

# 期刊审稿流水线

## 硬规则（先读，违反即返工）

1. **俯瞰姿态**：只指出问题与要求，删去解释、正评、重要性论证、替作者设计方案。每条意见自问"审稿人会不会花这个时间写这句"，不会就删。
2. **事实零编造**：意见里每个数值、图表号、节号、页号、公式、文献条目，必须两法核对后才写（见 `references/verification-protocol.md`）。零命中就删，或改写成不带事实的提问句。
3. **不写 "Please"**：英文用 `should be` / `the authors should` / 陈述句 / 疑问句；中文审稿可保留"请"。
4. **页号克制**：只在无图号、表号、节号、公式号可指代时保留 `(p.N)`；能指图表就不写页号。返修稿页码会变，能指向表格行/条目号就指向它们。
5. **意见分布**：方法与论证类问题占主体，形式类（排版、错字、文献格式）集中在最后两三条，不逐条罗列鸡毛蒜皮。
6. **自备论文库引用**：查自备论文库（可选，格式见 `references/group-publications.example.md`），只在有自然落点处插一条，句式 `For reference: 题录`，并标注"供参考非必须"；没有落点就不插，绝不硬塞。
7. **语域与句法**：每句 ≤30 词、一句一命题；不用长破折号，冒号不作连接，分号不串句；`so / yet / carry out / to a degree that / under-specified / the quantities that enter` 一类一律不写；英文用英式拼写。规则与 bad→good 对照见 `references/writing-voice.md`，交稿前 `lint_review.py --max-words 30` 必须 hard=0。
8. **结构约束**：Overall 按"问题缺口 → 做法 → 自报效果结果 → 一句肯定 → 返修档位与概括原因"五步成文；Specific 不设汇总复述条（把前面条目结论重列一遍的整条删除）；条目编号后直接进正文，开头不加小标题或加粗引导词。

## 流水线

### 1. 建任务目录

```text
projects/<journal>-<manuscript-id>_review/
├── <journal>-<id>-peer-review-v1.pdf     # 投稿或返修稿（保留原文件名）
├── response_to_reviewers.pdf/txt         # 返修轮次的作者回复
├── fulltext.*.jsonl                      # 文本层索引（第 3 步生成）
├── evidence/                             # 裁剪图
├── render/                               # 验收用逐页 PNG
└── Review_<id>_Round<N>_EN.docx / 审稿意见_<id>_第<N>轮_CN内部对照.docx
```

### 2. 判状态

首次审稿：确认稿件类型、期刊范围、稿件页数。返修再审：在稿件页面 Review History 或决定信里确认本轮档位（minor/major），不要凭印象；返修轮次还要读 response letter，逐条对"承诺 vs 实际改动"，作者没写进回复的不算落实。

### 3. 建索引

```bash
python scripts/pdf_index.py --pdf <pdf> --out-dir <dir>
python scripts/section_map.py --pdf <pdf> --out <dir>/sections.json
```

`pdf_index` 输出 `fulltext.pymupdf.jsonl` 与 `fulltext.pypdf.jsonl`（逐页逐行），后续所有定位都基于这两份，不靠肉眼翻页。`section_map` 按字号/斜体/加粗判定章节标题，输出每节起始行与行区间，同时抽出 Table/Figure float 的真实所在页。**节号不能靠"这句在页上挨着哪个标题"推断**，必须查 `sections.json`；表页码取 caption 落页，不是正文提到它的那一页。

### 4. 通读与取问题

先把摘要、方法、结果表、结论逐节读完，再动手写。优先抓：
- 分类/筛选判据与图、表、正文互相矛盾的地方；
- 无定义、无条件的绝对数值（百分比、倍数、阈值）；
- 表的列与正文宣称的机制不匹配；
- 统计表缺离散度却做机制归因；
- 把"不可区分"写成"更差/更好"的结论句；
- 引用错配、重复条目、导出残留字符。

### 5. 核验（写每条意见之前做，不是之后）

```bash
python scripts/verify_claims.py --claims claims.json --dir <dir> --out evidence/claims_check.csv --sections <dir>/sections.json
```

`claims.json` 每条含 `id`、`anchor`（原文片段，务必逐字）、`note`，可选 `section`（如 `5.5`）、`float`（如 `Table 10`）、`float_page`（如 `24`）。脚本同时查 pymupdf 与 pypdf 两通道，先逐字、再去连字符/去空格、最后按序词元回退（容忍行号插入），报告页码与零命中；带 `section`/`float_page` 的条目还会按 `sections.json` 比对，不符时打 `SECTION:x` / `FLOAT_PAGE:y`。零命中项必须删或改写。数值另做一遍算术或外部核对（Crossref/官网），两法都过才落笔。

### 6. 取证据

```bash
python scripts/crop_evidence.py --pdf <pdf> --page 8 --anchor "separately printed" --out evidence/ma_molds.png
python scripts/crop_evidence.py --pdf <pdf> --page 23 --anchor "0.8 percentage points" --out evidence/s55.png --stitch-page 24 --stitch-anchor "residual"
```

按句子边界裁剪：锚点所在文本块决定左右边界（自动识别页边行号栏并排除，不切正文右缘），上下扩展到句首/句末（最多 12 行），判定"新起一句"要求前一行收句且本行首字母大写/数字/引号开头，因此连字符断词与小写续行不会被当成句界。上下留白固定 0.5 pt，改大会把相邻行带进图里。跨页被切断的句子用 `--stitch-page/--stitch-anchor` 拼成一张带页码标注的图。只看"数字看得清"不算通过，逐张目检四个边界。

### 7. 自备论文库引用对位

```bash
python scripts/group_citations.py --topic "soft robot self-healing" --top 3
```

读自备论文库，找与当前段落论点最贴的一篇，按 `For reference: 作者. 题名. 刊名 年,卷(期),页码.` 插入该条意见末尾，并写"供参考非必须"。一轮审稿最多 1–3 条，返修轮不重复插入已被采纳的。

### 8. 出稿（EN 正式版 + CN 内部对照版）

先读 `references/writing-voice.md` 定语域，再写条目正文。若当前环境装有 nature 系列技能，按该文件第四节加载 `nature-polishing` 的 `static/core/stance.md`、`static/fragments/language/en.md`、`references/style-guardrails.md` 三个文件；`nature-reviewer` 只取其语域红线（不用破折号与冒号作连接、severity 由论证影响决定、位置给可核对坐标），**不得套用其 3 位互盲审稿人 + synthesis 的产物结构**，那与本节的 MDPI 单审稿人表单不兼容。其余 nature 技能不加载。

```bash
python scripts/build_review_docx.py --spec review.json --out-en Review_<id>_Round<N>_EN.docx --out-cn 审稿意见_<id>_第<N>轮_CN内部对照.docx
```

`review.json` 结构见 `references/mdpi-format.md`。排版要点：Times New Roman、标题 18 pt 居中、Overall comments 16 pt 加粗、Specific comments 用 Heading 4 12 pt 不加粗、中文版两端对齐 1.5 倍行距、上下标用 Word 原生 run（`d_{33}` → d + 下标 33，`N^{−1}` → N + 上标 −1），禁止 Unicode 上下标字符。Overall 与条目结构按硬规则第 8 条；成稿后回看每条是否只复述旧结论，是则整条删除。

### 9. 验收

```bash
python scripts/lint_review.py --docx Review_<id>_Round<N>_EN.docx --max-words 30
python scripts/audit_docx.py --docx Review_<id>_Round<N>_EN.docx --keys keys.txt --expect-math
python scripts/export_render.py --docx <docx> --pdf <pdf> --png-dir render
```

lint 查祈使句 Please、Unicode 上下标、残留 `_{ }`、重复词、禁词表（so/yet/carry out/to a degree that/under-specified/In addition/Moreover/robust/crucial 等）、长破折号、单句超过 30 词（硬失败）；冒号、分号、因果连接词、同条既指图表又写页号（提示项）。硬失败为 0 才继续；提示项逐条对 claims 自查，冒号与分号不在括号坐标列表内的一律拆句。audit 查必备事实串、字体与斜体、上下标 run 数、条目编号连续性；另扫条目段落内有无加粗引导 run。render 后逐页目视：公式是否断裂、有无拉伸行、表格是否跨页、页数是否与预期一致、末条是否整段不跨页。**没做 render 目视不算交付。**

### 10. 证据文档（飞书）

```bash
python scripts/feishu_evidence_xml.py --spec evidence.json --evidence-dir evidence --out draft.xml
lark-cli docs +create --doc-format xml --content @draft.xml
```

表结构用三列或四列（意见数据点｜原文位置｜原文摘录｜裁剪图），图片一律放表格之外、宽度 700–760 px 单独铺，不要塞进单元格（会缩到 300 px 看不清）。摘录列必须是逐字复制，不能由概括生成；复算出来的数字必须在同一格标"（复算）"并给出算式，不能与作者写下的数字混在一列。写完回读校验行数与图片数，再跑第 11 步。

### 11. 证据表三查（与正文互读）

```bash
python scripts/check_evidence.py --pdf <pdf> --spec evidence.json --docx Review_<id>_Round<N>_EN.docx
```

三查：摘录是否逐字在原文（非逐字报 PARAPHRASE/NOT_FOUND）、每个数字是否原文有值或已标"（复算）"、证据表里的 `§x.y` 与正文是否同一套（两处分别维护必然不同步）。任一报错就改证据表并重跑，直到 problems=0；改完正文要重跑一遍，表与正文互读是交付前的最后一道。

## 脚本

| 脚本 | 用途 |
|---|---|
| `scripts/pdf_index.py` | pymupdf + pypdf 双通道逐页逐行索引 |
| `scripts/verify_claims.py` | 逐条核验事实串是否在原文、落在哪页 |
| `scripts/crop_evidence.py` | 行级锚点裁剪，整行对齐、不切字 |
| `scripts/build_review_docx.py` | 按 MDPI 模板生成 EN/CN 双版，含上下标 |
| `scripts/audit_docx.py` | 格式与事实串自检（纯文字稿默认不要求公式，公式稿加 `--expect-math`） |
| `scripts/export_render.py` | Word 导出 PDF 并逐页渲染 |
| `scripts/feishu_evidence_xml.py` | 生成飞书证据文档的表与图 XML |
| `scripts/group_citations.py` | 在自备论文库里检索可推荐引用 |
| `scripts/section_map.py` | 判定章节标题与每节行区间，抽 Table/Figure float 真实页码 |
| `scripts/check_evidence.py` | 证据表三查：逐字摘录、复算标注、§标签与正文同步 |
| `scripts/lint_review.py` | 口吻与语言 lint：Please、Unicode 上下标、重复词、禁词表、长破折号、单句超 30 词（硬失败）；冒号/分号/因果连接词/页号冗余（提示） |

细节读 `references/mdpi-format.md`（排版与模板、review.json 结构）、`references/writing-voice.md`（语域、句长、段落与条目结构、nature 系列技能接入方式）、`references/verification-protocol.md`（核验口径、常见陷阱）、`references/error-catalog.md`（已发生的十五类错误及其发现方式，写稿前先扫一遍）与 `references/regression-baseline.md`（两篇基准论文的期望输出，改脚本后对数字）。
