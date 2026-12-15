# 自备论文库格式示例（可选）

一行一条题录，`- ` 开头，条目长度 > 40 字符才会被 `group_citations.py` 计入候选。主题检索靠关键词命中，所以题录里保留足够的关键词。

- Author, A.; Author, B.; Author, C. Article title describing the method and the material system. Journal Name 2024, 12(3), 101-115.
- Author, D.; Author, E. Second article title with different keywords such as sensor fusion or path planning. Journal Name 2023, 9(1), 55-70.

## 使用

```bash
python scripts/group_citations.py --topic "material system sensor fusion" --db group_publications.md --top 3
```

## 插入口径

- 只在有自然落点处插一条，句式 `For reference: 题录`，并写 "optional, for reference only"。
- 插入前确认该作者/该文献未出现在稿件参考文献表。
- 一轮最多 1–3 条；返修轮不重复插入已被采纳的。
- 没有任何命中就不要硬塞，直接跳过。
