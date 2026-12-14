# CHANGELOG · jds-podcast-atlas

## [1.0.0] - 2026-12-14

### 变更
- 首次沉淀：把「张小珺 × 齐俊元 4 小时访谈全景解读页」的做法抽象为可复用技能。
- `SKILL.md`：触发词、三层心智（主线 / 解释 / 可视化）、S0–S7 工作流、红线，并区分「编号式整理稿 / 图文发布流程 / 文本压缩」三类相邻能力（公开版不写本地私有技能名）。
- 5 份 references：素材获取与 Digest 解析、数据契约、内容深度与术语四要素、可视化规范（七种图式 + `after` 插图机制 + 排版红线）、质量门清单。
- 4 个通用脚本：`build_atlas.py`（meta 驱动的单文件 HTML 构建器，内联 CSS/JS/SVG）、`validate_data.py`（字段/覆盖/图 key/几何自检）、`visuals_helper.py`（SVG helper）、`qa_render.py`（Playwright 端到端验证）。
- `examples/minimal/`：3 节 / 4 术语 / 4 图的最小可运行样例。
- 已用齐俊元真实案例做非回归验证：通用构建器重建出的页面与手工版内容完全一致（64 节标题+要点、19 图标题+图注与顺序、54 术语卡、6 摘要卡、4 金句、7 章导语/金句、CSS 与 JS 主体均一致），浏览器交互与移动端均通过；新构建器术语别名覆盖更全（正文标注 129 → 232 处，属增强）。
- 质量门当场生效：`validate_data.py` 的几何自检 + `qa_render.py` 的 `getBBox` 抓到旧交付里两处此前截图未覆盖的 SVG 越界（evolution 第 6 个方框整体跑出 860 画布、org 一行说明超框），已修复 `visuals.py` 并用旧链路重建交付件，两份页面现均 PASS。

### 回退
- 退到无此技能：删除 `~/.workbuddy/skills/jds-podcast-atlas/`，并从 `jds-REGISTRY.md` 与用户级 `MEMORY.md` 移除对应条目。
- 原始交付文件 `齐俊元访谈_四小时全景解读.html` 及工作区里的 `sections.json` / `terms.json` / `chapters.json` / `visuals.py` / `build.py` 均**不受影响**，可继续按旧链路 `python build.py` 重建。
- 若后续升级导致样例或真实案例构建不等价：把 `scripts/build_atlas.py` 退回本版本（git 或备份），再用 `examples/minimal` 跑一遍三项命令确认。
