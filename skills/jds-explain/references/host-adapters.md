# 宿主适配：同一张图，按不同 agent 环境交付

原则：**内容只写一份（同一套 SVG 与文案），宿主层只负责换外壳。** 不依赖任何宿主私有 API；宿主没有渲染能力时就落到文件或文字。

| 宿主类型 | 典型环境 | 交付方式 |
|---|---|---|
| A. HTML renderer 块 | 豆包工作等支持对话内嵌 HTML 渲染的宿主 | 每个图一个 `html type="renderer"` 围栏块，嵌在正文段落之间 |
| B. 通用代码 agent | Codex、WorkBuddy、Claude Code、Cursor 等 | 图写成独立单文件 HTML（或整篇单文件图文页），正文标文件名 |
| C. 纯文本终端 | 只能输出文字的 CLI / API | 每图压成一行文字结构，并说明图已省略 |
| D. 发布为图文页 | 需要分享的单文件网页 | 全文一份自包含 HTML：目录 + 正文 + 图 + 来源页脚 |

## A. 豆包 / HTML renderer 块

- 每个 HTML renderer 块：起始行逐字为「三个反引号 + `html` + 一个空格 + `type="renderer"`」，结束行单独「三个反引号」，两者各占一行。HTML 完整置于其间。
- **首块**（整篇回答的第一个 renderer 块）以 `<html style="margin:0;padding:0;">` 开始，依次写：
  1. `<meta charset="utf-8">`
  2. `<meta name="viewport" content="width=device-width, initial-scale=1">`
  3. 一个非空 HTML 文档级 `<title>`
  4. 透明根 `<div style="max-width:860px;margin:6px 0;">…</div>`
- **后续块**：`<html style="margin:0;padding:0;"><div style="max-width:860px;margin:6px 0;">…</div></html>`；不重复 charset、viewport、title。
- 不写 `<!DOCTYPE>`、`<head>`、`<body>`、`<script>`；CSS 内联；单块只放一张图。
- 首个 renderer 块在整篇回答里只能出现一次 meta/title；多个图就按顺序一图一块，中间夹正文。
- 正文先用一句话引出，再放块；块后继续正文。

示意（外层用四个反引号包住，实际输出时改成三个）：

````text
```html type="renderer"
<html style="margin:0;padding:0;">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>图 1：模型评测与 Agent 评测对照</title>
<div style="max-width:860px;margin:6px 0;">
  <svg viewBox="0 0 720 430" role="img" aria-label="模型评测与 Agent 评测对照" style="width:100%;height:auto;display:block;">…</svg>
</div>
</html>
```
````

## B. 通用代码 agent（Codex / WorkBuddy / Claude Code …）

- 默认把图落成文件，正文里给相对路径；不要假设对话窗口能渲染 HTML。
- 推荐布局：

```text
explain-assets/
  fig-01-diff.html      单张图，独立可开
  fig-02-structure.html
  ...
article.html            可选：整篇图文单文件
```

- 每个 `fig-*.html` 都是完整文档：`<!DOCTYPE html>` + `<html lang="zh-CN">` + `<meta charset="utf-8">` + viewport + title + 内联样式 + SVG；`body` 背景透明或纸白，居中 `max-width:860px`。
- 正文写法：`先看一张图（fig-01-diff.html）：` 后接文件名；如果宿主支持 Markdown 图片或可点击文件，就直接给相对链接。
- 如果宿主能接收「直接输出 HTML 代码」且用户明确要贴到网页里，再贴单文件代码；否则给文件更稳。
- 一次任务只维护一份 SVG 源：图和整篇页面复用同一段 `<svg>`。

## C. 纯文本终端

- 每张图压成一行结构，保留方向与分组，例如：
  `[用户需求] → [Harness：循环/Prompt/工具/Skill/状态/验证] ⇄ [大模型] → [交付]`
- 声明「图已省略」，别假装能显示。
- 图的结论写进文字里；不要让读者猜图长什么样。

## D. 发布为图文页（单文件 HTML）

- 使用语义化标签：`<header>`、`<nav>` 目录、`<main>`、`<section>`、`<figure><svg>…</svg><figcaption>`、`<footer>`。
- 图沿用同一套 720 画布与色板；正文容器宽度 760–820px；窄屏（390px）与桌面（1440px）都不横向溢出。
- 左侧目录可在宽屏 `position: sticky`，窄屏折叠进页首；不依赖 JS 也能读。
- 页脚写清：原文/素材来源与链接、「本页为解读与可视化，非原文转载」、许可证与作者联系方式。
- 交付前：用浏览器打开检查、手机宽度检查、`check_svg.py` 通过、无外部资源请求。

## 通用红线

- 不改图的数据与文字：同一张图在所有宿主里内容一致。
- 不为某个宿主写死私有类名或 JSON 字段。
- 输出前确认宿主属于哪类：不确定就选 B 或 C，保证读者总能看到内容。
