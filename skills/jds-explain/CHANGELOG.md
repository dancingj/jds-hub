# CHANGELOG · jds-explain

## [1.0.0] - 2026-12-30

### 变更

- 首次发布 `jds-explain`：零前置讲解 Skill（模型无关，豆包 / Codex / WorkBuddy / Claude Code 等均可使用）。
- `SKILL.md`：定位、四条铁律（没补课的词不许出场 / 比喻拆到底 / 一图一义且由正文引出 / 事实有出处）、六步工作流、交付前质检、文件导航。
- `references/self-contained-rules.md`：补课对象与模板、比喻四步拆解法、三级标题结构模板、语言与禁用句式、引用规范。
- `references/visual-triggers.md`：一条判据、六种该配图的结构与图型、不该配图的情形、数量与落点、画点扫描法。
- `references/svg-craft.md`：720 单列网格、暖纸色板、字号与节奏、文字防溢出公式、箭头 marker、常用图型坐标速记。
- `references/host-adapters.md`：豆包 HTML renderer 块格式、通用代码 agent 文件交付、纯文本退化、单文件图文页规范。
- `assets/svg-starter.html`：可复制的三步链路骨架（含 renderer 首块要求的 meta 与 title）。
- `scripts/check_svg.py`：仅用标准库的 SVG 文字溢出检查脚本（viewBox 越界、rect 溢出、重复 id、缺 aria 警告）。
- 配套展示页（仓库级）`docs/agent-eval/index.html`：完整成片《到底什么是评测》——按五章目录展开，6 张内联 SVG，单文件可离线打开，同时作为 GitHub Pages 页面（https://dancingj.github.io/jds-hub/agent-eval/ ）。
- 双语 README（`README.md` 英文默认 / `README.zh-CN.md` 中文，顶部互链）。

### 验证

- `python scripts/check_svg.py ../../docs/agent-eval/index.html` → `6 svg, 81 text, 0 error, 0 warning`。
- `python scripts/check_svg.py assets/svg-starter.html` → `1 svg, 6 text, 0 error, 0 warning`。
- 用 Chrome headless 渲染 `docs/agent-eval/index.html` 截图，人工核对首屏、目录、正文与图块排版（截图仅本地验收，不入库）。
- 在豆包工作会话里用本技能同一套规则产出《到底什么是评测》原回答（6 张 renderer 图全部正常渲染）。

### 回退

- 删除 `skills/jds-explain/` 整个目录，删除 `docs/agent-eval/`，并撤回根 `README.md`、`README.zh-CN.md`、`REGISTRY.md`、`CHANGELOG.md` 中对应条目即可；不影响其他技能。
