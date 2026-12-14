# -*- coding: utf-8 -*-
"""jds-podcast-atlas · 内联 SVG 绘图助手

图模块（atlas.visuals.py）里 V = {key: (标题, 图注, SVG字符串)}。
本文件提供画常用结构的小函数与几何自检；样式类由 build_atlas.py 的 CSS 定义，
图里**只能用这些类**，否则浅色/深色主题会失真。

约定：
- viewBox 统一 "0 0 860 H"，高度按需（常见 210–320），不要超过 420。
- 一张图只表达一个结构；左右两栏最少留 30px 间隔，上下两栏最少留 40px。
- 中文 11.5px（.vts）一行约 30 字以内；超出就拆行或改用 | 分隔的 sub 参数。
"""
import re

SVG_CSS_CLASSES = {
    "vb", "vba", "vbg2", "vln", "vln2", "varr", "vdot", "vnode", "vnode2",
    "vth", "vtx", "vts", "vacc",
}


def _tb(x, y, w, h, title, sub="", accent=False, rx=10):
    """文字块：sub 用 | 分行。"""
    cls = "vba" if accent else "vb"
    s = f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'
    if sub:
        s += f'<text class="vth" x="{x+14}" y="{y+25}">{title}</text>'
        for i, line in enumerate(sub.split("|")):
            s += f'<text class="vts" x="{x+14}" y="{y+45+i*17}">{line}</text>'
    else:
        s += f'<text class="vth" x="{x+14}" y="{y+h/2+5}">{title}</text>'
    return s


def _arrow(x1, y1, x2, y2):
    """水平/斜向箭头，终点在 (x2,y2)。"""
    return (f'<path class="vln" d="M{x1},{y1} L{x2-7},{y2}"/>'
            f'<path class="varr" d="M{x2-9},{y2-4} L{x2},{y2} L{x2-9},{y2+4} Z"/>')


def _dot(x, y, r=4):
    return f'<circle class="vdot" cx="{x}" cy="{y}" r="{r}"/>'


def _text(x, y, s, cls="vts", anchor=""):
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text class="{cls}" x="{x}" y="{y}"{a}>{s}</text>'


def _node(x, y, r, label, primary=False):
    cls = "vnode" if primary else "vnode2"
    return f'<circle class="{cls}" cx="{x}" cy="{y}" r="{r}"/>' + _text(x, y + 4, label, "vts", "middle")


def check_svg(key, svg):
    """几何/样式自检：返回问题列表。不依赖浏览器，可批量跑。"""
    issues = []
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    if not m:
        return [f"{key}: 缺少 viewBox"]
    W, H = float(m.group(1)), float(m.group(2))
    if W != 860:
        issues.append(f"{key}: viewBox 宽度 {W} != 860（统一 860 宽才不会在页面里缩放走样）")
    if H > 420:
        issues.append(f"{key}: 高度 {H} > 420，考虑拆成两张图")
    for cls in set(re.findall(r'class="([^"]+)"', svg)) - SVG_CSS_CLASSES:
        issues.append(f"{key}: 未知样式类 .{cls}（主题色会失效）")
    # text 坐标越界粗检
    for tm in re.finditer(r'<text[^>]*x="([\d.-]+)"[^>]*y="([\d.-]+)"[^>]*>(.*?)</text>', svg, re.S):
        x, y = float(tm.group(1)), float(tm.group(2))
        txt = re.sub(r"<[^>]+>", "", tm.group(3))
        if not (0 <= x <= W and 0 <= y <= H):
            issues.append(f"{key}: 文本超出 viewBox ({x},{y}) {txt[:20]}")
        # 粗略估宽：中文按字号、英文按 0.6 字号；按 text-anchor 修正起点
        size = 11.5 if 'class="vts"' in tm.group(0) else (
            12 if 'class="vacc"' in tm.group(0) else (
                12.5 if 'class="vtx"' in tm.group(0) else 14))
        est = sum(size if ord(c) > 127 else size * 0.6 for c in txt)
        anchor = "middle" if 'text-anchor="middle"' in tm.group(0) else (
            "end" if 'text-anchor="end"' in tm.group(0) else "start")
        left = x - est / 2 if anchor == "middle" else (x - est if anchor == "end" else x)
        right = left + est
        if left < -6 or right > W + 6:
            issues.append(f"{key}: 文字可能横向溢出（估宽 {est:.0f}，左右 {left:.0f}~{right:.0f}）→ {txt[:24]}")
    # rect 越界粗检
    for rm in re.finditer(r'<rect[^>]*x="([\d.-]+)"[^>]*y="([\d.-]+)"[^>]*width="([\d.-]+)"[^>]*height="([\d.-]+)"', svg):
        x, y, w, h = map(float, rm.groups())
        if x < 0 or y < 0 or x + w > W + 2 or y + h > H + 2:
            issues.append(f"{key}: rect 越界 ({x},{y},{w},{h})")
    return issues
