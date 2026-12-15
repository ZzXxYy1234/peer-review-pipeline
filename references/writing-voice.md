# 审稿意见的语域与句法规则（写稿前必读，交稿前必跑）

来源有两处：指导意见对某投稿的三轮批注（"AI 写出来的话很多不是非常学术规范化的表达"、"so, yet, no XXX 之类的"、"carry out 这种"、"非常啰嗦，经常出现 to a degree that makes XXX"），以及 nature 系列技能里可直接拿来用的书面语规则。前者定"不能写什么"，后者定"应该写成什么样"。

## 一、点名禁词与禁句式（硬失败）

| 禁止 | 病根 | 改成 |
|---|---|---|
| `so` / `so that` / `yet` / `no X such that` 起手 | 口语因果链，把推论当顺承 | 断成两句；`therefore` 只在有原文支撑时用，或直接陈述 |
| `carry out` / `carries` | 中学作文动词，无信息量 | `measure` / `report` / `execute` / 具体动词 |
| `to a degree that makes … unverifiable` | 修辞性程度从句 | 直接写量：`the values are not given` |
| `the quantities that enter the tables` | 绕圈子的指代 | `Table 1 and Table 3` |
| `under-specified` | 自造复合评价词 | `not specified` |
| `in addition` / `moreover` / `furthermore` | 论文式填充连接 | 删除，直接下一句 |
| `it is worth noting` / `we note that` / `it should be emphasized` | 替作者打工的痕迹 | 删除整句 |
| `robust` / `crucial` / `pivotal` / `comprehensive` / `delve` / `leverage` | 空评价词 | 删，或换成可核验的事实 |

同时禁中文侧的对应腔调：`因此，` `总之` `值得注意` `需要指出` `综上所述` `不仅……而且`。中文意见写成短句直陈，一条一个判断。

## 二、句子与段落（nature-polishing 的量化约束）

1. **每句 ≤ 30 词**，目标区间 12–25。超过 20 词就回头查这句是不是塞了两个主命题，是就拆。
2. **一句一命题**：位置、事实、要求分开写，不靠 `while` / `whereas` / `and … and …` 把三件事焊在一句里。
3. **不用长破折号（—）**：改成逗号、括号或句号。数字区间用 en dash（`lines 184–185`）属正当用法，不在此列。
4. **冒号不作常规连接**：只有引出清单或定义时才用；`depends on this: …` 这类一律拆句。
5. **分号不串句**：两条独立判断各起一句；仅在同一括号坐标列表内用 `;` 分隔（`(Abstract, line 10; Section 7, line 489)`）。
6. **不用缩写形式**（`doesn't` / `it's`），所有格除外。
7. **英式拼写**：`labelled` / `behaviour` / `modelling`。
8. **冠词**：首次出现的可数名词单数带 `a/an`，回指用 `the`，泛指抽象名词不带冠词。
9. **数字与单位**：测量值用阿拉伯数字，数值与单位之间留空格（`5 ms`、`17.2 N`），百分比直接写 `%`。
10. **不 overclaim**：`prove` / `conclusively` / `unprecedented` / `best` / `superior` / `first` 一律换成 `show` / `suggest` / `to our knowledge`，或删。审稿人指问题时不需要形容词加重。

## 三、段落与条目结构（指导批注）

1. **Overall 段按五步行文**：问题（既有做法的缺口）→ 做法（作者用什么框架、控制律或感知回路）→ 效果与结果（作者自报的数字，回摘要与结论逐字核对）→ 一句肯定（只认设计动作，不替结果背书）→ 返修档位 + 三条以内的概括原因。第二段只给档位与概括，不重复逐条证据。
2. **不写汇总复述条**：任何把前面条目结论重新罗列一遍的条目（如 `Three deficiencies recur in comments 1) to 13)`）整条删除。总体判断只出现在 Overall 第二段，Specific 里不再设"总结条/总判断条"。
3. **条目开头不加小标题**：编号后直接进内容，不写加粗引导词、题眼短语或冒号起手的标签（`Reproducibility: …` 一类一律去掉）。
4. **具体错配归 Specific**：摘要、结论与正文数字或表格互相矛盾的具体事实问题，写进 Specific comments 编号条目；Overall 只留返修档位与概括原因，不把逐条数据冲突塞进总体段（指导批注：摘要-正文不符"这个也放在 specific comments 里面"）。

## 四、nature 系列技能怎么接进来

技能根：当前环境已安装的 `nature-*` 技能目录。审稿只用到其中两个，别整目录扫。

**nature-polishing —— 取它的句子规则，用它润色意见**

1. 读 `nature-polishing/SKILL.md` 与 `manifest.yaml`。
2. 轴值按"独立成篇的评论文字"设：`language=en`（英文版）或 `zh-to-en`（由中文稿起英文），`journal=generic`，`paper_type=research`；`section` 轴跳过（审稿意见不属于论文任一节）。
3. 需要落地的三个文件：
   - `static/core/stance.md`（不用破折号、术语一致、不为修辞牺牲论证）
   - `static/fragments/language/en.md`（句长 10–30 词、一句一命题、末句最易变长要单独查）
   - `references/style-guardrails.md`（英式拼写、冠词、单位空格、overclaim 清单）
4. 段落层：一段一个控制性判断，新材料另起一段；不用 `This suggests …` 反复起句。

**nature-reviewer —— 只用它的语域红线，不搬它的结构**

它的产物是"3 位互盲审稿人 + post-review synthesis"，带 Concern ID / Severity / Blocking / Claim pointer / Evidence pointer 字段。这套结构与 MDPI 提交表单不兼容，照搬会直接废掉 `Reviewer Comments / 1. Overall comments / 2. Specific comments / 1)–N)` 的格式。可取的只有三条：不用破折号与冒号作常规连接；severity 由论证受影响的程度决定，不由措辞强度决定；位置一律给可核对的坐标（节号、行号、表号），不写"在文章某处"。

**其余 nature 技能（writing / response / figure / citation …）与本流程无关，不加载。**

## 五、bad → good（本轮实际改动，照此对齐手感）

| 原句 | 改后 |
|---|---|
| `… are under-specified to a degree that makes the reported values unverifiable.` | `The force tests are not specified closely enough to verify the newton values.` |
| `The pooled figure therefore does not separate … , and the evidence for a variable level is that each fixed level fails on one object.`（37 词） | 拆两句：`The pooled figure therefore does not separate VAHP from Fixed-High.` + `The evidence for a variable level is that each fixed level fails on one object.` |
| `Section 5.4 notes that the two fixed-level methods use a policy trained on demonstrations in which the level changes with the object.`（31 词） | `Section 5.4 (lines 386–389) notes that the two fixed-level methods use a policy trained on demonstrations.` + `In those demonstrations the level changes with the object, rather than staying fixed.` |
| `The authors should carry out additional baselines.` | `Baselines collected and deployed at a fixed level should be added.` |
| `我们的检查因此无法确认……` | `现有证据不支撑摘要与结论的断言。` |

## 六、交稿前的固定动作

1. `python scripts/lint_review.py --docx <EN.docx> --max-words 30`：禁词、破折号、句长、Unicode 上下标、Please、重复词，任一命中即退出码 1。
2. `python scripts/audit_docx.py …`：事实串、字体、上下标 run 数、编号连续。
3. `python scripts/export_render.py …`：导 PDF 并逐页 PNG，逐页目检。
4. 页数与留白：末条整段不跨页；若末页只剩一条，先压重复表述回上一页，不动行距与字号（1.5 倍行距与 12 pt 是锁定的排版要求）。
