# CHANGELOG · jds-skill-conventions

## [1.1.1] - 2026-12-14

### 变更
- 公开仓库由 `jds-skills` 更名为 `jds-hub`（`jds-` 前缀 + 具体名字，不再用「技能集合」泛称当仓库名）；
  SKILL.md 中「公开仓库叫 …」、触发词 `jds-hub 仓库`、`public` 落地位置同步更新；本文历史条目里的仓库名也按当前名统一。
- 仅文案与触发词修正，不改变命名规则、目录结构、发布分层或任何脚本能力。

### 回退
- 退到 1.1.0：把 SKILL.md 与本文里的 `jds-hub` 改回 `jds-skills`，frontmatter `version` 改回 `1.1.0`；
  不影响技能加载、注册表数据、脚本与已生成的 HTML。

## [1.1.0] - 2026-12-14

### 变更
- 新增「六、公开 / 本地私有分层」：`public` / `local-only` / `planned` 三类标记、两个注册表的分工、`local-only` 转 `public` 的脱敏与验证流程；明确用户点名的字幕处理等本地私有技能不上传 GitHub。
- 「为 GitHub 预留」补齐公开仓库 `jds-hub` 的目录约定与 `toolkit/` 演进边界；新建技能流程加入发布状态判定。
- 触发词补充 `jds-hub 仓库` / `发布技能`，合规检查加入「能否公开」。

### 回退
- 退到 1.0.0：删除 SKILL.md 的「六、公开 / 本地私有分层」整节、把「七、为 GitHub 预留」改回「六」并去掉 `jds-hub` / `toolkit/` 两段、「八、新建技能」改回「七」并去掉第 2 步的发布状态判定，frontmatter `version` 改回 `1.0.0`。
- 不影响任何技能加载、注册表数据或已生成的 HTML；`local-only` 标记只是文档约定，不改动本地技能目录。

## [1.0.0] - 2026-12-14

### 变更
- 首次建立用户自有技能的 `jds-` 命名与工程规范：命名硬约束、目录结构、frontmatter、版本与回退、注册表、GitHub 预留。
- 新建 `jds-REGISTRY.md` 作为唯一索引，登记已有自建技能与待迁移清单。
- 在用户级 `MEMORY.md` 写入跨项目强制规则：以后自建技能一律 `jds-` 前缀。

### 回退
- 退到无规范状态：删除 `~/.workbuddy/skills/jds-skill-conventions/`、删除 `~/.workbuddy/skills/jds-REGISTRY.md`、移除用户级 `MEMORY.md` 中「自有技能命名规范」一节。
- 不影响任何已安装技能的加载与功能，也不影响已生成的 HTML 交付文件。
