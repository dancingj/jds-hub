# 贡献指南

这个仓库收的是「自己做的、愿意公开的」技能。规范本体在 [`skills/jds-skill-conventions/SKILL.md`](skills/jds-skill-conventions/SKILL.md)，本文件讲落地流程。

## 一、公开 / 本地私有的分界线

发布前先判断：

| 可以公开 | 不要提交 |
|---|---|
| 通用能力、写作/排版/可视化规范、可复用脚本 | 与本机项目路径绑定的配置（桌面目录、`C:\Users\...` 等绝对路径） |
| 脱敏后的最小样例与模板 | 逐字稿原文、网页快照、内部文档、客户/公司材料 |
| 个人风格但不含私人数据的口径文档 | 账号、密钥、`_skillhub_meta.json` 等安装态元数据 |
| 明确标注来源的效果展示页 | 本地私有技能（字幕处理、内容发布流程、整理稿写法等）及其调用名 |

本地私有技能只在本地 `jds-REGISTRY.md` 里登记，标 `local-only`；公开版 [REGISTRY.md](REGISTRY.md) 不列它们的名字。

## 二、新增一个技能

1. **先查注册表**避免重名；命名一律 `jds-<主题>[-<限定词>]`，小写英文 + 连字符，目录名与 frontmatter `name` 一致。
2. 建 `skills/jds-xxx/`，至少包含：
   ```
   SKILL.md          frontmatter（name / description 触发词 / version / author: jds）+ 工作流
   CHANGELOG.md      版本号、日期、变更、回退方法
   README.md         一句话说明 + 用法 + 依赖
   references/       长规范（按需从 SKILL.md 引用）
   scripts/          可复用代码（参数化，不写死路径与品牌值）
   examples/         最小可运行样例（强烈建议）
   ```
3. `description` 要写全用户会说的大白话触发词，并说明与相邻技能的区别。
4. 数据/脚本分离：具体某一期的内容不进 `SKILL.md`，放样例或外部数据文件。
5. 单文件 HTML 类交付物必须自包含（内联 CSS/JS/SVG），无外部依赖、可离线打开。

## 三、验证（非回归红线）

- 用 `examples/` 的最小样例端到端跑一遍校验 → 构建 → 浏览器/渲染验证。
- 已有的能力不许因新改动退化；更新后用既有真实案例重跑，确认产物等价。
- `scripts/` 里的校验器能查数据契约、章节覆盖、图 key、SVG 几何与样式类；渲染验证用真实浏览器，不只看代码。

## 四、提交与 PR

- 提交信息用简短祈使句，例如 `feat(jds-podcast-atlas): 新增 XX 图式`、`docs: 补充发布分层说明`。
- 一次提交只做一件事：新增技能、升级某个技能、改文档分开。
- 升级技能时同时改：技能 `CHANGELOG.md`（含回退说明）、`REGISTRY.md` 版本号、必要时根目录 `CHANGELOG.md`。
- PR 描述里写清：改了什么、怎么验证的、回退方法。

## 五、路线图与工具包

后续计划把共享脚本抽成 `toolkit/` 与统一 CLI，见 [docs/roadmap.md](docs/roadmap.md)。新增共享代码时保持 `skills/` 下每个技能**仍可独立复制使用**，不要把技能变成必须装整个工具包才能跑。
