#!/usr/bin/env python3
"""Validate an exported podcast file and write a reproducible QC report."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--ffmpeg", default="")
    parser.add_argument("--ffprobe", default="")
    parser.add_argument("--target-i", type=float, default=-16.0)
    parser.add_argument("--target-tp", type=float, default=-1.5)
    args = parser.parse_args()

    source = Path(args.input).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    ffmpeg = args.ffmpeg or shutil.which("ffmpeg")
    ffprobe = args.ffprobe or shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise RuntimeError(
            "找不到 FFmpeg 或 FFprobe。请先安装（macOS: brew install ffmpeg；"
            "Ubuntu/Debian: sudo apt install ffmpeg；Windows: winget install Gyan.FFmpeg），"
            "或用 --ffmpeg / --ffprobe 传入可执行文件绝对路径。"
        )

    probe = json.loads(run([
        ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(source)
    ]).stdout)
    duration = float(probe["format"]["duration"])
    decoded = run([ffmpeg, "-v", "error", "-i", str(source), "-f", "null", "-"])
    loudness = run([
        ffmpeg, "-hide_banner", "-i", str(source), "-filter_complex", "ebur128=peak=true", "-f", "null", "-"
    ]).stderr
    integrated_values = re.findall(r"I:\s*(-?[0-9.]+) LUFS", loudness)
    peak_values = re.findall(r"Peak:\s*(-?[0-9.]+) dBFS", loudness)
    lra_values = re.findall(r"LRA:\s*(-?[0-9.]+) LU", loudness)
    integrated = float(integrated_values[-1]) if integrated_values else None
    true_peak = float(peak_values[-1]) if peak_values else None
    lra = float(lra_values[-1]) if lra_values else None

    silence = run([
        ffmpeg, "-hide_banner", "-i", str(source), "-af", "silencedetect=noise=-55dB:d=2",
        "-f", "null", "-"
    ]).stderr
    starts = [float(value) for value in re.findall(r"silence_start:\s*(-?[0-9.]+)", silence)]
    ends = [float(value) for value in re.findall(r"silence_end:\s*(-?[0-9.]+)", silence)]
    silences = []
    for index, start in enumerate(starts):
        end = ends[index] if index < len(ends) else duration
        silences.append({"start": start, "end": end, "duration": end - start})
    unexpected_silences = [item for item in silences if not (item["start"] >= duration - 8 and item["end"] >= duration - 0.5)]

    audio = next((stream for stream in probe["streams"] if stream["codec_type"] == "audio"), {})
    checks = {
        "full_decode": not decoded.stderr.strip(),
        "duration_positive": duration > 0,
        "stereo_48k_mp3": audio.get("codec_name") == "mp3" and audio.get("sample_rate") == "48000" and audio.get("channels") == 2,
        "loudness_near_target": integrated is not None and abs(integrated - args.target_i) <= 1.0,
        "true_peak_safe": true_peak is not None and true_peak <= args.target_tp + 0.5,
        "no_unexpected_long_silence": not unexpected_silences
    }
    report = {
        "file": str(source), "duration": duration, "format": probe["format"], "audio_stream": audio,
        "integrated_lufs": integrated, "true_peak_dbtp": true_peak, "lra_lu": lra,
        "silences": silences, "unexpected_silences": unexpected_silences,
        "checks": checks, "passed": all(checks.values()),
        "note": "自动质检不能替代切口回听；片尾设计淡出会单独识别，不默认视为错误。"
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "checks": checks, "report": str(output)}, ensure_ascii=False, indent=2))
    if not report["passed"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
