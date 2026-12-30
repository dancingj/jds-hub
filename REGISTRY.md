# jds 公开技能注册表

> 本仓库只收录**公开技能**。作者另有一批本地私有工作流技能（含字幕处理、整理稿写法、内容发布流程等），
> 与本机项目路径、个人品牌配置绑定，**不纳入本仓库、不发布**；它们只在本地注册表里维护。
> 命名 / 结构 / 版本约定见 [`skills/jds-skill-conventions/SKILL.md`](skills/jds-skill-conventions/SKILL.md)。
> 许可：仓库代码与文档采用 [PolyForm Noncommercial 1.0.0](LICENSE)，允许个人及非商业使用，商业使用需取得作者授权。

状态：`active` = 可直接使用；`beta` = 可用但仍在迭代；`planned` = 计划中。

| 技能（= 目录名 = frontmatter `name`） | 版本 | 状态 | 用途 | 首次落地 |
|---|---|---|---|---|
| `jds-skill-conventions` | 1.1.1 | active | 自有技能的命名、目录、版本、CHANGELOG/回退与公开/私有分层规范 | 2026-12-14 |
| `jds-podcast-atlas` | 1.0.0 | active | 长科技播客/访谈逐字稿 → 单文件全景解读 HTML（分节主线 + 术语随文解释 + 内联 SVG 可视化） | 2026-12-14，齐俊元 4 小时访谈案例 |
| `jds-podcast-post-production` | 1.0.2 | active | 播客原始录音 → 可发布 MP3 / Shownotes / 逐字稿（Agent 语义精剪 + 脚本确定性渲染、配乐闪避、章节对齐、成片质检） | 2026-12-29，49 秒合成语音全链路回归 |
| `jds-explain` | 1.0.0 | active | 零前置讲解：一篇文章 / 一份目录 / 一个概念 → 自包含讲解 + 必要处内联 SVG 图示，可整理为单文件图文页；模型无关 | 2026-12-30，Agent 评测五章目录讲解（6 图） |

## 计划中（尚未进入仓库）

| 方向 | 说明 |
|---|---|
| `jds-toolkit`（拟） | 统一 CLI 与共享校验/构建库，把各技能脚本里的通用能力抽出来；见 [docs/roadmap.md](docs/roadmap.md) |
| 更多 `jds-` 技能 | 逐个从本地私有技能里挑选、脱敏、补文档与样例后再公开 |

## 版本约定

- 语义化版本：patch 修 bug / minor 加能力 / major 改骨架。
- 技能自身 CHANGELOG 放 `skills/<name>/CHANGELOG.md`，仓库级变更放根目录 `CHANGELOG.md`。
- 每次升级必须：更新技能 CHANGELOG（含回退说明）→ 用既有样例端到端验证非回归 → 更新本表版本号。
