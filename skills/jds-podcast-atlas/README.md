# jds-podcast-atlas

把 1–4 小时的科技播客 / 深度访谈逐字稿，做成**单文件、可离线打开的「全景解读 HTML」**：逐节主线全覆盖 + 生僻概念随文解释 + 内联 SVG 把思考结构画在刚讲完的位置。

用户自有技能，遵循 [`jds-skill-conventions`](../jds-skill-conventions/SKILL.md) 与 [`jds-REGISTRY.md`](../jds-REGISTRY.md)。

## 快速开始

```bash
# 1) 在工作区准备 5 个数据文件（格式见 references/data-contract.md）
#    atlas.meta.json / atlas.sections.json / atlas.chapters.json
#    atlas.terms.json / atlas.visuals.py
# 2) 校验 → 构建 → 浏览器验证
python scripts/validate_data.py --dir <工作目录>
python scripts/build_atlas.py --dir <工作目录>
python scripts/qa_render.py <工作目录/输出.html> --shots <临时截图目录>
```

最小可运行样例（3 节 / 4 术语 / 4 张图，全部为占位内容）：

```bash
python scripts/validate_data.py --dir examples/minimal
python scripts/build_atlas.py --dir examples/minimal
python scripts/qa_render.py examples/minimal/样例_全景解读.html
```

## 目录

| 路径 | 内容 |
|---|---|
| `SKILL.md` | 触发条件、核心心智、S0–S7 工作流、红线 |
| `references/source-guide.md` | 素材获取、Digest 解析、通读方法 |
| `references/data-contract.md` | 5 个输入文件的字段契约与常见错误 |
| `references/writing-rules.md` | 内容深度口径、术语四要素、首屏写法 |
| `references/visual-rules.md` | 七种图式、插图位置规则、SVG 硬约束、踩过的坑 |
| `references/qa-checklist.md` | 质量门、人工看图、非回归 |
| `scripts/build_atlas.py` | 通用构建器（内联 CSS/JS/SVG，输出单文件 HTML） |
| `scripts/validate_data.py` | 数据契约校验 + 图几何/样式自检 |
| `scripts/visuals_helper.py` | SVG 绘图助手与 `check_svg` |
| `scripts/qa_render.py` | Playwright 端到端渲染与交互验证 |
| `examples/minimal/` | 最小可运行样例 |

## 依赖

- Python 3.8+，构建与校验只用标准库。
- 渲染验证需 `playwright` + 本机 Chrome/Edge（可用 `--chrome` 指定）；没有 playwright 时按 `scripts/qa_render.py` 文件头用 Chrome headless 截图人工核验。
- 生成的 HTML **零外部依赖**：内联 CSS / JS / SVG，可离线、可全文检索。

## 设计要点

- **内容与排版分离**：所有文案在数据文件里，脚本通用、不写死任何一期的内容或本机路径。
- **图插在讲完之后**：`chapters[].after = {"节号": "图key"}` 是让可视化「穿插合理」的关键机制。
- **术语解释回到访谈语境**：一句话白话 + 结合全部逐字稿的深挖 + 原话 + 出处节号。
- **不编造**：数字、原话、产品名一律可回逐字稿核对。

首次落地案例：2026-12-14 张小珺 × 齐俊元 4 小时访谈（272 分钟 / 64 节 / 54 术语 / 19 张图）。原始逐字稿与网页快照留在工作区，不进技能包。
