# 素材获取与通读（开工时读）

## 一、先确认素材，别急着动手

按优先级找：
1. 用户给的本地文件（`.md` / `.txt` / `.srt` / `.docx` 转出的文本），先 `ls` / 搜索文件名关键词（主持人名、嘉宾名、节目名、「逐字稿」「访谈」）。
2. 用户提到的期数 / 链接 → 抓播客页。
3. 都没有 → 先问用户要，或按节目名 + 嘉宾名 + 期数检索。

**注意区分同名嘉宾的不同场次**。本次用户说「小珺 × 齐俊元、四小时、分节」，本地只有另一场极客公园对谈（4 节、约 1 小时），不能拿它凑数；最后按第 160 期找到 272 分钟全场逐字稿。

把不确定点先列出来跟用户确认：哪一期、时长、是否含补访、有没有结构化分节、要做多深。

## 二、拿完整逐字稿 + 分节结构

一次成功的路径（bidclub.ai 类型的播客页）：
- 页面里通常有 `Full transcript` 下载入口，形如
  `https://<站点>/dl/<期数 slug>/transcript.md?lang=ZH`，用 `curl -sL --max-time 120 ... -o 逐字稿原文.md`。
- 同页往往还有**结构化 Digest**：按 `id="s1"`…`id="sN"` 分节，每节一个 `<h3>` 标题 + 若干 `<li>` 要点。解析方法：

```python
import re, html, json
s = open('bidclub_raw.html', encoding='utf-8').read()
start, end = s.find('id="s1"'), s.find('Full transcript', start)
parts = re.split(r'id="s(\d+)"', s[start:end])
secs = []
for i in range(1, len(parts), 2):
    body = parts[i+1]
    mt = re.search(r'>([^<>]{5,200})</h3>', body)
    title = html.unescape(mt.group(1)).strip() if mt else ''
    bullets = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip()
               for x in re.findall(r'<li[^>]*>(.*?)</li>', body, re.S)]
    secs.append({'n': int(parts[i]), 'title': re.sub(r'^\d+\.\s*', '', title), 'bullets': bullets})
json.dump(secs, open('atlas.sections.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
```

- **结构化摘要不是替代品，是骨架**：必须再拿完整逐字稿通读，用它校对节顺序、补机制/例子/数字/原话，并给术语解释找跨章节依据。
- 若站点没有 Digest：用逐字稿自带的 `###` 大章 / 说话人块切章，再按话题转折手动分节，节号连续即可。

## 三、通读方法（4 小时稿约 5–6 万字）

1. 先摸结构：行数、说话人块数、`###` 大章标题、时间戳格式、最长行。
2. 按 700–800 行一段通读全文，边读边记：章的边界、可引原话、数字、被反复提到的概念、需要解释的偏门词。
3. 术语频次扫描（决定哪些词值得收进手册）：

```python
import re
txt = open('逐字稿原文.md', encoding='utf-8').read()
for t in ['GUI', 'harness', 'MCP', 'CLI', '后训练', '泛化', '北极星', '留存', 'AGI', ...]:
    n = len(re.findall(re.escape(t), txt))
    if n: print(t, n)
```

4. 把逐字稿的大章与 Digest 的节号对齐，写出 `chapters.json` 的 `from`/`to`，再核对所有节都被覆盖。

## 四、来源与版权边界

- 逐字稿、Digest 只作为**理解与整理**的输入；页面里输出的是解读、结构与可视化，不是逐字稿全文转载。
- `footer` 写清素材来源与规模；引号内文字均出自逐字稿或嘉宾公开宣言。
- 原始大文件（网页快照、逐字稿、截图）留在工作区，不进技能包、不进未来的 GitHub 仓库。
