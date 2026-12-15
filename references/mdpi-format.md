# MDPI 审稿意见排版与模板

## 文档结构（英文正式版）

| 元素 | 规格 |
|---|---|
| `Reviewer Comments` 标题 | TNR 18 pt，居中，段后 12 pt |
| `1. Overall comments` | TNR 16 pt，加粗，段前 12 pt |
| `2. Specific comments` | TNR 16 pt，加粗，段前 12 pt |
| 各条意见 | Heading 4 样式、TNR 12 pt、不加粗、两端对齐、1.5 倍行距、首行无小标题直接进正文 |
| 编号 | `1) … N)`，条目之间段后 6 pt |
| 页面 | A4，左右 2.54 cm，上下 2.54 cm |
| 语言 | 纯英文，无中文字符，无 "Please" 开头句；每句 ≤30 词、一句一命题、无长破折号，见 `writing-voice.md` |

中文内部对照版同结构，标题换 `审稿意见`，正文用中文，两端对齐 1.5 倍行距，`请` 可用于中文条目；每条与英文版逐条对应、条数一致。

## 意见写法

- **Overall 段五步行文**：问题缺口 → 作者做法 → 自报效果结果（回摘要/结论核对）→ 一句肯定（只认设计动作）→ 返修档位与三条以内概括原因；第二段不复述逐条证据。
- **Specific 不设汇总复述条**：把前面条目结论重新罗列一遍的"总结条"整条删除；总体判断只放在 Overall 第二段。
- 每条 = 位置 + 事实 + 要求。例：`Section 6.2 states that … ; Table 14 reports … ; the two cannot hold at once.`
- 条目编号后直接进正文，开头不加小标题、加粗引导词或冒号标签。
- 不给建议方案；要说清"读者据此会得到什么错误结论"时，也只写结论错在哪，不写"建议作者补 …"的施工图。
- 统计类问题必须点名表号与数字：`with n = 4 per family, the four paired intervals [−1.82, 1.02], … all contain zero.`
- 返修轮：先判"承诺是否兑现"，兑现的写一句 `The authors now report …`（只作事实交代，不表扬），未兑现的直接指出缺口；新引入的问题另起条目。

## `review.json` 结构

```json
{
 "id": "journal-manuscript-id",
 "title": "Reviewer Comments",
 "sections": [
   {"heading": "1. Overall comments", "zh": "1. 总体意见",
    "paras": ["...", "..."]},
   {"heading": "2. Specific comments", "zh": "2. 具体意见",
    "items": [
      {"en": "Section 2.1 (p.6) lists four exclusion criteria ...",
       "zh": "§2.1（p.6）列出四类排除判据 ……",
       "ref": "For reference: Author, A.; Author, B. Article title describing the method. Journal 2024, 12(3), 101-115."}
    ]}
 ]
}
```

- `items[].ref` 可选，渲染为条目末句"供参考非必须"的推荐引用。
- 行内标记：`_{...}` 下标、`^{...}` 上标（会被转成 Word 原生上下标 run），`**...**` 加粗。
- 结论段（推荐档位）写在 `sections` 末尾，形如 `The manuscript requires major revision before it can be considered further.`，不放小标题。

## 生成后必须人工过一遍

1. 用 `audit_docx.py` 查事实串与禁用词；
2. `export_render.py` 出 PDF 并逐页 PNG；
3. 目视检查：斜体是否消失、公式上下标是否断、行距是否拉伸、条目编号是否从 1) 连续到 N)。

## 常见返工点

- 上下标用 Unicode 字符（`d₃₃`、`N⁻¹`）→ 目标排版环境不认，必须换 Word run。
- 从网页复制的引号变成直引号混排 → 统一为 `"…"`/`'…'`。
- 中文版把英文引文整段译掉 → 引文保留原文并括注中文，便于作者核对。
- 条目里写"我们注意到/值得指出/这告诉我们" → 全部删除，这些是替作者打工的痕迹。
- 一句 30 词以上、句内并置位置与要求 → 按 `writing-voice.md` 拆句；拆后页数增加就压重复表述，不改行距与字号。
- 用 `so / yet / carry out / to a degree that …` 撑句子 → 删连接词，改成两个陈述句。
