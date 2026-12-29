---
name: jds-podcast-post-production
description: 播客录音后期、精剪与发布流程。用户要求剪辑播客、去除气口/口误/无效重复/长停顿、修复语义不连贯、转写录音、生成智能纪要或 Shownotes、添加片头片尾配乐与淡入淡出、统一响度、输出可发布 MP3，或说“像上次一样剪播客”时使用。支持中文或英文单人口播与访谈，支持本地音频和已授权的音频 URL；不用于音乐创作、实时同传或单纯录音。
version: 1.0.1
author: jds
---

# Podcast Post Production

把原始播客录音制作成可发布成片，并交付时间戳准确的 Shownotes、逐字稿及可选智能纪要。保留说话人的观点、语气与人格，不用 AI 补音掩盖剪辑，也不把原始录音或配乐打包进公开 Skill。

## 核心原则

- 保留原文件，只在工作目录创建中间产物，在项目目录保存最终交付物。
- 区分正常强调、幽默停顿与真正口误；不确定时保留，不因 ASR 文本重复就直接删除。
- 不擅自改写观点，不擅自生成配音。用户需要补录或配音时，先取得文本、时间码和音色授权。
- 先完成语义剪辑，再重新运行 VAD；不要沿用原录音的气口位置。
- 保留自然房间底噪，避免把间隔替换成生硬的数字静音。
- Shownotes 使用最终成片时间轴，不直接复制原录音或云端章节时间。
- 最终质检必须针对导出的 MP3，而不只检查 WAV 母带。

## 1. 确认本期配置

从附件、当前对话和已有用户偏好解析以下项目；只有缺失且会明显改变成片时才询问：

1. 原始音频路径或 URL、期望输出目录。
2. 剪辑级别：仅清理停顿，还是包含口误、重说、半截话与无效转场的语义精剪。
3. 是否需要配乐。取得音乐文件、使用授权和署名方式；未明确时不要自行下载歌曲替代用户素材。
4. 是否需要补录或配音。默认不生成；如需配音，先明确插入位置、文本、音色和授权。
5. 是否沿用既有 Shownotes 格式、频道问候、结尾语和章节风格。
6. 需要哪些配套文件：完整原始逐字稿、发布版文字稿、智能纪要、剪辑报告。

若用户说“像上次一样”，复用当前对话已验证的配置；新录音仍需重新转写、审查和计算时间轴。复制 `assets/production_config.example.json` 为本期配置。`music.enabled: null` 表示尚未决定，渲染前必须解析为 `true` 或 `false`。

详细选项见 `references/configuration.md`。剪辑审美和质量底线见 `references/editing-standard.md`。

## 2. 预检与分析

环境准备：Python ≥ 3.9、FFmpeg 与 FFprobe（缺 FFmpeg 时 macOS 用 `brew install ffmpeg`，Ubuntu/Debian 用 `sudo apt install ffmpeg`，Windows 用 `winget install Gyan.FFmpeg`，或把可执行文件绝对路径写入配置的 `ffmpeg` / `ffprobe` 字段），再执行 `pip install -r scripts/requirements.txt`。首次转写会下载 faster-whisper 模型（`small` 约 464 MB），国内网络可先设置环境变量 `HF_ENDPOINT=https://hf-mirror.com`。

以下所有命令都在 Skill 根目录（`SKILL.md` 所在目录）执行，或把 `scripts/…` 改成绝对路径。本期配置、剪辑清单和输出建议放在用户项目目录下的独立文件夹（如 `ep12/`），不要写进 Skill 目录。

工具需要 URL 而附件只有本地路径时，先上传；工具接受本地路径时不要重复上传。

```bash
python scripts/podcast_pipeline.py analyze --input "录音.m4a" --work-dir "work" --language zh --model small
```

`--language` 默认 `auto` 自动检测；中文节目建议显式传 `zh`（脚本会自动附上“请用简体中文转写”的提示词，并用 OpenCC 统一做繁转简），英文节目传 `en`。可用 `--initial-prompt` 自定义专有名词提示词。

该命令生成：

- `original.wav`：48 kHz 双声道剪辑用音轨。
- `analysis16k.wav`：16 kHz 单声道分析音轨。
- `transcript_words.json` 与 `segments.txt`：带词级时间的 ASR 结果。
- `raw_gap_pairs.json` 与 `raw_gaps.json`：原始停顿及电平信息。

本地词级 ASR 是剪辑时间基准。云端转写或智能纪要可用于校正专有名词、理解章节和生成纪要，但不能替代词级时间轴。转写文本可能含识别错误，发布前修正明显错误，不虚构没听到的内容。

## 3. 制作语义剪辑清单

审读完整转写，创建 `semantic_cuts.json`：

```json
[
  {"start": 491.81, "end": 495.70, "reason": "删除未说完整的半截句，保留后一次完整表达"}
]
```

使用原始录音秒数。优先处理：明确重说、词内卡顿、无信息语气词、未完成的起句、整句无效重复和不通顺的过渡。保留有意的排比、情绪停顿、笑点和人物例子。词语级剪辑使用词级时间戳缩小范围，不删除整个语义段。

时间不足时，优先给出高置信度清单，不进行大范围“自动润色”。

## 4. 渲染人声与配乐

```bash
python scripts/podcast_pipeline.py render \
  --input "录音.m4a" \
  --work-dir "work" \
  --cuts "semantic_cuts.json" \
  --config "production_config.json" \
  --output-dir "release"
```

渲染顺序固定为：语义剪辑 → 映射剩余词级时间 → 重新 VAD → 收紧停顿与柔化气口 → 响度规范化 → 配乐与闪避 → MP3 导出。

无配乐时也会完成人声、响度和 MP3 输出。启用配乐时，脚本自动处理原曲末尾长静音，人声下闪避音乐，并关闭限制器自动补偿，防止响度被意外推高。

## 5. 生成最终章节与文字配套

从转写中选出原录音章节起点，参照 `assets/chapters.example.json` 创建 `chapters.json`，再运行：

```bash
python scripts/podcast_pipeline.py chapters \
  --work-dir "work" \
  --chapters "chapters.json" \
  --output "release/chapter_timeline.json"
```

用输出的 `timestamp` 编写 Shownotes。若用户提供了既有样式，只模仿结构、语气和章节粒度，不复制旧期内容。五段式模板见 `assets/shownotes.example.md`。

完整原始逐字稿必须注明“时间戳对应原始录音，保留原始口语与口误”；发布版文字稿则必须匹配实际保留下来的内容。智能纪要若由外部工具生成，作为独立产物交付，不把它冒充发布版逐字稿。

## 6. 质检与交付

```bash
python scripts/validate_release.py --input "release/episode.mp3" --output "release/qc_report.json"
```

任一项不达标时脚本以退出码 2 结束。此时先读 `qc_report.json` 里的 `checks` 定位原因并修复重跑，不要把未通过的成片交付出去。

至少确认：

- 完整解码成功，编码、采样率、声道和码率符合配置。
- 综合响度约为 -16 LUFS，真峰值不高于约 -1.5 dBTP。
- 片头可听见音乐淡入，人声清楚，片尾有真实音乐尾韵并淡出。
- 若人声结束后整段尾韵都被检测为静音，检查原曲尾部静音和截取点。
- 不存在异常长静音、爆音、错接或章节明显偏移。
- 抽查每个语义切口的上下文，不能只依赖“脚本运行成功”。

最终交付：含音乐或无音乐发布版 MP3、最终 Shownotes、逐字稿、可选智能纪要和 `qc_report.json`。不要交付 WAV、VAD 数据、模型缓存或临时清单，除非用户明确要求工程文件。
