# jds-hub

**English** | [简体中文](README.zh-CN.md)

Hi, I'm Benson. This is my collection of Agent Skills, all prefixed with JDS, covering my full set of productivity workflows for podcasts, videos, and written and visual content. I'm very glad to meet you here. If you find these projects interesting and useful, please don't forget to give me a star.

## What this repository is for

1. **One shared convention for my skills**: naming, directory layout, versioning, CHANGELOG, rollback, and validation, all documented in [`skills/jds-skill-conventions`](skills/jds-skill-conventions/SKILL.md).
2. **Publishing capabilities that have been tested end to end**: each skill is a self-contained folder you can copy directly into `~/.workbuddy/skills/`; it needs no build system and no other part of this repository.
3. **Leaving interfaces ready for a future toolkit**: the path from a collection of skills to a unified `jds` toolkit is in [docs/roadmap.md](docs/roadmap.md).

## Skills

| Skill | Version | What it does |
|---|---|---|
| [`jds-skill-conventions`](skills/jds-skill-conventions/) | 1.1.0 | Naming, structure, versioning, and release conventions for my skills |
| [`jds-podcast-atlas`](skills/jds-podcast-atlas/) | 1.0.0 | Long tech-podcast transcript → a single-file visualized "panorama" HTML page: full section-by-section storyline, inline term explanations, and inline SVG visuals |
| [`jds-podcast-post-production`](skills/jds-podcast-post-production/) | 1.0.2 | Raw podcast recording → publish-ready MP3 / Shownotes / transcript: semantic editing by the agent plus deterministic rendering scripts (pause tightening, music ducking, chapter alignment, release QC) |
| [`jds-explain`](skills/jds-explain/) | 1.0.0 | Zero-prereq explainer: turn an article, a table of contents or a concept into one self-contained answer — every borrowed analogy and term unpacked in place, with inline SVG diagrams exactly where structure starts to matter; model-agnostic across agents |

For full status and version history, see [REGISTRY.md](REGISTRY.md).

## Quick start

Each skill has no build system and can be used on its own:

```bash
# Install a single skill (example: podcast panorama)
cp -r skills/jds-podcast-atlas ~/.workbuddy/skills/

# Run the minimal example to verify the pipeline
python skills/jds-podcast-atlas/scripts/validate_data.py --dir skills/jds-podcast-atlas/examples/minimal
python skills/jds-podcast-atlas/scripts/build_atlas.py --dir skills/jds-podcast-atlas/examples/minimal
```

`jds-podcast-atlas` uses only the Python standard library for validation and building; end-to-end rendering verification additionally needs `playwright` and a local Chrome or Edge. Field formats, writing style, visualization rules, and quality gates live in its own `references/` folder.

Once installed, `jds-podcast-post-production` lets you tell the agent "help me edit this podcast episode"; it requires Python ≥ 3.9, FFmpeg/FFprobe, and the packages in `scripts/requirements.txt`. See its [README.md](skills/jds-podcast-post-production/README.md) (default) or [README.zh-CN.md](skills/jds-podcast-post-production/README.zh-CN.md) (Chinese).

`jds-explain` is pure Markdown + inline SVG: copy the folder in and ask "按这个目录给我讲讲，到底什么是 X". Its worked example is [`docs/agent-eval/index.html`](docs/agent-eval/index.html); `python skills/jds-explain/scripts/check_svg.py <file.html>` validates inline SVG text overflow with the standard library only.

## Demo

**Podcast panorama.** [`docs/index.html`](docs/index.html) is a real output example from `jds-podcast-atlas`: the 4-hour Zhang Xiaojun × Qi Junyuan interview (272 minutes, 64 sections, 54 terms, 19 inline SVGs).

- **Live demo**: https://dancingj.github.io/jds-hub/

**What is Agent evaluation.** [`docs/agent-eval/index.html`](docs/agent-eval/index.html) is the worked example bundled with `jds-explain`: a five-chapter walkthrough of Agent evaluation, following a Chinese table of contents, with 6 inline SVG figures.

- **Live demo**: https://dancingj.github.io/jds-hub/agent-eval/
- Quoted lines and material sources are credited in the page footer.

Both pages are single files with no external dependencies that open offline — just open them in a browser. GitHub Pages is enabled for this repository (`main` branch + `/docs` folder). They are **interpretation and visualization**, not transcript reprints; large source materials such as raw transcripts and web snapshots are not included in this repository.

## Repository layout

```
jds-hub/
├── README.md            English README (GitHub default)
├── README.zh-CN.md      Chinese README
├── REGISTRY.md          Public registry (public skills only)
├── CONTRIBUTING.md      Conventions and PR flow for adding or upgrading skills
├── LICENSE              PolyForm Noncommercial 1.0.0
├── CHANGELOG.md         Repository-level changelog
├── skills/              One self-contained folder per skill
│   ├── jds-skill-conventions/
│   ├── jds-podcast-atlas/
│   ├── jds-podcast-post-production/
│   └── jds-explain/
└── docs/
    ├── index.html       Demo page (GitHub Pages ready)
    ├── agent-eval/      Demo page for jds-explain (GitHub Pages ready)
    └── roadmap.md       Toolkit roadmap and how to get involved
```

If a unified CLI or shared toolkit is added later, it will live under `toolkit/`, and every skill under `skills/` will still be copyable and usable on its own.

## Contributing

This is a steadily maintained personal project; issues, documentation improvements, and PRs for new skills are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/roadmap.md](docs/roadmap.md) first.

## License

[PolyForm Noncommercial 1.0.0](LICENSE): free for personal study, research, hobby projects, and other noncommercial purposes. Any commercial use (including selling, integrating into a paid product or service, or reselling modified versions) requires prior written permission from the author. For commercial licensing, open a GitHub issue titled `Commercial License Inquiry` or contact Benson Jiang on GitHub [@dancingj](https://github.com/dancingj) or X [@bensenjiang](https://x.com/bensenjiang).

> Note: Starting 2026-12-29, this repository's license changed from MIT to PolyForm Noncommercial 1.0.0. Versions previously released under MIT remain valid under MIT for their recipients.
