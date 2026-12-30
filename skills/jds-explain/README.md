# JDS · Explain (jds-explain)

**English** | [简体中文](README.zh-CN.md)

> Hi, I'm Benson. I get lost quickly when an explanation assumes I already know everything. This Skill is how I want to be taught: start from zero, unpack every borrowed comparison and term right where it appears, and draw the structure only when words stop being enough. I hope it makes your next "wait, what does this mean?" a little easier.

A zero-prereq explainer Skill for AI agents: turn an article, a table of contents or a concept into one self-contained answer — every borrowed analogy and term unpacked in place, with inline SVG diagrams placed exactly where structure starts to matter.

Model-agnostic by design: it only assumes an agent that can write Chinese Markdown and inline SVG / HTML. Use it in Doubao Work, Codex, WorkBuddy, Claude Code, or anything that can read a `SKILL.md`.

Best for: "walk me through this table of contents", "explain this like I know nothing", "what exactly is X", or turning such an answer into a shareable single-file article. Not for one-line definitions, exact numeric dashboards, or pure coding tasks.

## What it does

Most answers to "what is X" leave gaps in two places: they borrow analogies and product names as if every reader already knows them, and they describe relationships that only make sense when you can see them. This Skill closes both gaps.

- **Zero-prereq rule**: every term, product, company, person, benchmark or acronym gets a plain-language explanation at first mention — what it is, how it works, and why it matters here.
- **Analogies unpacked in four steps**: what the original thing is → how it works and why that effect happens → how it maps back to the topic → what the author concludes. "It's like ComfyUI image generation" without explaining ComfyUI counts as unfinished.
- **Three-level outline**: follows the source's own table of contents when there is one; otherwise 一、 → 1.1 → bold sub-labels. Every chapter ends with a takeaway, and the last chapter answers "so what is X, really".
- **Inline SVG where structure matters**: side-by-side comparisons, nesting, correct-vs-wrong order, wrapped layers, distortion chains, loops. Each figure carries one message, sits right after the paragraph it explains, and is introduced by the prose.

## When a diagram shows up

The skill draws only when a reader would otherwise have to hold 3+ objects in their head at once to see relative position, direction, layer or order.

| What the text is doing | Figure type | Example from the demo |
|---|---|---|
| Comparing two things across several dimensions | Two-column comparison card | Model evaluation vs Agent evaluation |
| One thing containing another, level by level | Nested / hierarchy card | Bench → task → grader → assertion |
| Correct order vs a common mistake | Two-lane wrong/right flow | Set metrics first vs start with questions |
| A shell wrapping a core | Layered enclosure | Harness wrapping the model |
| Information distorting as it gets re-told | Chain with arrows | Benchmark → clipped quote → "kill line" |
| Multi-step process or loop | Step flow / loop | Metrics → tasks → observation → calibration |

No diagram for one-point definitions, plain lists, exact numeric charts or decoration. Short answers get 0–1 figures; a typical explainer 2–4; a long article 3–6.

## How it works

1. **Read the prompt, get the source**: recover the original structure and claims; search to verify when needed; record source URLs.
2. **List the prerequisites**: every term, product, name, acronym and analogy object the draft will borrow, each with a one-line "what it is".
3. **Write the three-level outline**: conclusion first in each chapter, a takeaway at the end of each chapter, a "back to your question" closing chapter.
4. **Scan for drawing points**: check each paragraph for comparison / hierarchy / order / enclosure / distortion chain / loop; keep only the highest-value candidates.
5. **Render per host**: HTML renderer blocks in Doubao Work; standalone zero-dependency HTML files in Codex, WorkBuddy, Claude Code and similar agents; plain-text structure lines in text-only terminals.
6. **Check and deliver**: run the checklist and the SVG overflow checker, then deliver with citations attached to the claims they support.

## Host adapters

| Host | Delivery |
|---|---|
| Doubao Work and hosts with HTML renderer blocks | One `html type="renderer"` fenced block per figure, inserted between paragraphs; first block carries charset / viewport / title, later blocks do not repeat them |
| Codex, WorkBuddy, Claude Code, Cursor | Each figure saved as a standalone HTML file (or one single-file article), file paths referenced in the prose |
| Text-only CLI / API | Each figure compressed to a one-line text structure such as `A → B → C`, with a note that the diagram is omitted |
| Shareable article | One self-contained HTML page: TOC, prose, figures, sources footer, works offline |

Details and exact output formats are in `references/host-adapters.md`.

## What's inside

| File | Purpose |
|---|---|
| `SKILL.md` | Positioning, four iron rules, six-step workflow, delivery checklist |
| `references/self-contained-rules.md` | Prerequisite templates, four-step analogy unpacking, outline template, banned phrasings, citation rules |
| `references/visual-triggers.md` | When to draw, six structures, figure types, quantity and placement rules |
| `references/svg-craft.md` | 720 grid, warm-paper palette, type scale, arrow markers, text-overflow prevention |
| `references/host-adapters.md` | Output formats for Doubao renderer, generic code agents, plain text and shareable pages |
| `assets/svg-starter.html` | Copy-paste starter diagram |
| `scripts/check_svg.py` | Standard-library checker: text outside viewBox or overflowing its rect, duplicate ids, missing aria |

## Quality gate

```bash
python scripts/check_svg.py ../../docs/agent-eval/index.html
# PASS  docs/agent-eval/index.html: 6 svg, 81 text, 0 error, 0 warning
```

`check_svg.py` estimates Chinese / Latin glyph widths, finds the smallest enclosing `<rect>` for each `<text>`, and reports any text that would overflow it or leave the viewBox. It has no third-party dependencies.

## Demo

[`docs/agent-eval/index.html`](../../docs/agent-eval/index.html) (in this repository) follows a five-part Chinese table of contents about Agent evaluation and turns it into a single-page illustrated article with six SVG figures:

- Live page: https://dancingj.github.io/jds-hub/agent-eval/
- Local: open the file in any browser; single file, zero external requests, works offline.
- Content credits: based on the article by 凯一 (葬AI), reposted by Founder Park; an extra reference from Meituan's tech team. Quoted lines and source links are listed in the page footer.

## Quick start

1. Copy this folder into your agent's skills directory, for example `~/.workbuddy/skills/jds-explain`, `~/.codex/skills/jds-explain`, `~/.claude/skills/jds-explain`, or Doubao Work's `workspace/.user_skills/jds-explain`.
2. Or hand `SKILL.md` plus `references/` to any agent that can write Markdown and inline SVG.
3. Ask in Chinese or English: "按这个目录给我讲讲，到底什么是 X", "帮我读懂这篇文章，别默认我懂", "只看你的回答就能了解整个事情，适当配点 SVG" / "Explain this like I know nothing, with inline SVG diagrams where they help."

## When not to use it

- One-line definitions, quick facts, translations, pure coding tasks.
- A standalone interactive diagram page as the deliverable → `jds-podcast-atlas` or a dedicated visualization skill.
- Exact numeric charts → use a charting library.
- Decorative illustrations or photorealistic scenes → use image tools.

## Limits

- The skill raises the floor and gives a checklist; it cannot guarantee factual accuracy. Verify numbers, quotes and provenance before publishing.
- Figures are schematics, not data charts, and are labeled accordingly where relevant.
- Instructions are written in Chinese; trigger phrases in the description cover both Chinese and English.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE): free for personal study, research, hobby projects and other noncommercial purposes. Any commercial use requires prior written permission from Benson Jiang. Open a GitHub issue titled `Commercial License Inquiry`, or reach him on GitHub [@dancingj](https://github.com/dancingj) or X [@bensenjiang](https://x.com/bensenjiang).
