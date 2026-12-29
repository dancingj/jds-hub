# 路线图：从技能集合到 jds 工具包

目标不是「把一堆 SKILL.md 堆在一起」，而是让这套自有能力能被**安装、验证、复用、协作**，最后长成一个工具包。分四个阶段推进，每阶段都可独立交付，不要求一次做完。

## Phase 1 · 技能仓库（当前，v0.1.0）

- [x] 统一 `jds-` 命名与目录规范
- [x] 单一 monorepo + 公开注册表 + 贡献指南 + PolyForm Noncommercial 1.0.0 许可
- [x] 首批两个技能（规范 + 播客全景解读）
- [x] 效果展示页 `docs/index.html`（GitHub Pages 就绪）
- [ ] 在 GitHub 创建仓库并推送、开启 Pages
- [ ] 补 Issue / PR 模板与 Discussions 分类

## Phase 2 · 统一 CLI（`jds` 命令）

把「复制目录、跑校验、跑构建」这些重复动作收进一个入口，命令草案：

```
jds list                      列出仓库内技能及版本/状态
jds install <name>            安装到 ~/.workbuddy/skills/（可指定目标目录）
jds validate <name>           跑技能自带的数据/几何校验
jds build <name> --dir <dir>  调用技能构建脚本
jds new <name>                按规范生成技能骨架 + CHANGELOG + 注册表条目
```

约束：CLI 只做编排，不重写技能内部逻辑；零必需第三方依赖（标准库优先），不装 CLI 也能手动用技能。

## Phase 3 · 共享工具包（`toolkit/`）

当三个以上技能出现重复代码时再抽，避免过早抽象：

- `toolkit/validation/`：数据契约校验、SVG 几何自检、frontmatter 合规检查
- `toolkit/rendering/`：单文件 HTML 的通用 CSS/JS/主题、SVG 绘图助手
- `toolkit/templates/`：技能骨架、CHANGELOG/回退模板、最小样例模板

**硬约束**：`skills/` 下每个技能仍要能独立复制使用。共享代码以「可选加速」存在，不允许出现「不装工具包技能就跑不了」的强依赖；必要时把共享文件随技能一起复制一份。

## Phase 4 · 社区与持续发布

- 每个技能独立 tag（如 `jds-podcast-atlas-v1.1.0`）与 Release Notes，仓库级 CHANGELOG 记跨技能变更。
- 用 Discussions 收集「希望下一个 jds 技能做什么」，用 `good first issue` 标出文档/样例类小任务。
- 对外贡献路径：改进文档 → 补最小样例 → 报渲染/兼容性问题 → 提交新技能 PR（按 [CONTRIBUTING.md](../CONTRIBUTING.md)）。
- 展示页逐步扩展成作品集：每公开一个技能，补一页真实产出示例（注明素材来源与版权边界）。

## 设计原则

1. **monorepo 优先**：一个仓库管规范、注册表、技能、展示与路线图，避免版本漂移。
2. **技能可独立使用**：目录自包含，不依赖仓库根目录、不依赖本机绝对路径。
3. **公开/私有分层**：本地私有技能（字幕处理、内容发布流程等）永远留在本地注册表，`local-only` 不发布。
4. **非回归**：每次升级带 CHANGELOG + 回退说明，用既有样例与真实案例端到端验证。
5. **素材最小化**：逐字稿原文、网页快照、截图等不进仓库，只留脱敏后的最小样例与已注明来源的展示页。
