# JDS・播客后期（jds-podcast-post-production）

[English](README.md) | **简体中文**

> Hi，我是Benson。在2026年，能够把自己的声音、感悟和这个时间段所思所想记录下来，我觉得这特别重要。为了帮助你们更好的发布自己的第一个播客，我在这里分享了一个Skill，希望你也可以开始你的声音创作之旅——这世界太吵，不代表你的声音不珍贵。
>
> 也欢迎你收听我的播客节目，祝你新年快乐！

一个给 AI Agent 用的播客后期工作流：把原始录音做成可以直接发布的 MP3、Shownotes 和逐字稿。

它由两部分组成：一份写给 Agent 的操作规范（`SKILL.md` 和 `references/`），一套确定性脚本（`scripts/`）。Agent 读完整篇转写，判断哪句话该删、哪句话要留；脚本按词级时间戳落刀，重新计算停顿，统一响度，对齐章节时间。全程在本机完成，音频不上传云端。

适用场景：中文或英文的单口播客、访谈录音；本地音频文件，或已授权的音频 URL（先下载到本地）。不适用于音乐创作、实时同传、单纯录音。

## 它能做什么

把一段原始录音（`.m4a` / `.mp3` / `.wav` 等 FFmpeg 能解码的格式）做成：



* **发布版 MP3** `episode.mp3`：192 kbps、48 kHz、双声道，综合响度约 -16 LUFS，真峰值不高于约 -1.5 dBTP。

* **语义精剪**：删掉明确的口误、说一半重来的半截句、整句重复、无信息的语气词和断裂的过渡；保留有意的强调重复、笑点、情绪停顿和人物例子。切口落在词边界，约 25 ms 交叉淡化。

* **停顿收紧**：精剪后重新跑 VAD，按新的时间轴分档收紧停顿；较重气口用邻近的房间底噪覆盖，避免生硬的数字静音。



| 停顿长度        | 处理          | 保留                    |
| ----------- | ----------- | --------------------- |
| < 0.24 s    | 不处理         | 原样                    |
| 0.24–0.75 s | 只处理检测到的明显气口 | 0.16–0.30 s（语义承接处更短）  |
| 0.75–2 s    | 收紧          | 约 0.32 s              |
| 2–4 s       | 收紧          | 约 0.52 s              |
| > 4 s       | 收紧          | 约 0.9 s；语义承接处约 0.42 s |



* **可选配乐**：片头淡入（默认 18 s，淡入 2.8 s），片尾提前约 13 s 进入、讲话时自动闪避、人声结束后保留约 5 s 尾韵再淡出；自动识别并跳过原曲末尾的空白轨。

* **章节与 Shownotes**：把你在原录音里选的章节起点映射到成片时间轴（`mm:ss`），再按模板写 Shownotes。

* **配套文字**：完整原始逐字稿（保留口语和口误，时间戳对应原录音）、发布版文字稿（对应成片）、可选智能纪要。

* **质检报告** `qc_report.json`：对导出的 MP3 重新测量响度、真峰值、异常长静音和解码完整性。

它明确不做的事：不生成或替换人声（除非你给出文本、插入位置和明确授权的音色），不改写观点，不自行下载音乐，不做实时转写。

## 工作流程



```
录音.m4a
  │
  ├─ 1 analyze    解码 → 本地词级转写（faster-whisper）→ 原始停顿检测
  │               产出 work/transcript_words.json、segments.txt、raw_gaps.json 等
  │
  ├─ 2 审读       Agent 通读转写，写出 semantic_cuts.json（只列要删的区间，每条带理由）
  │
  ├─ 3 render     语义剪辑 → 重映射词时间 → 重新 VAD → 收紧停顿、柔化气口
  │               → 两遍法响度规范化 → 配乐与闪避 → 导出 MP3
  │
  ├─ 4 chapters   原录音里的章节起点 → 成片时间轴
  │
  └─ 5 validate   对成片 MP3 复测 → qc_report.json
```

分工是刻意的：判断交给 Agent，它读得懂语境，分得清 "有意的重复" 和 "口误"；执行交给脚本，采样级切点、响度控制、时间轴换算每次结果一致。全自动 "智能剪辑" 最容易翻车的两件事 —— 把强调重复当口误删掉，以及剪辑后章节时间错位 —— 分别由人工 / Agent 审读和时间轴映射来兜底。

## 环境要求



| 项目               | 要求                                                                                        | 备注                                              |
| ---------------- | ----------------------------------------------------------------------------------------- | ----------------------------------------------- |
| Python           | ≥ 3.9（实测 3.13）                                                                            |                                                 |
| Python 包         | `numpy>=2.0`、`soundfile>=0.12`、`faster-whisper>=1.2`、`opencc-python-reimplemented>=0.1.7` | 见 `scripts/requirements.txt`；OpenCC 用于中文转写自动繁转简 |
| FFmpeg / FFprobe | 带 `libmp3lame`，以及 `loudnorm`、`sidechaincompress`、`alimiter`、`silencedetect`、`ebur128` 滤镜  | 系统依赖，不在 requirements 里，需单独安装                    |
| 磁盘与网络            | small 模型约 464 MB                                                                          | 首次转写联网下载模型，之后可离线                                |

安装 Python 依赖（建议在虚拟环境里）：



```
pip install -r scripts/requirements.txt
```

安装 FFmpeg：



```
# macOS
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg

# Windows（任选其一）
winget install Gyan.FFmpeg
# 已经装过 FFmpeg 但不在 PATH 里：在配置的 "ffmpeg" / "ffprobe" 字段填可执行文件的绝对路径
```

国内网络下载模型困难时，设置镜像后再运行转写：



```
export HF_ENDPOINT=https://hf-mirror.com     # Windows PowerShell: $env:HF_ENDPOINT="https://hf-mirror.com"
```

## 安装到你的 Agent

本 Skill 放在 [`jds-hub`](https://github.com/dancingj/jds-hub) 仓库的 `skills/jds-podcast-post-production/` 子目录里，`SKILL.md` 就在这个子目录根上。把整个子目录复制到 Agent 会扫描的 skills 目录即可。`SKILL.md` 的 `name` 和文件夹名统一用小写 `jds-podcast-post-production`，这是 Agent Skill 规范的硬要求。



| Agent       | 放置位置                                                                                                   |
| ----------- | ------------------------------------------------------------------------------------------------------ |
| Claude Code | `~/.claude/skills/jds-podcast-post-production/`（个人），或项目内 `.claude/skills/jds-podcast-post-production/` |
| Codex       | `~/.agents/skills/jds-podcast-post-production/`（旧目录 `~/.codex/skills/` 仍会被读取）                          |
| Cursor      | `~/.agents/skills/jds-podcast-post-production/` 或 `~/.cursor/skills/jds-podcast-post-production/`      |
| Gemini CLI  | `gemini skills install <仓库地址>`                                                                         |



```
git clone https://github.com/dancingj/jds-hub.git ~/jds-hub
mkdir -p ~/.claude/skills
cp -r ~/jds-hub/skills/jds-podcast-post-production ~/.claude/skills/jds-podcast-post-production
```

只要这一个 Skill、不想 clone 整个仓库时，在 GitHub 上打开 `jds-podcast-post-production` 子目录下载压缩包，解压后放到上面的 skills 路径即可。

Windows 下把 `~` 换成你的用户目录，或直接用绝对路径。装好后不需要记命令，用平常的话描述任务就行，Agent 会按 `SKILL.md` 的描述自动接管：



* " 帮我剪这期播客，录音在 `~/recordings/ep12.m4a`，做语义精剪，不加配乐，输出到 `~/podcast/ep12/`。"

* " 这期加片头片尾音乐，文件是 `~/music/bgm.mp3`，署名写进 Shownotes。"

* "先转写，把该剪的地方列给我确认，我说可以你再渲染。"

* "按上期的风格写五段式 Shownotes，时间戳用成片的时间轴。"

Agent 接手后会先跟你确认本期配置（剪辑级别、是否配乐、是否补录、需要哪些配套文件），再按上面的五步推进。

## 手动档：不装 Skill 直接用脚本

想接进自己的流水线，或者只想看每一步到底产出了什么，可以直接跑命令。下面的命令都在仓库根目录执行，Windows 把 `~` 换成绝对路径即可。



```
SKILL=~/.claude/skills/jds-podcast-post-production   # 也可以换成你 clone 的位置
EP=~/podcast/ep12                                # 本期工作目录，随便起
```

**1. 分析：解码、词级转写、停顿检测**



```
python $SKILL/scripts/podcast_pipeline.py analyze \
  --input "~/recordings/ep12.m4a" \
  --work-dir "$EP/work" \
  --language zh --model small
```

`--language` 默认 `auto` 自动检测；中文节目建议显式传 `zh`（脚本会自动附简体提示词并做繁转简），英文节目传 `en`。`--model` 可用 `tiny` / `base` / `small` / `medium` / `large-v3`。`--skip-transcribe` 只做解码和 VAD，`--local-files-only` 只用本地缓存模型，`--initial-prompt` 可填专有名词提示词。

**2. 准备本期配置**



```
cp $SKILL/assets/production_config.example.json $EP/production_config.json
```

把 `music.enabled` 改成 `true` 或 `false`；启用配乐时 `music.path` 指向你有权使用的本地音乐文件。配置里的相对路径相对于你运行命令时的当前目录。完整字段说明见 [references/configuration.md](references/configuration.md)。

**3. 写语义剪辑清单** `semantic_cuts.json`

时间用**原始录音**的秒数，按时间排序，每条写清理由：



```
[
  {"start": 491.81, "end": 495.70, "reason": "删除未说完整的半截句，保留后一次完整表达"}
]
```

没有要删的就写 `[]`。词级时间查 `work/transcript_words.json`（每个词都有 `start` / `end`），`work/segments.txt` 是按段落的速览。

**4. 渲染**



```
python $SKILL/scripts/podcast_pipeline.py render \
  --input "~/recordings/ep12.m4a" \
  --work-dir "$EP/work" \
  --cuts "$EP/semantic_cuts.json" \
  --config "$EP/production_config.json" \
  --output-dir "$EP/release"
```

**5. 章节时间映射**（可选）

先写 `chapters.json`，`original` 是原录音里的章节起点秒数：



```
[
  {"part": 1, "original": 0.00, "title": "本期开场与主题"},
  {"part": 2, "original": 149.00, "title": "根据本期内容命名章节"}
]
```



```
python $SKILL/scripts/podcast_pipeline.py chapters \
  --work-dir "$EP/work" \
  --chapters "$EP/chapters.json" \
  --output "$EP/release/chapter_timeline.json"
```

输出里每个章节都带 `timestamp`（`mm:ss`，成片时间轴），写 Shownotes 时直接取用。

**6. 质检**



```
python $SKILL/scripts/validate_release.py \
  --input "$EP/release/episode.mp3" \
  --output "$EP/release/qc_report.json"
```

## 产物



```
$EP/
├── work/                      # 中间产物，不用交付
│   ├── original.wav           # 48 kHz 双声道剪辑用音轨
│   ├── analysis16k.wav        # 16 kHz 单声道分析音轨
│   ├── transcript_words.json  # 词级转写（原始录音时间）
│   ├── segments.txt           # 分段速览
│   ├── raw_gaps.json          # 原始停顿与电平
│   ├── semantic_edit.wav      # 语义剪辑后的人声
│   ├── semantic_words.json    # 重映射到剪辑后时间轴的词
│   ├── pause_plan.json        # 停顿处理计划
│   ├── voice_clean.wav        # 收紧停顿后的人声
│   ├── mix_master.wav         # 混音母带（含配乐时）
│   └── music_plan.json        # 配乐进出点计划（含配乐时）
│
└── release/                   # 交付物
    ├── episode.mp3            # 发布版
    ├── render_manifest.json   # 本次渲染的输入、切口数、时长
    ├── chapter_timeline.json  # 章节 → 成片时间轴（做了第 5 步才有）
    └── qc_report.json         # 质检报告
```

Shownotes、逐字稿、智能纪要是 Agent 在成片之后写的文字产物，不在脚本输出里。五段式模板见 [assets/shownotes.example.md](assets/shownotes.example.md)；有既有样式时，Agent 只模仿结构和语气，不复制旧期内容。

## 质检与质量底线

`validate_release.py` 对导出的 MP3（不是 WAV 母带）检查六项：完整解码、时长为正、MP3 / 48 kHz / 双声道、综合响度在目标 ±1 LU 内、真峰值不高于目标 +0.5 dB（默认 -1.0 dBTP 上限）、无异常长静音（片尾 8 秒内的设计淡出不算）。任一项不过，脚本以退出码 2 结束。

**QC 通过只说明技术指标达标。** 切口是否删对了、气口是否自然、尾韵是否真的可听，需要人（或 Agent 回听）抽查开头、中间和最后一个章节。这条写进了 `SKILL.md` 的交付前检查清单。

## 常见问题

**分析要跑多久？** 实测 49 秒录音用 CPU、`small` 模型：首次加载模型约 40 秒，模型已在缓存时 `analyze` 约 14 秒，`render` 约 6 秒。转写耗时随音频时长大致线性增长，访谈节目换 `medium` 或 `large-v3` 会明显变慢。

**提示找不到 ffmpeg /ffprobe？** 先确认 `ffmpeg -version` 可用。装在非标准位置时，在配置的 `ffmpeg`、`ffprobe` 字段里写绝对路径（`validate_release.py` 用 `--ffmpeg` / `--ffprobe` 传）。

**报错&#x20;**`music.enabled 尚未决定`**？** 示例配置里是 `null`，渲染前要手动改成 `true` 或 `false`。

**报错切口越界、排序错误或重叠？** `semantic_cuts.json` 用的必须是原始录音秒数、按时间升序、互不重叠。

**章节时间为什么和我选的不一样？** `chapters` 会把原录音时间映射到成片时间轴，中间经过语义剪辑和停顿收紧两次删减。写 Shownotes 时一律用 `chapter_timeline.json` 里的 `timestamp`。

**没配乐时会有静音吗？** 无配乐成片人声结束后直接收尾；配乐时片尾留约 5 秒尾韵再淡出。

**能用英文播客吗？** 可以，`analyze` 传 `--language en`（默认 `auto` 也会自动识别，显式指定更稳）；剪辑、停顿、响度、配乐逻辑与语言无关。

**中文转写会输出繁体吗？** 已处理：`--language zh` 时脚本会附简体提示词，并用 OpenCC 把整篇转写统一转成简体；未安装 OpenCC 时会给出提示。

## 仓库结构



```
jds-hub/
└── skills/
    └── jds-podcast-post-production/  # 本 Skill
        ├── SKILL.md                  # Agent 入口：六步工作流与交付标准
        ├── CHANGELOG.md              # 版本记录与回退说明
        ├── README.md                 # 英文说明（GitHub 默认显示）
        ├── README.zh-CN.md           # 中文说明
        ├── .gitignore
        ├── references/
        │   ├── configuration.md      # 每期配置项、关键参数、路径与隐私
        │   └── editing-standard.md   # 语义精剪、停顿气口、配乐、响度、失败恢复
        ├── assets/
        │   ├── production_config.example.json   # 配置模板
        │   ├── semantic_cuts.example.json       # 空剪辑清单
        │   ├── chapters.example.json            # 章节模板
        │   └── shownotes.example.md             # 五段式 Shownotes 模板
        └── scripts/
            ├── podcast_pipeline.py   # analyze / render / chapters
            ├── validate_release.py   # 成片质检
            └── requirements.txt
```

## 隐私与版权

仓库里没有任何录音、配乐或剧集数据，只有脚本、空模板和规则文本。你的音频、转写和成片只留在本机。配乐请使用自己创作、已获授权或许可明确的素材，并按要求在 Shownotes 里署名。

## 贡献

欢迎提 Issue 和 PR。改剪辑规则时，请同步更新 `references/editing-standard.md` 或 `references/configuration.md`，让文档和 `scripts/podcast_pipeline.py` 的实际行为保持一致；改脚本后至少用一段合成语音走通 `analyze → render → validate`。

## License

[PolyForm Noncommercial 1.0.0](../../LICENSE)：允许个人学习、研究、爱好项目及其他非商业用途；商业使用、集成进付费产品或服务以及转售需另行取得作者授权。商业授权请在 GitHub 提一个标题为 `Commercial License Inquiry` 的 Issue，或通过 GitHub [@dancingj](https://github.com/dancingj) / X [@bensenjiang](https://x.com/bensenjiang) 联系 Benson Jiang。
