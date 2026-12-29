# CHANGELOG · jds-podcast-post-production

## [1.0.2] - 2026-12-29

### 变更
- 移除双语 README 中的公开个人邮箱，商业授权联系方式改为 GitHub Issue（标题 `Commercial License Inquiry`）、GitHub [@dancingj](https://github.com/dancingj) 或 X [@bensenjiang](https://x.com/bensenjiang)。
- `SKILL.md` 版本号升至 `1.0.2`（仅联系信息与文档变更，脚本与工作流未变）。

### 回退
- 退回 1.0.1：将 `SKILL.md` 版本号降回 `1.0.1`，并回退双语 README 的 License 联系段即可。

## [1.0.1] - 2026-12-29

### 变更
- 仓库协议由 MIT 切换为 PolyForm Noncommercial 1.0.0：允许个人与非商业用途，商业使用与转售需另行取得作者授权；同步更新双语 README 的 License 说明与商用联系方式。
- `SKILL.md` 版本号升至 `1.0.1`（仅涉及许可与文档，脚本、模板与工作流未变）。

### 回退
- 退回 1.0.0：将 `SKILL.md` 版本号降回 `1.0.0`，并回退双语 README 的 License 段即可；脚本与资产无需改动。

## [1.0.0] - 2026-12-29

### 变更
- 首次公开到 `jds-hub`：把与东深协作打磨的本地播客后期 Skill（`podcast-post-production`）按 `jds-` 规范整理为独立技能目录，`SKILL.md` 的 `name` 定为 `jds-podcast-post-production`。
- 六步工作流：确认本期配置 → 预检与分析 → 制作语义剪辑清单 → 渲染人声与配乐 → 生成最终章节与文字配套 → 质检与交付；配套 `references/configuration.md`、`references/editing-standard.md`、四份模板与 `scripts/podcast_pipeline.py`（analyze / render / chapters）、`scripts/validate_release.py`。
- 发布前修复（均有端到端回归）：删除过期的 `scripts/podcast_pipeline.py.bak`；中文转写稳定输出简体（`--language zh` 自动附简体提示词，并用 OpenCC 对整篇转写做繁转简，`requirements.txt` 增加 `opencc-python-reimplemented>=0.1.7`）；`--language` 默认值改为 `auto`，新增 `--initial-prompt`；`SKILL.md` 补全依赖安装、FFmpeg 安装、模型镜像、执行目录与质检退出码说明；`pause_plan.json` 移除数值错误的 `chunks` 字段，`compress_pauses()` 清理无效变量与死代码并同步 `editing-standard.md`；`music` / `output` 读取改为带默认值的 `get` 并在缺 `music.path` 时给出可读报错；FFmpeg 缺失时错误信息附三平台安装命令（`validate_release.py` 同步）。
- 文档：双语 README（默认英文 `README.md`、中文 `README.zh-CN.md`，顶部语言互跳，含作者前言）、仓库根 MIT LICENSE 说明、技能级 `.gitignore`（忽略本地工作目录与音频产物）。
- 回归验证：49 秒合成中文录音跑通 `analyze → render`（无配乐 / 有配乐两分支）→ `validate_release.py`（两分支均通过、退出码 0）→ `chapters`；全篇转写为简体；所有文件 UTF-8 无 BOM、LF。

### 回退
- 退到无此技能：删除 `skills/jds-podcast-post-production/`，并从仓库根 `README.md` 技能清单、`REGISTRY.md` 与根 `CHANGELOG.md` 移除对应条目；该技能不依赖仓库其他部分，删除不影响 `jds-podcast-atlas`、`jds-skill-conventions`。
- 本地对照：私有开发副本仍在用户本机 `…\.user_skills\podcast-post-production`，脚本修复已同步；如需退回修复前版本，用本地副本的 Git 历史或备份恢复 `scripts/podcast_pipeline.py`、`scripts/validate_release.py`、`SKILL.md`、`references/*`、`scripts/requirements.txt` 即可，已生成的音频产物不受影响。
