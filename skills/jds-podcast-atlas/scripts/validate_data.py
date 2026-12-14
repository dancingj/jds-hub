# -*- coding: utf-8 -*-
"""jds-podcast-atlas · 数据契约校验（构建前必跑）

用法：python validate_data.py --dir <工作目录> [--visuals atlas.visuals.py]
退出码 0 = 可构建；1 = 有 error；warning 不阻断，但要人工看一眼。
"""
import argparse
import importlib.util
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from visuals_helper import check_svg  # noqa: E402

FILES = ["atlas.meta.json", "atlas.sections.json", "atlas.terms.json", "atlas.chapters.json"]
TERM_FIELDS = ["t", "a", "c", "p", "d", "q", "w"]
CH_FIELDS = ["id", "n", "title", "from", "to", "lead", "quote", "quote_by", "visual", "after", "terms"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=".")
    ap.add_argument("--visuals", default="atlas.visuals.py")
    a = ap.parse_args()
    base = os.path.abspath(a.dir)
    errs, warns = [], []

    def err(m): errs.append(m)
    def warn(m): warns.append(m)

    data = {}
    for f in FILES:
        p = os.path.join(base, f)
        if not os.path.exists(p):
            err(f"缺少 {f}")
            continue
        try:
            data[f] = json.load(open(p, encoding="utf-8"))
        except Exception as e:
            err(f"{f} 不是合法 JSON：{e}")
    if errs:
        return report(errs, warns)

    meta, secs, terms, chs = (data[x] for x in FILES)

    # 图模块
    vp = os.path.join(base, a.visuals)
    if not os.path.exists(vp):
        err(f"缺少图模块 {a.visuals}")
        return report(errs, warns)
    spec = importlib.util.spec_from_file_location("atlas_visuals", vp)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    V = getattr(mod, "V", None)
    if not isinstance(V, dict) or not V:
        err("图模块没有暴露非空的 V = {key: (标题, 图注, SVG)}")
        return report(errs, warns)
    for k, v in V.items():
        if not (isinstance(v, (tuple, list)) and len(v) == 3):
            err(f"图 {k} 不是 (标题, 图注, SVG) 三元组")
            continue
        if "<svg" not in v[2] or "viewBox" not in v[2]:
            err(f"图 {k} 的第三项不是带 viewBox 的 SVG 字符串")
        if len(v[1]) < 30:
            warn(f"图 {k} 图注过短（{len(v[1])} 字），应写清「这张图在说什么 + 怎么读」")
        warns += ["[SVG] " + x for x in check_svg(k, v[2])]

    # sections
    nums = [s["n"] for s in secs]
    if nums != list(range(1, len(secs) + 1)):
        err(f"sections 节号必须从 1 连续到 {len(secs)}，实际 {nums[:8]}…")
    for s in secs:
        if not s.get("title"): err(f"第 {s.get('n')} 节缺标题")
        if not s.get("bullets"): err(f"第 {s.get('n')} 节没有要点")
        elif any(len(str(b)) < 12 for b in s["bullets"]):
            warn(f"第 {s['n']} 节有极短要点，检查是否被截断")
    N = len(secs)

    # terms
    ts = [t["t"] for t in terms]
    if len(ts) != len(set(ts)): err("terms 的 t 有重复")
    TD = {t["t"]: t for t in terms}
    cats = [c[0] for c in meta.get("categories", [])]
    for t in terms:
        for f in TERM_FIELDS:
            if f not in t: err(f"术语 {t.get('t')} 缺字段 {f}")
        if cats and t.get("c") not in cats:
            err(f"术语 {t.get('t')} 的类别 {t.get('c')} 不在 meta.categories")
        if len(t.get("p", "")) < 15: warn(f"术语 {t.get('t')} 的白话定义过短")
        if len(t.get("d", "")) < 60: warn(f"术语 {t.get('t')} 缺少「结合访谈」的深挖解释（<60 字）")
        if not re.search(r"\d", t.get("w", "")):
            warn(f"术语 {t.get('t')} 的出处 w 没有节号")

    # chapters
    ids = [c["id"] for c in chs]
    if len(ids) != len(set(ids)): err("chapters 的 id 有重复")
    covered = []
    for c in chs:
        for f in CH_FIELDS:
            if f not in c: warn(f"章 {c.get('id')} 缺可选字段 {f}，按默认值处理")
        if c["from"] > c["to"] or c["from"] < 1 or c["to"] > N:
            err(f"章 {c['id']} 的节范围 {c['from']}–{c['to']} 越界")
            continue
        covered += list(range(c["from"], c["to"] + 1))
        v = c.get("visual")
        if v and v not in V: err(f"章 {c['id']} 的 visual={v} 不在图模块")
        for n, k in c.get("after", {}).items():
            if k not in V: err(f"章 {c['id']} 的 after[{n}]={k} 不在图模块")
            elif not (c["from"] <= int(n) <= c["to"]):
                err(f"章 {c['id']} 的 after 节号 {n} 不在本章范围内")
        for t in c.get("terms", []):
            if t not in TD: err(f"章 {c['id']} 的「本章留意」术语 {t} 不在术语表")
        if len(c.get("lead", "")) < 40: warn(f"章 {c['id']} 导语过短")
    if sorted(covered) != list(range(1, N + 1)):
        missing = sorted(set(range(1, N + 1)) - set(covered))
        dup = sorted({n for n in covered if covered.count(n) > 1})
        err(f"章节未无缝覆盖全部 {N} 节；漏 = {missing[:20]}，重 = {dup[:20]}")

    # meta
    if not meta.get("title"): err("meta 缺 title")
    for k in meta.get("opening_visuals", []):
        if k not in V: err(f"meta.opening_visuals 的 {k} 不在图模块")
    used = set(meta.get("opening_visuals", []))
    for c in chs:
        used |= ({c["visual"]} if c.get("visual") else set()) | set(c.get("after", {}).values())
    for k in sorted(set(V) - used):
        warn(f"图 {k} 定义了但没被引用（要么插到某节后，要么删掉）")
    if not meta.get("summaries"): warn("meta 没有摘要卡，首屏信息量会偏低")
    if not meta.get("quotes"): warn("meta 没有金句")
    if not meta.get("footer"): warn("meta 没有 footer 来源说明")

    return report(errs, warns, {"sections": N, "chapters": len(chs), "terms": len(terms), "visuals": len(V)})


def report(errs, warns, stats=None):
    if stats:
        print("统计:", ", ".join(f"{k}={v}" for k, v in stats.items()))
    for w in warns: print("WARN :", w)
    for e in errs: print("ERROR:", e)
    print(f"结果: {len(errs)} error / {len(warns)} warning")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
