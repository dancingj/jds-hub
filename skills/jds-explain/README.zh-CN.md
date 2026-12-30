# JDS・零前置讲解（jds-explain）

[English](README.md) | **简体中文**

> Hi，我是 Benson。只要一段话默认我已经懂了，我就很容易迷路。这个 Skill 是我希望被讲明白的方式：从零开始，遇到的每个比喻、每个术语都在原地讲清楚，只有文字真的不够用了才画一张图。希望你下一次心里冒出「等等，这到底什么意思」的时候，能轻松一点。

一个给 AI Agent 用的「零前置讲解」技能：把一篇文章、一份目录或一个概念，变成一条自包含的回答——借来的每个比喻、术语、产品都当场补课，结构难点处配一张内联 SVG 图。

模型无关：只要求你的 agent 能写中文 Markdown 和内联 SVG / HTML。豆包工作、Codex、WorkBuddy、Claude Code，任何能读 `SKILL.md` 的环境都能用。

适用场景：用户说「按这个目录讲讲」「到底什么是 X」「帮我读懂这篇，别默认我懂」「只看你的回答就能了解整个事情」「适当配点 SVG」。不适用于一句话名词解释、精确数据图表、纯代码任务。

## 它能做什么

很多「什么是 X」的回答会留下两处缺口：一是直接借用比喻和产品名，默认读者都认识；二是描述了一大堆相互关系，光看文字很难在脑中搭起来。这个 Skill 专门补这两处。

- **零前置铁律**：术语、产品、公司、人名、基准名、缩写，第一处出现都配一句人话解释——它是什么、怎么运转、在本题里起什么作用。
- **比喻四步拆解**：原物是什么 → 它怎么运转、为什么会有这个现象 → 对应到本题哪一点 → 作者借此得出什么结论。只写「就像 ComfyUI 生图一样」却没讲 ComfyUI 是什么，算没讲完。
- **三级标题骨架**：材料自带目录就照目录走；没有就用 一、 → 1.1 → 加粗小标。每章有收束，结尾固定回答「到底什么是 X」。
- **该有图处才有图**：左右对照、层层包含、正误顺序、外壳包裹、传播失真、流程循环；一图一义，紧跟解释它的段落，图前必有正文引出句。

## 什么时候配图

只有当读者需要在脑中同时摆放 3 个及以上对象的相对位置、方向、层级或先后时，才动笔画图。

| 文字在讲什么 | 图型 | 示例文档里的对应图 |
|---|---|---|
| 两个东西整面对照（对象 / 问题 / 风险） | 双栏对照卡 | 模型评测 vs Agent 评测 |
| 一层层包含 | 层级 / 嵌套卡 | 评测集 → 题目 → 评分器 → 断言 |
| 正确顺序 vs 常见错误 | 正误双泳道 | 先定指标再出题 vs 一上来想题 |
| 外壳包着核心 | 分层 / 围合图 | Harness 包着模型 |
| 信息被转述后失真 | 链路箭头图 | Benchmark → 截取传播 → 斩杀线 |
| 多步流程或闭环 | 步骤条 / 闭环图 | 定指标 → 出题 → 观测 → 校准 |

单点定义、普通列表、精确数值图表、纯装饰都不配图。短回答 0–1 张，常规讲解 2–4 张，长文或整篇文章 3–6 张。

## 工作流程

1. **读题、拿原文**：还原材料结构与原意；需要时检索核对；记下来源 URL。
2. **列前置知识清单**：草稿会借用的每个术语、产品、人名、缩写、比喻原物，各写一行「它是什么」。
3. **写三级骨架**：每章结论先行，章末一句收束，最后一章「回到你的问题」。
4. **扫画点**：逐段检查对照 / 层级 / 顺序 / 包裹 / 失真链 / 循环，只留最值得画的。
5. **按宿主渲染**：豆包工作用 HTML renderer 块；Codex、WorkBuddy、Claude Code 等写成独立零依赖 HTML 文件；纯文本终端压成一行文字结构。
6. **自检并交付**：过质检清单、跑 SVG 溢出检查脚本；引用紧跟被支持的句子。

## 宿主适配

| 宿主 | 交付方式 |
|---|---|
| 豆包工作等支持 HTML renderer 块的宿主 | 每张图一个 `html type="renderer"` 围栏块，夹在正文段落之间；首块写 charset / viewport / title，后续块不重复 |
| Codex、WorkBuddy、Claude Code、Cursor | 每张图存为独立 HTML 文件（或整篇合并为一份单文件图文页），正文标出文件名 |
| 纯文本 CLI / API | 每张图压成一行文字结构，例如 `A → B → C`，并说明图已省略 |
| 可分享的图文页 | 一份自包含 HTML：目录、正文、图、来源页脚，离线可开 |

细节与精确格式见 `references/host-adapters.md`。

## 文件说明

| 文件 | 用途 |
|---|---|
| `SKILL.md` | 定位、四条铁律、六步工作流、交付前质检 |
| `references/self-contained-rules.md` | 补课模板、比喻四步拆解法、结构模板、禁用句式、引用规范 |
| `references/visual-triggers.md` | 何时配图、六种结构、图型选型、数量与落点 |
| `references/svg-craft.md` | 720 网格、暖纸色板、字号、箭头 marker、防文字溢出 |
| `references/host-adapters.md` | 豆包 renderer / 通用代码 agent / 纯文本 / 图文发布页的输出格式 |
| `assets/svg-starter.html` | 可复制的 SVG 图示骨架 |
| `scripts/check_svg.py` | 标准库检查脚本：文字出画布、超出盒子、重复 id、缺 aria |

## 质量门

```bash
python scripts/check_svg.py ../../docs/agent-eval/index.html
# PASS  docs/agent-eval/index.html: 6 svg, 81 text, 0 error, 0 warning
```

`check_svg.py` 按中文 / 拉丁字符估算文字宽度，为每条 `<text>` 找到最小的外围 `<rect>`，报告任何会溢出盒子或画布的文字；不依赖第三方库。

## 效果展示

[`docs/agent-eval/index.html`](../../docs/agent-eval/index.html)（仓库内展示页）按一份关于 Agent 评测的五章目录，整理成一篇带 6 张 SVG 图的单页图文：

- 在线页面：https://dancingj.github.io/jds-hub/agent-eval/
- 本地打开即可：单文件、零外部请求、可离线。
- 内容来源：「葬AI」凯一《Agent 评测半年复盘》（Founder Park 授权转载），并参考了美团技术团队的一篇评测文章；引文与来源链接见页面页脚。

## 快速开始

1. 把本目录复制进你 agent 的技能目录，例如 `~/.workbuddy/skills/jds-explain`、`~/.codex/skills/jds-explain`、`~/.claude/skills/jds-explain`，或豆包工作的 `workspace/.user_skills/jds-explain`。
2. 也可以把 `SKILL.md` 和 `references/` 直接交给任何能写 Markdown 与内联 SVG 的 agent。
3. 然后说：「按这个目录给我讲讲，到底什么是 X」「帮我读懂这篇文章，别默认我懂」「只看你的回答就能了解整个事情，适当配点 SVG」。

## 什么时候不用它

- 一句话名词解释、快速事实、翻译、纯代码任务。
- 交付物是独立的交互式图解网页 → `jds-podcast-atlas` 或专门的可视化技能。
- 精确数值图表 → 用图表库。
- 装饰插画、写实场景 → 用图像工具。

## 边界

- 技能提高下限并给出检查清单，无法保证事实绝对准确；公开发布前请核对数字、引文与出处。
- 图是示意结构，不承担数据图功能；涉及示意会在文中标明。
- 指令正文用中文书写，description 里的触发语覆盖中英文。

## 许可

[PolyForm Noncommercial 1.0.0](../../LICENSE)：允许个人学习、研究、爱好项目及其他非商业用途；任何商业用途需事先取得作者书面授权。商业授权请在 GitHub 提一个标题为 `Commercial License Inquiry` 的 Issue，或通过 GitHub [@dancingj](https://github.com/dancingj) / X [@bensenjiang](https://x.com/bensenjiang) 联系 Benson Jiang。
