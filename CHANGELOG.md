# CHANGELOG · jds-hub 仓库

## [0.3.0] - 2026-12-30

### 变更
- 新增 `jds-explain` v1.0.0：零前置讲解 Skill（模型无关，豆包 / Codex / WorkBuddy / Claude Code 等均可使用）。`SKILL.md` + 4 份 references（自包含规则、配图触发、SVG 规范、宿主适配）+ `assets/svg-starter.html` + `scripts/check_svg.py`（标准库 SVG 文字溢出检查）+ 双语 README + CHANGELOG。
- 新增展示页 `docs/agent-eval/index.html`（`jds-explain` 的完整成片）：《到底什么是评测 · Agent 评测五讲》，按五章目录展开，6 张内联 SVG，单文件离线可开；在线地址 https://dancingj.github.io/jds-hub/agent-eval/ 。
- 更新根 `README.md` / `README.zh-CN.md`：技能清单加入 `jds-explain` 1.0.0，快速开始补一句用法，效果展示加入 Agent 评测示例页，仓库结构补上 `jds-explain/` 与 `docs/agent-eval/`。
- 更新公开 `REGISTRY.md`：新增 `jds-explain` 1.0.0 行。

### 回退
- 删除 `skills/jds-explain/` 与 `docs/agent-eval/`，并把根 `README.md`、`README.zh-CN.md`、`REGISTRY.md`、本文件回退到 0.2.2 提交即可；不影响其他技能与展示页。

## [0.2.2] - 2026-12-29

### 变更
- 从 `LICENSE`、双语 README 与 `jds-podcast-post-production` 双语 README 中移除公开邮箱，降低被爬虫抓取与垃圾邮件骚扰的风险。
- 商业授权联系方式改为 GitHub Issue（标题 `Commercial License Inquiry`）、GitHub [@dancingj](https://github.com/dancingj) 或 X [@bensenjiang](https://x.com/bensenjiang)。
- `jds-podcast-post-production` 升级到 v1.0.2（仅联系信息与文档变更）。

### 回退
- 将上述文件的联系方式段回退到 0.2.1 即可；不建议恢复公开个人邮箱。

## [0.2.1] - 2026-12-29

### 变更
- 仓库根 README 改为双语：默认英文 `README.md`，新增中文 `README.zh-CN.md`，两版顶部互相切换；顶部作者前言改为新的欢迎语，并删除原「jds 作者标识 / 本地私有技能不在本仓库」的说明。
- 仓库许可证由 MIT 切换为 PolyForm Noncommercial 1.0.0：允许个人与非商业用途，商业使用与转售需另行取得作者授权（联系方式见 `LICENSE`）；同步更新双语 README 与 `docs/roadmap.md` 的许可说明。
- `jds-podcast-post-production` 升级到 v1.0.1：双语 README 的 License 段与技能 CHANGELOG 同步为 PolyForm Noncommercial 1.0.0，`SKILL.md` 版本号升至 `1.0.1`。
- 同步更新 `REGISTRY.md` 中 `jds-podcast-post-production` 的版本号。

### 回退
- 将 `LICENSE`、双语根 README、`docs/roadmap.md` 与技能 README / CHANGELOG / `SKILL.md` 回退到上一提交即可恢复 MIT 说明；注意已公开发布的 MIT 版本无法撤销。

## [0.2.0] - 2026-12-29

### 变更
- 新增 `jds-podcast-post-production` v1.0.0：播客录音后期 Skill（六步工作流：配置确认 → analyze → semantic_cuts → render → chapters → validate；含配乐闪避、双语 README 与作者前言、CHANGELOG）。
- 技能目录：`skills/jds-podcast-post-production/`（SKILL.md + CHANGELOG + 双语 README + references / assets / scripts）。
- 同步更新根 README 技能清单与仓库结构、公开 REGISTRY 版本表。

### 回退
- 删除 `skills/jds-podcast-post-production/`，并撤回根 `README.md`、`REGISTRY.md`、本文件里对应条目即可；不影响 `jds-podcast-atlas`、`jds-skill-conventions`。

## [0.1.1] - 2026-12-14

### 变更
- 仓库由 `jds-skills` 更名为 `jds-hub`：所有 `jds-` 系列技能统一在此 monorepo 维护，
  仓库名遵循 `jds-<具体名字>`，技能目录仍各自为 `jds-xxx`（`jds-podcast-atlas`、`jds-skill-conventions`）。
- 同步更新 README（标题、在线演示地址、结构示意）、公开 REGISTRY 版本号、
  `jds-skill-conventions` 的仓库名引用与版本（1.1.1）、本地 `jds-REGISTRY.md` 与发布脚本。
- GitHub Pages 地址随仓库名更新为 https://dancingj.github.io/jds-hub/ 。

### 回退
- 在仓库 Settings 把名字改回 `jds-skills`，并把上述文件中的 `jds-hub` 改回 `jds-skills`；
  Pages 地址会随仓库名自动更新，技能目录与内容不受影响。

## [0.1.0] - 2026-12-14

### 变更
- 建立 `jds-hub` 单仓库（monorepo）作为 jds 系列技能的公开主页与唯一发布源。
- 收录 `jds-skill-conventions` v1.1.0（含公开/本地私有分层与发布流程）与 `jds-podcast-atlas` v1.0.0（完整 references / scripts / examples）。
- 新增 README、公开 REGISTRY、CONTRIBUTING、MIT LICENSE、.gitignore、docs/index.html 效果展示页与 docs/roadmap.md 工具包路线图。
- 明确分层：本地私有技能只登记在本地注册表，标 `local-only`，不上传、不在公开注册表列名；公开版文档不出现私有技能名。
- 首次公开发布至 `dancingj/jds-hub`，启用 GitHub Pages 在线演示（`main` + `/docs`）。

### 回退
- 退回空仓库：删除除 `.git` 外的全部文件；技能本体仍在本地 `~/.workbuddy/skills/` 与工作区 `atlas_案例_齐俊元160/`，不受影响。
- 展示页可单独删除 `docs/index.html`，不影响任何技能。
