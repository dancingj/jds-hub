#!/usr/bin/env python3
"""check_svg.py — sanity-check inline SVG figures inside HTML files.

Standard library only. Works on any HTML file that contains inline <svg> blocks
(or a single .svg file). Designed for jds-explain figures but generic enough for
any 720-wide card diagrams.

Usage:
    python check_svg.py <file-or-directory> [more paths ...]

Checks
  ERROR  <svg> has no parseable viewBox
  ERROR  a <text> falls outside the viewBox (estimated glyph box)
  ERROR  a <text> whose anchor point sits inside a <rect> overflows that rect
         (the smallest enclosing rect is used as the container)
  ERROR  duplicate element id in the same file (e.g. arrow marker reused)
  WARN   <svg> misses role="img" or aria-label

Exit code: 0 when no ERROR, 1 otherwise.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SVG_RE = re.compile(r"<svg\b([^>]*)>(.*?)</svg>", re.S | re.I)
TEXT_RE = re.compile(r"<text\b([^>]*)>(.*?)</text>", re.S | re.I)
RECT_RE = re.compile(r"<rect\b([^>]*?)/?>", re.S | re.I)
ATTR_RE = re.compile(r'([\w:-]+)\s*=\s*"([^"]*)"')
ID_RE = re.compile(r'\bid\s*=\s*"([^"]+)"')
VIEWBOX_RE = re.compile(r'viewBox\s*=\s*"([^"]+)"')
TAG_RE = re.compile(r"<[^>]+>")


def attrs_of(raw: str) -> dict:
    return {k: v for k, v in ATTR_RE.findall(raw)}


def char_width(ch: str, fs: float) -> float:
    if ch.isspace():
        return 0.30 * fs
    if ch in "·•":
        return 0.35 * fs
    if ch in "→←↑↓":
        return 1.00 * fs
    if ord(ch) < 128:
        return 0.56 * fs
    return 1.00 * fs


def est_width(text: str, fs: float) -> float:
    return sum(char_width(c, fs) for c in text)


def parse_float(value, default=None):
    if value is None:
        return default
    try:
        return float(str(value).strip().replace("px", ""))
    except ValueError:
        return default


def check_file(path: Path) -> tuple[int, int]:
    text = path.read_text(encoding="utf-8", errors="replace")
    svgs = list(SVG_RE.finditer(text))
    errors: list[str] = []
    warnings: list[str] = []

    if not svgs:
        print(f"SKIP  {path}: no inline <svg> found")
        return 0, 0

    ids = ID_RE.findall(text)
    seen, dups = set(), set()
    for i in ids:
        if i in seen:
            dups.add(i)
        seen.add(i)
    if dups:
        errors.append(f"duplicate id(s) in file: {', '.join(sorted(dups))}")

    text_count = 0
    for idx, m in enumerate(svgs, 1):
        raw_attrs, body = m.group(1), m.group(2)
        vb = VIEWBOX_RE.search(raw_attrs)
        label = f"svg#{idx}"
        if not vb:
            errors.append(f"{label}: missing viewBox")
            continue
        parts = vb.group(1).replace(",", " ").split()
        if len(parts) != 4:
            errors.append(f"{label}: bad viewBox '{vb.group(1)}'")
            continue
        _, _, vb_w, vb_h = (float(p) for p in parts)

        sattrs = attrs_of(raw_attrs)
        if sattrs.get("role") != "img" or not sattrs.get("aria-label", "").strip():
            warnings.append(f"{label}: missing role=\"img\" or aria-label")

        rects = []
        for rm in RECT_RE.finditer(body):
            r = attrs_of(rm.group(1))
            x, y = parse_float(r.get("x"), 0), parse_float(r.get("y"), 0)
            w, h = parse_float(r.get("width"), 0), parse_float(r.get("height"), 0)
            if w > 0 and h > 0:
                rects.append((x, y, w, h))

        for tm in TEXT_RE.finditer(body):
            tattrs = attrs_of(tm.group(1))
            content = TAG_RE.sub("", tm.group(2)).strip()
            if not content:
                continue
            text_count += 1
            x = parse_float(tattrs.get("x"))
            y = parse_float(tattrs.get("y"))
            if x is None or y is None:
                warnings.append(f"{label}: <text> without x/y: '{content[:20]}'")
                continue
            fs = parse_float(tattrs.get("font-size"), 14) or 14
            w = est_width(content, fs)
            anchor = tattrs.get("text-anchor", "start")
            if anchor == "middle":
                x0, x1 = x - w / 2, x + w / 2
            elif anchor == "end":
                x0, x1 = x - w, x
            else:
                x0, x1 = x, x + w

            if x0 < 2 or x1 > vb_w - 2:
                errors.append(
                    f"{label}: text out of viewBox horizontally "
                    f"[{x0:.0f},{x1:.0f}] vs 0..{vb_w:.0f}: '{content[:24]}'"
                )
            if y - fs * 0.80 < 0 or y + fs * 0.25 > vb_h:
                errors.append(
                    f"{label}: text out of viewBox vertically (y={y:.0f}, fs={fs}): '{content[:24]}'"
                )

            # smallest rect that contains the anchor point
            cx = (x0 + x1) / 2
            candidates = [
                r for r in rects
                if r[0] <= cx <= r[0] + r[2] and r[1] <= y - fs * 0.35 <= r[1] + r[3]
            ]
            if candidates:
                # rects that actually enclose the whole estimated text are preferred;
                # otherwise test against the tightest enclosing rect.
                rx, ry, rw, rh = min(candidates, key=lambda r: r[2] * r[3])
                if x0 < rx + 1 or x1 > rx + rw - 1:
                    errors.append(
                        f"{label}: text overflows rect horizontally "
                        f"(need [{x0:.0f},{x1:.0f}], rect [{rx:.0f},{rx + rw:.0f}]): '{content[:24]}'"
                    )
                if y - fs * 0.80 < ry + 1 or y > ry + rh - 2:
                    errors.append(
                        f"{label}: text overflows rect vertically "
                        f"(baseline y={y:.0f}, rect [{ry:.0f},{ry + rh:.0f}]): '{content[:24]}'"
                    )

    status = "PASS" if not errors else "FAIL"
    print(f"{status}  {path}: {len(svgs)} svg, {text_count} text, {len(errors)} error, {len(warnings)} warning")
    for w in warnings:
        print(f"  WARN  {w}")
    for e in errors:
        print(f"  ERROR {e}")
    return len(errors), len(warnings)


def iter_targets(paths: list[str]):
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            yield from sorted(
                x for x in p.rglob("*") if x.suffix.lower() in {".html", ".htm", ".svg"}
            )
        elif p.exists():
            yield p
        else:
            print(f"SKIP  {p}: not found")


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    total_errors = 0
    for f in iter_targets(argv):
        errs, _ = check_file(f)
        total_errors += errs
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
