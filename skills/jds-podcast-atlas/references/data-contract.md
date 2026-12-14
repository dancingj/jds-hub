# 数据契约（构建前读）

**核心思想：内容与排版彻底分离。** 逐字稿的理解成果全部落进 5 个纯数据文件，`build_atlas.py` 只负责渲染。这样改一处文案不用碰 CSS，换一期播客不用碰脚本，且能反复重建、做非回归对比。

工作目录里固定使用这些文件名（脚本默认）：

| 文件 | 作用 | 谁写 |
|---|---|---|
| `atlas.meta.json` | 页面文案：标题、统计、摘要卡、金句、类别、速查表、别名配置 | 通读全文后写 |
| `atlas.sections.json` | 分节主线（**全部信息量在这里**） | 逐节整理 |
| `atlas.chapters.json` | 分章元信息 + 图插入位置 | 通读全文后写 |
| `atlas.terms.json` | 术语手册 + 随文解释的数据源 | 通读全文后写 |
| `atlas.visuals.py` | `V = {key: (标题, 图注, SVG字符串)}` | 设计可视化时写 |

跑 `scripts/validate_data.py --dir <目录>` 会逐项校验下面的契约。

## atlas.sections.json

```json
[
 {"n": 1, "title": "完美主义同时表现为洁癖和照顾他人",
  "bullets": [
    "张小珺从洁癖切入，齐俊元说程度越来越严重：小时候已有强迫倾向…（含细节与场景）",
    "对朋友所说的同理心过强，他没有把温柔与赛车的激进理解成矛盾…（含他的解释）",
    "这种性格也有管理代价…（含后果）"
  ]}
]
```

- `n` 从 1 连续到 N，**顺序就是访谈的推进顺序**，不按主题重排。
- `title` 用判断式短句（说清这节得出了什么），不用「关于 XX 的讨论」这种空标题。
- `bullets` 每节 2–5 条，每条 60–150 字；一条讲一件事，机制 / 例子 / 数字 / 原话至少占一样。
- **不编造**：数字、人名、产品名、原话全部照搬逐字稿；不确定的宁可不写，不写「据推测」「我没法核实」这类旁白。

## atlas.chapters.json

```json
[{"id":"c5","n":"V","title":"创办 Today AI","en":"Starting TodayAI",
  "from":23,"to":35,
  "lead":"全场技术密度最高的一章。从…到…（80–150 字，说清本章在全场的位置与推进）",
  "quote":"能力早已出现，但人与它的关系尚未建立。",
  "quote_by":"齐俊元 · 第 30 节（产品宣言）",
  "visual":"stack",
  "after":{"23":"gui","24":"funding","31":"privacy"},
  "terms":["GUI","OS Agent","harness / 编排层"]}]
```

- `from`/`to` 必须无缝、不重叠地覆盖 1..N；`n` 用罗马数字或数字都行。
- `visual`：**章首一张图**，交代本章整体结构。
- `after`：**「讲完第 n 节之后」插图**，键是节号字符串。这是让图「穿插在合理位置」的关键，不是把所有图堆在章首。
- `terms`：本章「留意」按钮，值必须是 `terms.json` 里存在的 `t`。

## atlas.terms.json

```json
[{"t":"GUI",
  "a":["GUI","图形用户界面","图形操作界面","图形界面"],
  "c":"界面与交互",
  "p":"Graphical User Interface，图形用户界面：靠窗口、图标、按钮、菜单和鼠标指针操作电脑/手机的那套界面。",
  "d":"（120–400 字）先讲它是什么、在访谈哪一段出现，再讲嘉宾为什么这么判断、有什么容易误读的边界、和哪些其他概念相连。必须有「结合全部逐字稿」的增量，不能只抄词典。",
  "q":"早期 GUI 要精确，所以需要鼠标精准点按钮…",
  "w":"第 23 节 · 第 32 节 · 第 34 节"}]
```

- `t` 唯一，作为抽屉 / 手册卡片 / 目录锚点的 key。
- `a` 是别名表：正文里出现任一别名都会被自动标成可点击术语，并映射到 `t`。**别名要收口语说法、缩写、中英混写**（如「图形界面」「OS Agent」「北极星」）。
- `c` 必须出现在 `meta.categories` 里；分类是「读者按什么线索找」，不是学科分类。
- `q` 是逐字稿原话，`w` 写节号，便于回查。
- 除技术名词外，也要收**偏门词**（科学名词、赛车/运动术语、行业黑话、MBTI 类口语、同期产品与人名）——用户明确点名过「像 GUI 这种生僻概念要进一步解释」，边界要放宽。

## atlas.meta.json

```json
{
 "title":"四个小时，一条主线",
 "title_html":"四个小时，一条主线<br>齐俊元访谈全景解读",
 "brand":"四个小时，一条主线", "brand_small":"张小珺 × 齐俊元 · 全景解读",
 "kicker":"PODCAST 160 · 深度整理 / 2026.12.11",
 "subtitle_html":"主持人｜期数 · 时长 · 录制背景<br>覆盖范围与阅读方式",
 "stats":[["272","分钟对谈"],["7","大章"],["64","节内容"]],
 "lead":"如果只留五分钟，读这一屏：全场从什么讲起，中段拆什么，最后推到哪，再收回哪里…",
 "summaries":[["他为什么再做一次","旧软件靠加按钮服务更多人…"]],
 "quotes":[["原话","出处 / 语境"]],
 "opening_visuals":["overview","timeline"],
 "categories":[["界面与交互","人怎么跟机器打交道 —— 这一层正在被重写"]],
 "glossary_title":"名词手册",
 "glossary_en":"GLOSSARY · 遇到不懂就点",
 "search_placeholder":"搜 GUI、harness、北极星…",
 "roster_title":"同期产品与人名",
 "roster":[["Teambition / TeamVision","第一家公司，协同办公产品…"]],
 "footer":"整理基于《…》第 160 期完整中文逐字稿…<br>所有可视化为内联 SVG，无外部依赖…",
 "out":"齐俊元访谈_四小时全景解读.html",
 "extra_aliases":{"图形操作界面":"GUI"},
 "block_aliases":["参数","阶段"],
 "sidebar_note":"正文中带 <span class=\"term\" style=\"pointer-events:none\">虚线</span> 的词可以点开解释…"
}
```

- `title_html` / `subtitle_html` / `footer` / `sidebar_note` 允许内联 HTML（`<br>`、`<span>`）；其余字段一律纯文本，脚本会转义。
- `stats` 数字用真实统计（时长、章数、节数、对话轮数、要点数、术语数），不凑数。
- `summaries` 6 张左右，标题是「读者会问的问题」，说明 40–80 字；`quotes` 4 条左右，必须带出处。
- `extra_aliases` 是 `{别名: 规范术语名}`，用来补自动标注；`block_aliases` 用来屏蔽会被误标的普通词（如「参数」「阶段」）。
- `roster` 为空则不渲染速查表区块；`footer` 写清素材来源与「可离线、可检索」。
- **不要写本机绝对路径、品牌固定值**：meta 是每期都要重写的内容层。

## atlas.visuals.py

```python
from visuals_helper import _tb, _arrow, _dot, _text, _node   # 或直接内联这些小函数
V = {}
V["overview"] = ("全场主线：一句话怎么走到另一句话",
                 "整场 4 小时其实是一条因果链：…（图注 = 这张图说什么 + 怎么读）",
                 '''<svg viewBox="0 0 860 210" role="img" aria-label="…">…</svg>''')
```

- 三元组 `(标题, 图注, SVG)`；SVG 必须是 `viewBox="0 0 860 H"` 的内联字符串。
- 图模块路径可用 `--visuals` 覆盖；`scripts/visuals_helper.py` 提供绘图函数与几何自检，把 `scripts/` 加进 `sys.path` 或把函数复制进图模块均可。
- 图 key 用小写英文短名，被 `meta.opening_visuals`、`chapters.visual`、`chapters.after` 引用；未被引用的图会被校验脚本提示。

## 常见错误

| 现象 | 原因 |
|---|---|
| 构建报 `KeyError: 图 key 不存在` | chapters/meta 引用了图模块里没有的 key |
| 正文术语没有虚线 | 别名没进 `terms.a` / `extra_aliases`，或被 `block_aliases` 屏蔽 |
| 抽屉打开是空白 | `terms.t` 与别名映射的 `t` 不一致 |
| 章节少节 / 重复节 | `from`/`to` 没无缝覆盖，先看 validate 的「漏 / 重」 |
| 深浅色下某块图变白 | SVG 用了未定义的 class 或硬编码色值 |
