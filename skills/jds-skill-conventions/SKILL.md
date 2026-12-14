---
name: jds-skill-conventions
description: 用户自有 Skill 的命名、目录、版本与维护规范（jds- 前缀体系）。当用户说「新建一个 skill」「做一个我自己的技能」「按我的 skill 规范」「jds」「整理/重命名我的技能」「技能要传到 GitHub」「写 CHANGELOG / 回退说明」，或在创建、修改、迁移任何自建技能时使用。规定所有自有技能必须以 jds- 开头、必须登记到 jds-REGISTRY.md、必须带 CHANGELOG 与回退说明。与官方 skill-creator 互补：skill-creator 管创作流程，本规范管自有技能的命名与工程约定。
version: 1.1.1
author: jds
---

# jds 自有技能规范

这是用户「自己做的 skill」的统一工程约定。目标是：不管隔多久、换哪台机器、clone 到哪个 GitHub 仓库，都能一眼分清哪些技能是自有资产、版本到哪一步、改坏了怎么退回。

## 何时启用

- 创建、修改、迁移、重命名任何一个自建技能
- 用户提到 `jds`、`我的 skill 规范`、`技能命名`、`传到 GitHub`、`jds-hub 仓库`、`发布技能`、`CHANGELOG`、`回退`
- 交付新技能前做合规检查（命名、目录、注册表、版本记录、能否公开）

不适用：官方/市场安装的技能（`skill-creator`、`dbs-*`、`zhihu`、`weread-comment-notes` 等）不要改名、不要纳入注册表。

## 一、命名（硬约束）

1. **目录名与 frontmatter `name` 必须一致，且一律以 `jds-` 开头**，格式 `jds-<主题>[-<限定词>]`，全小写英文 + 连字符，不用中文、下划线、空格、大写。
   - 好：`jds-podcast-atlas`、`jds-content-cards`
   - 差：`PodcastAtlas`、`jds_播客`、`播客可视化`
2. `jds` = 用户标识（江大帅 / @深水区Deepwater），也是未来 GitHub 仓库里的命名空间；前缀之外最多 3 段，宁短勿长。
3. **先查 `~/.workbuddy/skills/jds-REGISTRY.md` 再命名**，避免重名与语义重叠；重叠时优先扩展已有技能，而不是再开一个。
4. 旧技能迁移时**不在原目录上直接改名**：先备份 → 新目录用规范名 → 同步改 `name`/`description` 里的技能自称 → 全文扫描引用（含 `MEMORY.md`、其他 skill 的交叉引用、项目脚本里的路径）→ 端到端验证 → 再从注册表划掉旧名。用户确认前不动手。

## 二、目录结构

```
jds-xxx/
├── SKILL.md          必需：YAML frontmatter + 可执行工作流
├── CHANGELOG.md      必需：版本号、日期、改了什么、回退方法
├── README.md         建议：面向 GitHub 的一句话说明 + 用法 + 依赖
├── references/       知识型文档：数据契约、写法规范、QA 清单、语法规约
├── scripts/          可执行代码：构建器、校验器、渲染验证
├── assets/           模板、静态资源（可选）
└── examples/         最小可运行样例（可选，但强烈建议）
```

约定：
- `SKILL.md` 只写**决策与流程**，长规范放 `references/`，由 SKILL.md 明确「什么时候读哪一份」；不要把上万字塞进 SKILL.md。
- 脚本必须**参数化**、不写死用户本机绝对路径与品牌值；路径通过 `--dir` / 配置文件传入（用户明确要求过：品牌配置是动态的）。
- 单文件 HTML 类交付物必须自包含（内联 CSS/JS/SVG），无外部依赖、可离线打开。

## 三、frontmatter

```yaml
---
name: jds-xxx                 # 与目录名一致
description: 做什么 + 何时触发（把用户会说的大白话触发词写全）+ 边界（区别于哪个技能）
version: 1.0.0                # 语义化版本
author: jds
---
```

`description` 是触发的唯一依据，必须包含：触发短语、输入形态、交付物、与相邻技能的区分（例：`jds-podcast-atlas` 出可视化 HTML 解读页，另一类技能出编号深度整理稿，二者不要混）。公开版不写本地私有技能名。

## 四、版本与迭代（用户强制要求）

- 每次协作若有新规则、更好骨架、风格变化、新渠道，**主动提议更新技能**，并附 **CHANGELOG + 回退说明**。
- 版本号：修 bug / 排版 → patch；新增能力或新规范 → minor；重构骨架、可能不兼容 → major。
- `CHANGELOG.md` 每条至少：`## [x.y.z] - YYYY-MM-DD` / `### 变更` / `### 回退`（写清退到哪个版本、要删哪些文件、是否影响已生成产物）。
- **非回归红线**：已跑通的能力不许拆东墙补西墙。更新后用既有样例端到端跑一遍（真实渲染/截图，不只查代码），确认老产物仍等价。
- 破坏性操作（改名、删除、批量清理）先列待确认清单，逐项执行，不默认一次跑完。

## 五、注册表

`~/.workbuddy/skills/jds-REGISTRY.md` 是唯一索引（普通 md 文件，不含 SKILL.md，不会被当成技能加载）。**每新增/升级一个 jds- 技能，必须同步更新它**：规范名、当前目录名、版本、用途、状态、来源/首次落地案例。

状态用三种：`active`（已按规范落地）、`legacy`（自建但尚未改名）、`planned`（打算做）。

## 六、公开 / 本地私有分层（v1.1.0 新增）

**不是所有自建技能都要开源。** 发布前先判定归属，并把结果写进注册表：

| 标记 | 含义 | 放哪 |
|---|---|---|
| `public` | 通用能力、可脱敏、愿意维护文档与样例 | 本地 `~/.workbuddy/skills/` + `jds-hub` 仓库的 `skills/` |
| `local-only` | 与本机项目路径、个人品牌配置、私有素材或内部流程绑定 | 只在本地技能目录与本地注册表，不上传、不在公开注册表列名 |
| `planned` | 打算做，还没落地 | 两边注册表都可列，标 planned |

- 公开仓库叫 `jds-hub`（monorepo），公开注册表是它的 `REGISTRY.md`；本地唯一索引是 `~/.workbuddy/skills/jds-REGISTRY.md`。**两个注册表都要有发布状态列**，公开版只列 `public`。
- 从 `local-only` 转 `public` 前必须：删本机绝对路径与品牌固定值 → 换脱敏最小样例 → 补 README/CHANGELOG → 端到端验证 → 再更新两个注册表。
- 用户明确点过名的本地私有技能（字幕处理、内容发布流程、整理稿写法等）保持 `local-only`，不要顺手打包进仓库。

## 七、为 GitHub 预留

用户要把自有技能维护到自己的 GitHub，后续还可能集成统一工具包。因此：
- 技能目录里**不写本机绝对路径**、账号密钥、`_skillhub_meta.json` 之类安装态元数据；必要的本机路径只出现在 `README.md` 的「本机安装位置」说明里。
- 用相对路径引用 `references/`、`scripts/`、`examples/`；公开仓库结构为 `README` + `REGISTRY.md` + `CONTRIBUTING` + `LICENSE` + `skills/` + `docs/`，路线图见仓库 `docs/roadmap.md`。
- 大体积原始素材（逐字稿、截图、样本网页）不进技能包、不进仓库，放 `examples/` 的最小样例，真实案例留在工作区。
- 后续工具包以 `toolkit/` + 统一 CLI 形式接入，但技能必须保持「单独复制就能用」，不做强依赖。

## 八、新建技能的标准动作

1. 明确触发词、输入、交付物、成功标准（不确定点先列出来跟用户确认）
2. 查注册表 → 定 `jds-` 名 → **判定 public / local-only** → 建目录骨架
3. 写 SKILL.md（流程）+ references（规范）+ scripts（可复用代码）+ examples（最小样例）
4. 用真实案例端到端跑一遍，交付前做合规检查
5. 写 CHANGELOG（含回退）、更新注册表、更新 `MEMORY.md` 里的技能引用
6. 告诉用户：新增/改了哪些文件、验证结果、回退方法
