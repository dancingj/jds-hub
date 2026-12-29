# JDS · Podcast Post-Production (jds-podcast-post-production)

**English** | [简体中文](README.zh-CN.md)

> Hi, I'm Benson. In 2026, I think being able to record your own voice, your reflections, and the thoughts you have at this point in time matters a great deal. To help you publish your first podcast more smoothly, I'm sharing this Skill here. I hope you'll start your own voice-creation journey too — the world may be noisy, and that doesn't make your voice any less precious.
>
> You're also welcome to listen to my podcast. Wishing you a happy New Year!

An AI-agent workflow for podcast post-production: turn a raw recording into a publish-ready MP3, Shownotes, and transcript.

It has two parts: an operating manual written for the agent (`SKILL.md` and `references/`), and a deterministic toolchain (`scripts/`). The agent reads the full transcript and decides what to cut and what to keep. The scripts cut at word-level timestamps, recompute pauses, normalize loudness, and align chapter times. Everything runs locally on your machine; audio never leaves it.

Best for: Chinese or English solo podcasts and interview recordings; local audio files, or authorized audio URLs (downloaded locally first). Not for music creation, live interpretation, or plain recording.

## What it does

Takes a raw recording (any FFmpeg-decodable format such as `.m4a` / `.mp3` / `.wav`) and produces:

- **Publish-ready MP3** `episode.mp3`: 192 kbps, 48 kHz, stereo, integrated loudness around -16 LUFS, true peak at or below about -1.5 dBTP.
- **Semantic editing**: removes clear slips, half-sentences that restart, repeated sentences, meaningless fillers, and broken transitions; keeps intentional emphasis, punchlines, emotional pauses, and personal examples. Cuts land on word boundaries with about 25 ms of crossfade.
- **Pause tightening**: re-runs VAD after semantic editing, then tightens pauses in tiers on the new timeline; heavier breaths are covered with nearby room tone instead of hard digital silence.

  | Pause length | Treatment | Kept |
  | --- | --- | --- |
  | < 0.24 s | Untouched | as is |
  | 0.24–0.75 s | Only clear detected breaths are treated | 0.16–0.30 s (shorter at semantic continuations) |
  | 0.75–2 s | Tightened | about 0.32 s |
  | 2–4 s | Tightened | about 0.52 s |
  | > 4 s | Tightened | about 0.9 s; about 0.42 s at semantic continuations |

- **Optional music bed**: intro fades in (18 s default, 2.8 s fade-in); outro enters about 13 s before the voice ends, ducks under speech, leaves about 5 s of real tail after the voice, then fades out; trailing blank tracks in the music file are detected and skipped.
- **Chapters and Shownotes**: maps chapter starts you pick in the original recording onto the final timeline (`mm:ss`), then writes Shownotes from the template.
- **Written companions**: full original transcript (keeps spoken wording and slips, timestamps match the original recording), publish version transcript (matches what survived the edit), optional smart summary.
- **QC report** `qc_report.json`: re-measures loudness, true peak, unexpected long silences, and decodability on the exported MP3.

What it explicitly won't do: generate or replace voices (unless you provide text, insertion point, and an authorized voice), rewrite opinions, download music on its own, or do live transcription.

## Workflow

```text
recording.m4a
  │
  ├─ 1 analyze    decode → local word-level transcription (faster-whisper) → raw pause detection
  │               writes work/transcript_words.json, segments.txt, raw_gaps.json, etc.
  │
  ├─ 2 review     Agent reads the full transcript, writes semantic_cuts.json (only ranges to cut, each with a reason)
  │
  ├─ 3 render     semantic edit → remap word times → re-run VAD → tighten pauses, soften breaths
  │               → two-pass loudness normalization → music + ducking → MP3 export
  │
  ├─ 4 chapters   chapter starts in the original recording → final timeline
  │
  └─ 5 validate   re-measure the exported MP3 → qc_report.json
```

The division of labor is deliberate: judgment goes to the agent, which reads context and can tell intentional repetition from a slip; execution goes to the scripts, so sample-level cuts, loudness control, and timeline math come out the same every time. The two things fully automatic "smart editing" gets wrong most often — cutting emphasis as if it were a slip, and drifting chapter timestamps after cuts — are covered by agent review and timeline mapping respectively.

## Requirements

| Item | Requirement | Notes |
| --- | --- | --- |
| Python | ≥ 3.9 (tested on 3.13) | |
| Python packages | `numpy>=2.0`, `soundfile>=0.12`, `faster-whisper>=1.2`, `opencc-python-reimplemented>=0.1.7` | See `scripts/requirements.txt`; OpenCC converts Chinese transcripts to Simplified |
| FFmpeg / FFprobe | with `libmp3lame`, plus the `loudnorm`, `sidechaincompress`, `alimiter`, `silencedetect`, `ebur128` filters | System dependency, not in requirements; install separately |
| Disk & network | about 464 MB for the `small` model | Model downloads on first transcription, offline afterwards |

Install Python dependencies (a virtual environment is recommended):

```bash
pip install -r scripts/requirements.txt
```

Install FFmpeg:

```bash
# macOS
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg

# Windows (any one of these)
winget install Gyan.FFmpeg
# Already installed but not on PATH: put absolute paths into "ffmpeg" / "ffprobe" in the config
```

If downloading models is slow in your network, set a mirror before transcribing:

```bash
export HF_ENDPOINT=https://hf-mirror.com     # Windows PowerShell: $env:HF_ENDPOINT="https://hf-mirror.com"
```

## Install into your agent

This skill lives in the `skills/jds-podcast-post-production/` subfolder of the [`jds-hub`](https://github.com/dancingj/jds-hub) repository, with `SKILL.md` at the root of that subfolder. Copy the whole subfolder into the skills directory your agent scans. Both the `name` in `SKILL.md` and the folder name use lowercase `jds-podcast-post-production`, which the Agent Skill spec requires.

| Agent | Where to put it |
| --- | --- |
| Claude Code | `~/.claude/skills/jds-podcast-post-production/` (personal), or `.claude/skills/jds-podcast-post-production/` in a project |
| Codex | `~/.agents/skills/jds-podcast-post-production/` (the old `~/.codex/skills/` is still read) |
| Cursor | `~/.agents/skills/jds-podcast-post-production/` or `~/.cursor/skills/jds-podcast-post-production/` |
| Gemini CLI | `gemini skills install <repository URL>` |

```bash
git clone https://github.com/dancingj/jds-hub.git ~/jds-hub
mkdir -p ~/.claude/skills
cp -r ~/jds-hub/skills/jds-podcast-post-production ~/.claude/skills/jds-podcast-post-production
```

If you only want this one skill, open the `jds-podcast-post-production` subfolder on GitHub, download it as a zip, and unpack it into the skills path above.

On Windows, replace `~` with your user directory or use absolute paths. Once installed you don't need to remember any commands; just describe the task in plain language and the agent picks it up from the `SKILL.md` description:

- "Edit this podcast episode for me, recording is at `~/recordings/ep12.m4a`, do semantic editing, no music, output to `~/podcast/ep12/`."
- "Add intro and outro music this time, file is `~/music/bgm.mp3`, put the credit in the Shownotes."
- "Transcribe first, list the cuts for me to confirm, render after I say yes."
- "Write five-section Shownotes in the style of last episode, using the final timeline."

The agent starts by confirming the per-episode settings (edit level, music, re-recording, which companion files you need), then works through the five steps above.

## Manual mode: use the scripts without installing the skill

Useful for wiring into your own pipeline, or when you want to see exactly what each step produces. Run these from the skill root; on Windows replace `~` with absolute paths.

```bash
SKILL=~/.claude/skills/jds-podcast-post-production   # or wherever you cloned it
EP=~/podcast/ep12                                    # per-episode working folder, name it anything
```

**1. Analyze: decode, word-level transcription, pause detection**

```bash
python $SKILL/scripts/podcast_pipeline.py analyze \
  --input "~/recordings/ep12.m4a" \
  --work-dir "$EP/work" \
  --language zh --model small
```

`--language` defaults to `auto` detection; for Chinese episodes pass `zh` explicitly (the script adds a Simplified-Chinese prompt and converts to Simplified via OpenCC), for English pass `en`. `--model` accepts `tiny` / `base` / `small` / `medium` / `large-v3`. `--skip-transcribe` only decodes and runs VAD; `--local-files-only` uses cached models only; `--initial-prompt` passes domain terms to the transcriber.

**2. Prepare this episode's config**

```bash
cp $SKILL/assets/production_config.example.json $EP/production_config.json
```

Set `music.enabled` to `true` or `false`; when music is on, `music.path` points to a local music file you have rights to. Relative paths in the config resolve against the directory you run the command from. Full field reference: [`references/configuration.md`](references/configuration.md).

**3. Write the cut list** `semantic_cuts.json`

Times are in seconds of the **original recording**, sorted ascending, each with a clear reason:

```json
[
  {"start": 491.81, "end": 495.70, "reason": "Cut half-sentence that restarts; keep the complete take"}
]
```

Write `[]` if nothing needs cutting. For word-level times check `work/transcript_words.json` (every word has `start` / `end`); `work/segments.txt` is the paragraph-level overview.

**4. Render**

```bash
python $SKILL/scripts/podcast_pipeline.py render \
  --input "~/recordings/ep12.m4a" \
  --work-dir "$EP/work" \
  --cuts "$EP/semantic_cuts.json" \
  --config "$EP/production_config.json" \
  --output-dir "$EP/release"
```

**5. Chapter mapping** (optional)

Write `chapters.json` first; `original` is the chapter start in seconds of the original recording:

```json
[
  {"part": 1, "original": 0.00, "title": "Cold open and topic"},
  {"part": 2, "original": 149.00, "title": "Name this chapter from the episode content"}
]
```

```bash
python $SKILL/scripts/podcast_pipeline.py chapters \
  --work-dir "$EP/work" \
  --chapters "$EP/chapters.json" \
  --output "$EP/release/chapter_timeline.json"
```

Each chapter in the output carries a `timestamp` (`mm:ss`, final timeline) to use directly in Shownotes.

**6. QC**

```bash
python $SKILL/scripts/validate_release.py \
  --input "$EP/release/episode.mp3" \
  --output "$EP/release/qc_report.json"
```

## Outputs

```text
$EP/
├── work/                      # intermediates, not for delivery
│   ├── original.wav           # 48 kHz stereo audio for editing
│   ├── analysis16k.wav        # 16 kHz mono audio for analysis
│   ├── transcript_words.json  # word-level transcript (original timestamps)
│   ├── segments.txt           # paragraph overview
│   ├── raw_gaps.json          # raw pauses and levels
│   ├── semantic_edit.wav      # voice after semantic cuts
│   ├── semantic_words.json    # words remapped onto the edit timeline
│   ├── pause_plan.json        # pause treatment plan
│   ├── voice_clean.wav        # voice after pause tightening
│   ├── mix_master.wav         # mix master (when music is on)
│   └── music_plan.json        # music in/out cue plan (when music is on)
│
└── release/                   # deliverables
    ├── episode.mp3            # publish version
    ├── render_manifest.json   # inputs, cut count, duration of this render
    ├── chapter_timeline.json  # chapters → final timeline (only after step 5)
    └── qc_report.json         # QC report
```

Shownotes, transcripts, and smart summaries are text written by the agent after the audio is done, so they are not script outputs. Five-section template: [`assets/shownotes.example.md`](assets/shownotes.example.md); when the user has an existing style, the agent copies structure and tone only and never old content.

## QC and quality bar

`validate_release.py` checks six things on the exported MP3 (not the WAV master): full decode, positive duration, MP3 / 48 kHz / stereo, integrated loudness within ±1 LU of target, true peak at or below target +0.5 dB (default ceiling -1.0 dBTP), and no unexpected long silence (designed fade-out within the last 8 seconds doesn't count). If any check fails the script exits with code 2.

**Passing QC only means the technical specs are met.** Whether the right lines were cut, whether breaths sound natural, whether the tail is actually audible still needs a human (or agent) spot-check of the opening, middle, and last chapter. That is written into the delivery checklist in `SKILL.md`.

## FAQ

**How long does analysis take?** On a 49-second recording with CPU and the `small` model: about 40 s for the first run including model loading, about 14 s for `analyze` once the model is cached, about 6 s for `render`. Transcription time grows roughly linearly with audio length; interview episodes on `medium` or `large-v3` get noticeably slower.

**It can't find ffmpeg / ffprobe.** Check that `ffmpeg -version` works. If FFmpeg lives in a non-standard place, put absolute paths into `ffmpeg` and `ffprobe` in the config (for `validate_release.py` use `--ffmpeg` / `--ffprobe`).

**Error `music.enabled 尚未决定`.** The example config ships with `null`; set it to `true` or `false` before rendering.

**Error about cuts out of bounds, out of order, or overlapping.** `semantic_cuts.json` must use original recording seconds, sorted ascending, with no overlaps.

**Why does a chapter timestamp differ from what I picked?** `chapters` maps original times onto the final timeline through both the semantic cuts and pause tightening. Always use `timestamp` from `chapter_timeline.json` when writing Shownotes.

**Is there silence without music?** Without music the episode ends right after the voice; with music it keeps about 5 s of tail before fading out.

**Can I edit an English podcast?** Yes: pass `--language en` to `analyze` (`auto` will also detect it; explicit is steadier). Editing, pauses, loudness, and music logic are language-independent.

**Will a Chinese transcript come out in Traditional characters?** Handled: with `--language zh` the script adds a Simplified-Chinese prompt and converts the whole transcript to Simplified via OpenCC; if OpenCC is missing it prints a hint.

## Repository layout

```text
jds-hub/
└── skills/
    └── jds-podcast-post-production/  # this skill
        ├── SKILL.md                  # agent entry: six-step workflow and delivery bar
        ├── CHANGELOG.md              # version history and rollback notes
        ├── README.md                 # English docs (GitHub default)
        ├── README.zh-CN.md           # Chinese docs
        ├── .gitignore
        ├── references/
        │   ├── configuration.md      # per-episode options, key parameters, paths and privacy
        │   └── editing-standard.md   # semantic editing, pauses/breaths, music, loudness, recovery
        ├── assets/
        │   ├── production_config.example.json   # config template
        │   ├── semantic_cuts.example.json       # empty cut list
        │   ├── chapters.example.json            # chapter template
        │   └── shownotes.example.md             # five-section Shownotes template
        └── scripts/
            ├── podcast_pipeline.py   # analyze / render / chapters
            ├── validate_release.py   # release QC
            └── requirements.txt
```

## Privacy and copyright

The repository contains no recordings, music, or episode data — only scripts, empty templates, and rule text. Your audio, transcripts, and exports stay on your machine. Use music you created, are licensed for, or that comes under a clear license, and credit it in the Shownotes as required.

## Contributing

Issues and PRs are welcome. When you change editing rules, update `references/editing-standard.md` or `references/configuration.md` together so the docs match the actual behavior of `scripts/podcast_pipeline.py`; after changing scripts, run at least one synthetic-voice pass through `analyze → render → validate`.

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE). Free for personal and other noncommercial use; commercial use, paid products or services, and resale require a separate commercial license from the author. For commercial licensing, open a GitHub issue titled `Commercial License Inquiry` or contact Benson Jiang on GitHub [@dancingj](https://github.com/dancingj) or X [@bensenjiang](https://x.com/bensenjiang).
