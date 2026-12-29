#!/usr/bin/env python3
"""Deterministic podcast editing helpers. ASR proposes timestamps; a human reviews cuts."""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 48000
CHANNELS = 2
# 中文转写默认带上简体提示词，避免 faster-whisper 在简体 / 繁体之间随机输出
DEFAULT_ZH_PROMPT = "以下是普通话播客节目，请用简体中文转写。"


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def run_checked(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")


def executable(value: str, name: str) -> str:
    if value:
        return value
    found = shutil.which(name)
    if not found:
        raise RuntimeError(
            f"找不到 {name}。请先安装 FFmpeg（macOS: brew install ffmpeg；"
            f"Ubuntu/Debian: sudo apt install ffmpeg；Windows: winget install Gyan.FFmpeg），"
            f"或在配置的 ffmpeg / ffprobe 字段填入可执行文件绝对路径。"
        )
    return found


def probe_duration(ffprobe: str, path: Path) -> float:
    result = run_checked([
        ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)
    ])
    return float(json.loads(result.stdout)["format"]["duration"])


def decode(ffmpeg: str, source: Path, work: Path, stereo: bool = True) -> None:
    work.mkdir(parents=True, exist_ok=True)
    run_checked([
        ffmpeg, "-hide_banner", "-y", "-i", str(source), "-vn", "-acodec", "pcm_s16le",
        "-ar", str(SR), "-ac", str(CHANNELS), str(work / "original.wav")
    ])
    run_checked([
        ffmpeg, "-hide_banner", "-y", "-i", str(source), "-vn", "-acodec", "pcm_s16le",
        "-ar", "16000", "-ac", "1", str(work / "analysis16k.wav")
    ])
    if not stereo:
        return


def transcribe(source: Path, work: Path, model_name: str, language: str | None, local_only: bool,
               initial_prompt: str | None = None) -> None:
    from faster_whisper import WhisperModel
    from faster_whisper.vad import VadOptions

    audio, _ = sf.read(work / "analysis16k.wav", dtype="float32")
    model = WhisperModel(
        model_name, device="cpu", compute_type="int8", cpu_threads=4, local_files_only=local_only
    )
    vad = VadOptions(
        threshold=0.45, min_speech_duration_ms=250, max_speech_duration_s=float("inf"),
        min_silence_duration_ms=250, speech_pad_ms=400
    )
    segments, info = model.transcribe(
        audio, language=language or None, beam_size=3,
        condition_on_previous_text=False, word_timestamps=True,
        vad_filter=True, vad_parameters=vad, initial_prompt=initial_prompt or None
    )
    output = {"language": info.language, "duration": info.duration, "segments": []}
    # Whisper 对中文会随机输出繁体；zh 时用 OpenCC 统一转成简体（比提示词在全长音频上更稳）
    converter = None
    if (language or info.language or "").lower().startswith("zh"):
        try:
            from opencc import OpenCC
            converter = OpenCC("t2s")
        except ImportError:
            print("提示：未安装 opencc-python-reimplemented，中文转写可能夹杂繁体；"
                  "执行 pip install -r scripts/requirements.txt 后再跑即可自动转简体。")
    lines = []
    for segment in segments:
        words = [
            {"start": word.start, "end": word.end,
             "word": converter.convert(word.word) if converter else word.word}
            for word in (segment.words or []) if word.start is not None and word.end is not None
        ]
        text = converter.convert(segment.text) if converter else segment.text
        output["segments"].append({
            "id": segment.id, "start": segment.start, "end": segment.end,
            "text": text, "words": words
        })
        lines.append(f"[{segment.start:9.2f} --> {segment.end:9.2f}] {text.strip()}")
    save_json(work / "transcript_words.json", output)
    (work / "segments.txt").write_text("\n".join(lines), encoding="utf-8")


def detect_gaps(work: Path, analysis: Path, prefix: str, pause_config: dict) -> None:
    from faster_whisper.vad import get_speech_timestamps

    audio, sample_rate = sf.read(analysis, dtype="float32")
    speech = get_speech_timestamps(
        audio=audio, sampling_rate=sample_rate,
        threshold=pause_config.get("threshold", 0.45),
        min_speech_duration_ms=250,
        min_silence_duration_ms=pause_config.get("min_silence_duration_ms", 250),
        speech_pad_ms=pause_config.get("speech_pad_ms", 400),
        max_speech_duration_s=float("inf")
    )
    pairs = []
    cursor = 0
    for item in speech:
        if item["start"] > cursor:
            pairs.append({"start": cursor, "end": item["start"]})
        cursor = item["end"]
    if cursor < len(audio):
        pairs.append({"start": cursor, "end": len(audio)})

    detailed = []
    for item in pairs:
        start, end = item["start"], item["end"]
        segment = audio[start:end]
        duration = (end - start) / sample_rate
        rms = float(np.sqrt(np.mean(segment ** 2))) if len(segment) else 0.0
        breath_db = None
        if rms > 1e-4:
            envelope = np.convolve(segment ** 2, np.ones(160) / 160, mode="same")
            breath_db = float(10 * np.log10(np.mean(envelope[envelope > 0]) + 1e-15))
        detailed.append({
            **item, "start_sec": start / sample_rate, "end_sec": end / sample_rate,
            "duration": duration, "rms_db": 20 * np.log10(rms + 1e-12),
            "breath_db": breath_db
        })
    save_json(work / f"{prefix}_gap_pairs.json", pairs)
    save_json(work / f"{prefix}_gaps.json", {"speech": speech, "gaps": detailed})


def load_words(work: Path) -> list[dict]:
    path = work / "transcript_words.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return [word for segment in data.get("segments", []) for word in segment.get("words", [])]


def load_and_validate_cuts(path: Path, duration: float) -> list[dict]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    cuts = []
    previous_end = 0.0
    for index, item in enumerate(raw):
        start, end = float(item["start"]), float(item["end"])
        if not (0 <= start < end <= duration):
            raise ValueError(f"第 {index + 1} 个切口越界或顺序错误：{start}–{end} / {duration}")
        if start < previous_end:
            raise ValueError("semantic_cuts.json 必须按时间排序，且切口不能重叠。")
        cuts.append({"start": start, "end": end, "reason": item.get("reason", "")})
        previous_end = end
    return cuts


def apply_semantic_cuts(source: Path, cuts: list[dict], work: Path, crossfade_ms: int = 25) -> None:
    audio, sample_rate = sf.read(source, dtype="int16", always_2d=True)
    duration = len(audio) / sample_rate
    crossfade = int(sample_rate * crossfade_ms / 1000)
    cursor = 0
    total_removed = 0
    resolved = []
    for cut in cuts:
        start, end = int(cut["start"] * sample_rate), int(cut["end"] * sample_rate)
        fade = min(crossfade, max(0, start - cursor), len(audio) - end)
        keep_start = max(cursor, start - fade)
        keep_end = end + fade
        if keep_start < cursor:
            raise ValueError("切口之间的交叉淡化区域重叠，请扩大切口间距。")
        cut.update({
            "start_sample": start, "end_sample": end, "keep_start": keep_start,
            "keep_end": keep_end, "fade": fade, "removed_before": total_removed
        })
        total_removed += end - start
        resolved.append(cut)
        cursor = end

    chunks = []
    cursor = 0
    for cut in resolved:
        left = audio[cursor:cut["start_sample"]].astype(np.float32)
        fade = cut["fade"]
        if fade:
            left_base = audio[cursor:cut["keep_start"]].astype(np.float32)
            left_tail = audio[cut["keep_start"]:cut["start_sample"]].astype(np.float32)
            right_head = audio[cut["end_sample"]:cut["keep_end"]].astype(np.float32)
            ramp = np.linspace(0, 1, fade, endpoint=False, dtype=np.float32)[:, None]
            blended = left_tail * (1 - ramp) + right_head * ramp
            chunks.extend([left_base, blended])
            cursor = cut["keep_end"]
        else:
            chunks.append(left)
            cursor = cut["end_sample"]
    chunks.append(audio[cursor:].astype(np.float32))
    output = np.concatenate(chunks) if chunks else np.zeros((0, CHANNELS), dtype=np.float32)
    sf.write(work / "semantic_edit.wav", np.clip(output, -32768, 32767).astype(np.int16), sample_rate)
    save_json(work / "semantic_cuts.resolved.json", {
        "source_duration": duration, "semantic_duration": len(output) / sample_rate,
        "cuts": resolved, "crossfade_ms": crossfade_ms
    })

    words = []
    for word in load_words(work):
        start = map_original(word["start"], resolved, fade_samples=crossfade, sample_rate=sample_rate)
        end = map_original(word["end"], resolved, fade_samples=crossfade, sample_rate=sample_rate)
        if start is not None and end is not None and end > start:
            words.append({**word, "start": start, "end": end})
    save_json(work / "semantic_words.json", words)


def map_original(value: float, cuts: list[dict], fade_samples: int, sample_rate: int):
    removed = 0.0
    for cut in cuts:
        overlap = cut.get("fade", fade_samples) / sample_rate
        if cut["start"] <= value < cut["end"]:
            return None
        if value >= cut["end"]:
            removed += cut["end"] - cut["start"] + overlap
        else:
            break
    return value - removed


def same_context(start: float, end: float, words: list[dict]) -> bool:
    previous = next((word for word in reversed(words) if word["end"] <= start + 0.08), None)
    following = next((word for word in words if word["start"] >= end - 0.08), None)
    if not previous or not following:
        return False
    left = re.sub(r"[\s，。！？、；：,.!?;:'\"（）()【】《》…—-]+$", "", previous["word"])
    right = re.sub(r"^[\s，。！？、；：,.!?;:'\"（）()【】《》…—-]+", "", following["word"])
    return bool(left and right)


def compress_pauses(work: Path, pause: dict) -> None:
    pairs = json.loads((work / "semantic_gap_pairs.json").read_text(encoding="utf-8"))
    details = json.loads((work / "semantic_gaps.json").read_text(encoding="utf-8"))["gaps"]
    semantic, sample_rate = sf.read(work / "semantic_edit.wav", dtype="int16", always_2d=True)
    original_path = work / "original.wav"
    room_bank = np.zeros((0, CHANNELS), dtype=np.float32)
    if original_path.exists():
        original, _ = sf.read(original_path, dtype="int16", always_2d=True)
        raw_path = work / "raw_gaps.json"
        raw_details = json.loads(raw_path.read_text(encoding="utf-8"))["gaps"] if raw_path.exists() else []
        candidates = []
        for item in raw_details:
            if item["duration"] >= 1.0 and item["rms_db"] < pause.get("noise_threshold_db", -62):
                start = int(item["start"] / 16000.0 * sample_rate + 0.10 * sample_rate)
                end = int(item["end"] / 16000.0 * sample_rate - 0.10 * sample_rate)
                if end > start and start < len(original) and end <= len(original):
                    candidates.append(original[start:end].astype(np.float32))
        if candidates:
            room_bank = np.concatenate(candidates)

    words_path = work / "semantic_words.json"
    words = json.loads(words_path.read_text(encoding="utf-8")) if words_path.exists() else []
    crossfade = int(sample_rate * pause.get("crossfade_ms", 25) / 1000)
    min_gap = pause.get("min_gap", 0.24)
    pieces = []
    piece_sources = []
    plan = []
    cursor = 0

    for index, gap in enumerate(pairs):
        # pairs 来自 semantic16k.wav（16kHz），需换算到 semantic_edit.wav 的实际采样率
        scale = sample_rate / 16000.0
        start_sample = int(round(gap["start"] * scale))
        end_sample = int(round(gap["end"] * scale))
        start, end = start_sample / sample_rate, end_sample / sample_rate
        duration = end - start
        pieces.append(semantic[cursor:start_sample])
        piece_sources.append({"kind": "speech", "start_sample": cursor, "end_sample": start_sample})
        is_pause = same_context(start, end, words)
        breath = details[index].get("breath_db")
        breathy = bool(breath is not None and breath > pause.get("chest_breath_threshold_db", -57))
        keep = duration
        action = "keep"

        if duration >= min_gap:
            if duration >= 4:
                keep, action = (0.42 if is_pause else 0.9), "compress_long_pause"
            elif duration >= 2:
                keep, action = 0.52, "compress_pause"
            elif duration >= 0.75:
                keep, action = 0.32, "shorten_pause"
            elif breathy:
                if duration < 0.45:
                    keep, action = (0.16 if is_pause else 0.20), "soften_breath"
                else:
                    keep, action = (0.24 if is_pause else 0.30), "soften_breath"

        output = semantic[start_sample:end_sample].astype(np.float32)
        n_keep = int(keep * sample_rate)
        if action != "keep" and len(output) > n_keep:
            # 对称保留停顿首尾，使总长度精确等于 keep（首尾各留一半，均落在 VAD pad 静音内）
            head_n = n_keep // 2
            tail_n = n_keep - head_n
            output = np.concatenate([output[:head_n], output[len(output) - tail_n:]], axis=0)
        elif action != "keep" and len(output) < n_keep and len(room_bank):
            needed = n_keep - len(output)
            repeats = math.ceil(needed / len(room_bank))
            replacement = np.tile(room_bank, (repeats, 1))[:needed]
            output = np.concatenate([output, replacement])

        fade = min(crossfade, len(output) // 2, max(0, len(pieces[-1]) // 2))
        if fade and action != "keep":
            ramp = np.linspace(0, 1, fade, endpoint=False, dtype=np.float32)[:, None]
            output[:fade] = pieces[-1][-fade:] * (1 - ramp) + output[:fade] * ramp
            pieces[-1] = pieces[-1][:-fade]
        pieces.append(output)
        piece_sources.append({"kind": "gap", "start_sample": start_sample, "end_sample": end_sample})
        plan.append({"start": start, "end": end, "duration": duration, "keep": keep, "action": action})
        cursor = end_sample

    pieces.append(semantic[cursor:])
    piece_sources.append({"kind": "speech", "start_sample": cursor, "end_sample": len(semantic)})
    output = np.concatenate(pieces)
    speech_mapping = []
    output_cursor = 0
    for piece, source_info in zip(pieces, piece_sources):
        if source_info["kind"] == "speech" and len(piece):
            speech_mapping.append({
                "semantic_start": source_info["start_sample"] / sample_rate,
                "semantic_end": source_info["start_sample"] / sample_rate + len(piece) / sample_rate,
                "output_start": output_cursor / sample_rate,
                "output_end": (output_cursor + len(piece)) / sample_rate
            })
        output_cursor += len(piece)
    sf.write(work / "voice_clean.wav", np.clip(output, -32768, 32767).astype(np.int16), sample_rate)
    save_json(work / "pause_plan.json", {
        "sample_rate": sample_rate, "pauses": plan,
        "speech_mapping": speech_mapping, "output_duration": len(output) / sample_rate
    })


def normalize_voice(ffmpeg: str, work: Path, output: dict) -> None:
    source = work / "voice_clean.wav"
    target = work / "voice_master.wav"
    i, tp, lra = output.get("i", -16), output.get("tp", -1.5), output.get("lra", 11)
    loudnorm = f"loudnorm=I={i}:TP={tp}:LRA={lra}:print_format=json"
    measured = run_checked([ffmpeg, "-hide_banner", "-i", str(source), "-af", loudnorm, "-f", "null", "-"])
    match = re.search(r'\{\s*"input_i"[\s\S]*?\}', measured.stderr)
    if not match:
        raise RuntimeError("无法读取 loudnorm 第一阶段测量结果。")
    stats = json.loads(match.group(0))
    correction = (
        f"loudnorm=I={i}:TP={tp}:LRA={lra}:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=false:print_format=summary"
    )
    run_checked([
        ffmpeg, "-hide_banner", "-y", "-i", str(source), "-af", correction,
        "-ar", str(output.get("sample_rate", SR)), "-ac", "2", "-c:a", "pcm_s24le", str(target)
    ])


def music_end(ffmpeg: str, ffprobe: str, path: Path, trim: bool) -> float:
    duration = probe_duration(ffprobe, path)
    if not trim:
        return duration
    result = run_checked([
        ffmpeg, "-hide_banner", "-i", str(path), "-af", "silencedetect=noise=-55dB:d=2",
        "-f", "null", "-"
    ])
    starts = [float(value) for value in re.findall(r"silence_start:\s*([0-9.]+)", result.stderr)]
    ends = [float(value) for value in re.findall(r"silence_end:\s*([0-9.]+)", result.stderr)]
    if starts and ends and abs(ends[-1] - duration) < 0.30 and ends[-1] - starts[-1] >= 2:
        return starts[-1]
    return duration


def mix_music(ffmpeg: str, ffprobe: str, work: Path, config: dict) -> float:
    voice = work / "voice_master.wav"
    target = work / "mix_master.wav"
    voice_duration = probe_duration(ffprobe, voice)
    music = config["music"]
    if not music["enabled"]:
        shutil.copyfile(voice, target)
        return voice_duration

    raw_path = str(music.get("path", "")).strip()
    if not raw_path:
        raise ValueError("已启用配乐但 music.path 为空；请填入有权使用的本地音乐文件路径，或把 music.enabled 设为 false。")
    music_path = Path(raw_path).expanduser().resolve()
    if not music_path.exists():
        raise FileNotFoundError(f"配乐不存在：{music_path}")
    end = music_end(ffmpeg, ffprobe, music_path, music.get("trim_trailing_silence", True))
    intro_duration = min(float(music.get("intro_duration", 18)), end)
    outro_duration = min(float(music.get("outro_duration", 18)), end)
    tail = float(music.get("tail_after_voice", 5))
    outro_start = max(0.0, end - outro_duration)
    delay = max(0.0, voice_duration - (outro_duration - tail))
    total = voice_duration + tail
    fade_in = min(float(music.get("fade_in", 2.8)), intro_duration)
    fade_out = min(float(music.get("fade_out", 3)), outro_duration)
    fade_out_start = max(0.0, outro_duration - fade_out)
    gain = float(music.get("gain", 0.22))
    delay_ms = int(round(delay * 1000))

    filter_graph = f"""
[1:a]atrim=start=0:end={intro_duration:.6f},asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,afade=t=in:st=0:d={fade_in:.6f}[intro];
[1:a]atrim=start={outro_start:.6f}:end={end:.6f},asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,afade=t=in:st=0:d=0.35,afade=t=out:st={fade_out_start:.6f}:d={fade_out:.6f}[outro];
[outro]adelay={delay_ms}:all=1[outd];
[intro][outd]amix=inputs=2:duration=longest:normalize=0,volume={gain}[music];
[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,apad=whole_dur={total:.6f},atrim=end={total:.6f}[side];
[music][side]sidechaincompress=threshold=0.001:ratio=20:attack=1:release=1200:makeup=1:mix=1[duck];
[0:a][duck]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.840895:level=0,atrim=end={total:.6f},aresample=48000,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[out]
""".strip()
    filter_path = work / "mix_filter.txt"
    filter_path.write_text(filter_graph, encoding="utf-8")
    run_checked([
        ffmpeg, "-hide_banner", "-y", "-i", str(voice), "-i", str(music_path),
        "-filter_complex_script", str(filter_path), "-map", "[out]",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(target)
    ])
    save_json(work / "music_plan.json", {
        "source": str(music_path), "music_end": end, "intro_duration": intro_duration,
        "outro_source_start": outro_start, "outro_duration": outro_duration,
        "outro_delay": delay, "tail_after_voice": tail, "total_duration": total
    })
    return total


def encode_mp3(ffmpeg: str, work: Path, output_dir: Path, config: dict) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "episode.mp3"
    metadata = []
    for key in ("title", "artist", "album"):
        value = config.get("metadata", {}).get(key, "")
        if value:
            metadata.extend(["-metadata", f"{key}={value}"])
    bitrate = config.get("output", {}).get("bitrate", "192k")
    run_checked([
        ffmpeg, "-hide_banner", "-y", "-i", str(work / "mix_master.wav"),
        *metadata, "-ar", str(config.get("output", {}).get("sample_rate", SR)), "-ac", "2",
        "-c:a", "libmp3lame", "-b:a", bitrate, str(target)
    ])
    return target


def map_chapters(work: Path, chapters_path: Path, output_path: Path) -> None:
    chapters = json.loads(chapters_path.read_text(encoding="utf-8"))
    cut_data = json.loads((work / "semantic_cuts.resolved.json").read_text(encoding="utf-8"))
    pause_plan = json.loads((work / "pause_plan.json").read_text(encoding="utf-8"))
    mapping = pause_plan["speech_mapping"]
    results = []
    for chapter in chapters:
        original = float(chapter["original"])
        semantic = map_original(original, cut_data["cuts"], int(48000 * cut_data["crossfade_ms"] / 1000), 48000)
        if semantic is None:
            raise ValueError(f"章节 {chapter.get('part')} 落在被删除区间，请重新选择原录音章节起点。")
        final = None
        for item in mapping:
            if item["semantic_start"] <= semantic <= item["semantic_end"]:
                final = item["output_start"] + semantic - item["semantic_start"]
                break
        if final is None:
            if not mapping:
                final = semantic
            else:
                nearest = min(
                    mapping,
                    key=lambda item: min(
                        abs(semantic - item["semantic_start"]), abs(semantic - item["semantic_end"])
                    )
                )
                final = nearest["output_start"] if semantic < nearest["semantic_start"] else nearest["output_end"]
        seconds = int(round(final))
        results.append({
            **chapter, "original_seconds": original, "semantic_seconds": semantic,
            "timestamp_seconds": final, "timestamp": f"{seconds // 60:02d}:{seconds % 60:02d}"
        })
    save_json(output_path, results)


def command_analyze(args) -> None:
    work = Path(args.work_dir).expanduser().resolve()
    ffmpeg = executable(args.ffmpeg, "ffmpeg")
    decode(ffmpeg, Path(args.input).expanduser().resolve(), work)
    if not args.skip_transcribe:
        language = None if args.language in ("", "auto") else args.language
        prompt = args.initial_prompt
        if prompt is None and language == "zh":
            prompt = DEFAULT_ZH_PROMPT
        transcribe(Path(args.input), work, args.model, language, args.local_files_only, prompt)
    detect_gaps(work, work / "analysis16k.wav", "raw", {
        "threshold": args.threshold, "min_silence_duration_ms": 250, "speech_pad_ms": 400
    })
    print(f"分析完成：{work}")
    print(f"下一步：阅读 {work / 'segments.txt'} 与 {work / 'transcript_words.json'}，"
          f"创建 semantic_cuts.json（没有要删的就写 []）。")


def command_render(args) -> None:
    work = Path(args.work_dir).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    music_enabled = config.get("music", {}).get("enabled")
    if music_enabled is None:
        raise ValueError("music.enabled 尚未决定；请先设为 true 或 false。")
    pause_config = config.get("pause", {})
    ffmpeg = executable(config.get("ffmpeg", ""), "ffmpeg")
    ffprobe = executable(config.get("ffprobe", ""), "ffprobe")
    source = Path(args.input).expanduser().resolve()
    if not (work / "original.wav").exists() or not (work / "analysis16k.wav").exists():
        decode(ffmpeg, source, work)
    if not (work / "raw_gaps.json").exists():
        detect_gaps(work, work / "analysis16k.wav", "raw", pause_config)
    duration = probe_duration(ffprobe, work / "original.wav")
    cuts = load_and_validate_cuts(Path(args.cuts), duration)
    apply_semantic_cuts(work / "original.wav", cuts, work, pause_config.get("crossfade_ms", 25))
    run_checked([
        ffmpeg, "-hide_banner", "-y", "-i", str(work / "semantic_edit.wav"),
        "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", str(work / "semantic16k.wav")
    ])
    detect_gaps(work, work / "semantic16k.wav", "semantic", pause_config)
    compress_pauses(work, pause_config)
    normalize_voice(ffmpeg, work, config.get("output", {}))
    duration = mix_music(ffmpeg, ffprobe, work, config)
    target = encode_mp3(ffmpeg, work, output_dir, config)
    actual_duration = probe_duration(ffprobe, target)
    if abs(actual_duration - duration) > 0.20:
        raise RuntimeError(f"成片时长 {actual_duration:.3f}s 与计划 {duration:.3f}s 不一致，请检查混音时长策略。")
    save_json(output_dir / "render_manifest.json", {
        "source": str(source), "output": str(target), "duration": actual_duration,
        "semantic_cuts": len(cuts), "music_enabled": bool(music_enabled)
    })
    print(f"发布文件：{target}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser("analyze", help="解码、词级转写和 VAD 分析")
    analyze_parser.add_argument("--input", required=True)
    analyze_parser.add_argument("--work-dir", required=True)
    analyze_parser.add_argument("--language", default="auto", help="语言代码，如 zh / en；auto 表示自动检测（默认）")
    analyze_parser.add_argument("--model", default="small")
    analyze_parser.add_argument("--initial-prompt", default=None,
                                help="可选转写提示词；zh 默认自动带简体中文提示词，传空字符串可关闭")
    analyze_parser.add_argument("--ffmpeg", default="")
    analyze_parser.add_argument("--threshold", type=float, default=0.45)
    analyze_parser.add_argument("--local-files-only", action="store_true")
    analyze_parser.add_argument("--skip-transcribe", action="store_true")
    analyze_parser.set_defaults(func=command_analyze)

    render_parser = subparsers.add_parser("render", help="语义剪辑、停顿处理、配乐和 MP3 导出")
    render_parser.add_argument("--input", required=True)
    render_parser.add_argument("--work-dir", required=True)
    render_parser.add_argument("--cuts", required=True)
    render_parser.add_argument("--config", required=True)
    render_parser.add_argument("--output-dir", required=True)
    render_parser.set_defaults(func=command_render)

    chapters_parser = subparsers.add_parser("chapters", help="把原录音章节映射到最终人声时间轴")
    chapters_parser.add_argument("--work-dir", required=True)
    chapters_parser.add_argument("--chapters", required=True)
    chapters_parser.add_argument("--output", required=True)
    chapters_parser.set_defaults(func=lambda args: map_chapters(
        Path(args.work_dir).expanduser().resolve(), Path(args.chapters).expanduser().resolve(),
        Path(args.output).expanduser().resolve()
    ))
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
