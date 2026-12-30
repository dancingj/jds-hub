# jds-hub

[English](README.md) | **简体中文**

嗨，我是 Benson。这里是我创作的 Agent Skill 合集，统一以 JDS 为前缀，包含着我从播客、视频、图文创作的全部提效流程。非常高兴能够在这里和你见面。如果你觉得项目有意思，并且对你有用的话，请一定不要忘记给我点个星星。

## 这个仓库做什么

1. **给自己的技能一个统一规范**：命名、目录、版本、CHANGELOG、回退、验证，全部写在 [`skills/jds-skill-conventions`](skills/jds-skill-conventions/SKILL.md)。
2. **把跑通过的能力公开出来**：每个技能都是完整目录，可以直接复制进 `~/.workbuddy/skills/` 使用，不依赖构建系统、不依赖本仓库其他部分。
3. **为后续工具包留好接口**：从「技能集合」演进到统一的 `jds` 工具包，路线见 [docs/roadmap.md](docs/roadmap.md)。

## 技能清单

| 技能 | 版本 | 做什么 |
|---|---|---|
| [`jds-skill-conventions`](skills/jds-skill-conventions/) | 1.1.0 | 自有技能的命名 / 结构 / 版本 / 发布规范 |
| [`jds-podcast-atlas`](skills/jds-podcast-atlas/) | 1.0.0 | 长科技播客逐字稿 → 单文件「全景解读 HTML」：分节主线全覆盖 + 术语随文解释 + 内联 SVG 可视化 |
| [`jds-podcast-post-production`](skills/jds-podcast-post-production/) | 1.0.2 | 播客原始录音 → 可发布 MP3 / Shownotes / 逐字稿：Agent 语义精剪 + 脚本确定性渲染（停顿收紧、配乐闪避、章节对齐、成片质检） |
| [`jds-explain`](skills/jds-explain/) | 1.0.0 | 零前置讲解：把一篇文章、一份目录或一个概念讲成「只看这一条回答就够」的自包含内容——借用的每个比喻与术语原地补课，在结构难点处配内联 SVG 图示；模型无关，各家 Agent 通用 |

完整状态与版本记录见 [REGISTRY.md](REGISTRY.md)。

## 快速开始

技能本身零依赖、可独立使用：

```bash
# 安装单个技能（以播客全景解读为例）
cp -r skills/jds-podcast-atlas ~/.workbuddy/skills/

# 跑最小样例，验证链路
python skills/jds-podcast-atlas/scripts/validate_data.py --dir skills/jds-podcast-atlas/examples/minimal
python skills/jds-podcast-atlas/scripts/build_atlas.py --dir skills/jds-podcast-atlas/examples/minimal
```

`jds-podcast-atlas` 的构建与校验只用 Python 标准库；端到端渲染验证另需 `playwright` 与本机 Chrome/Edge。字段格式、写作口径、可视化规范、质量门都在它自己的 `references/` 里。

`jds-podcast-post-production` 安装后可直接对 Agent 说“帮我剪这期播客”；运行需 Python ≥ 3.9、FFmpeg/FFprobe 与 `scripts/requirements.txt` 依赖，说明见它的 [`README.zh-CN.md`](skills/jds-podcast-post-production/README.zh-CN.md)（英文默认显示 [`README.md`](skills/jds-podcast-post-production/README.md)）。

`jds-explain` 只用 Markdown 与内联 SVG：把目录复制进去，直接说「按这个目录给我讲讲，到底什么是 X」。完整示例见 [`docs/agent-eval/index.html`](docs/agent-eval/index.html)；`python skills/jds-explain/scripts/check_svg.py <file.html>` 可用标准库检查内联 SVG 的文字溢出。

## 效果展示

**播客全景解读。** [`docs/index.html`](docs/index.html) 是 `jds-podcast-atlas` 的真实产出示例：张小珺 × 齐俊元 4 小时访谈（272 分钟 / 64 节 / 54 术语 / 19 张内联 SVG）。

- **在线演示**：https://dancingj.github.io/jds-hub/

**到底什么是 Agent 评测。** [`docs/agent-eval/index.html`](docs/agent-eval/index.html) 是 `jds-explain` 自带的完整示例：按一份五章中文目录讲透 Agent 评测，配 6 张内联 SVG 图。

- **在线演示**：https://dancingj.github.io/jds-hub/agent-eval/
- 引号内文字与素材来源已在页脚注明。

两个页面都是单文件、无外部依赖、可离线打开，直接用浏览器打开即可。本仓库已启用 GitHub Pages（`main` 分支 + `/docs` 目录）。两页都是**解读与可视化**，不是逐字稿转载；原始逐字稿、网页快照等大体积素材不进本仓库。

## 仓库结构

```
jds-hub/
├── README.md            英文说明（GitHub 默认显示）
├── README.zh-CN.md      中文说明（本文件）
├── REGISTRY.md          公开注册表（仅收录公开技能）
├── CONTRIBUTING.md      新增/升级技能的规范与 PR 流程
├── LICENSE              PolyForm Noncommercial 1.0.0
├── CHANGELOG.md         仓库级变更记录
├── skills/              每个技能一个独立目录
│   ├── jds-skill-conventions/
│   ├── jds-podcast-atlas/
│   ├── jds-podcast-post-production/
│   └── jds-explain/
└── docs/
    ├── index.html       效果展示页（GitHub Pages 就绪）
    ├── agent-eval/      jds-explain 效果展示页（GitHub Pages 就绪）
    └── roadmap.md       工具包演进路线与开源参与方式
```

后续若要加统一 CLI / 共享工具包，会新增 `toolkit/`，并保持 `skills/` 下每个技能仍可独立复制使用。

## 参与贡献

这是一个持续维护的个人项目，欢迎提 issue、改进文档或提交新技能 PR。请先读 [CONTRIBUTING.md](CONTRIBUTING.md) 与 [docs/roadmap.md](docs/roadmap.md)。

## 许可

[PolyForm Noncommercial 1.0.0](LICENSE)：允许个人学习、研究、爱好项目及其他非商业用途；任何商业用途（包括销售、集成进付费产品或服务、转售修改版）需事先取得作者书面授权。商业授权请在 GitHub 提一个标题为 `Commercial License Inquiry` 的 Issue，或通过 GitHub [@dancingj](https://github.com/dancingj) / X [@bensenjiang](https://x.com/bensenjiang) 联系 Benson Jiang。

> 说明：本仓库自 2026-12-29 起从此前的 MIT 协议切换为 PolyForm Noncommercial 1.0.0；此前已按 MIT 发布的版本对其接收者仍然有效。
