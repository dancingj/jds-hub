# -*- coding: utf-8 -*-
"""jds-podcast-atlas · 通用构建器

把一份「长播客/访谈逐字稿」的结构化数据，编译成单文件、离线可用的全景解读 HTML。

用法：
    python build_atlas.py --dir <工作目录>            # 读 atlas.*.json + atlas.visuals.py
    python build_atlas.py --dir . --out 我的解读.html  # 覆盖输出文件名
    python build_atlas.py --dir . --visuals visuals.py # 指定图模块名

输入（全部在 --dir 下）：
    atlas.meta.json      页面文案、摘要卡、金句、类别、速查表、别名配置
    atlas.sections.json  分节主线：n / title / bullets
    atlas.chapters.json  分章元信息：id/n/title/en/from/to/lead/quote/quote_by/visual/after/terms
    atlas.terms.json     术语：t / a / c / p / d / q / w
    atlas.visuals.py     图模块，暴露 V = {key: (标题, 图注, SVG字符串)}

字段契约见 references/data-contract.md；跑之前建议先跑 validate_data.py。
输出：单文件 HTML，内联 CSS / JS / SVG，无外部依赖。
"""
import argparse
import html
import importlib.util
import io
import json
import os
import re

CSS = r"""
:root{--bg:#faf9f6;--card:#fffefa;--ink:#24211d;--ink2:#3d3831;--muted:#7d766c;--line:#e7e2d8;--line2:#cfc8ba;
--accent:#b4543a;--accent-soft:#fbefe9;--teal:#3b6d70;--teal-soft:#ecf3f2;--shadow:0 1px 2px rgba(40,32,20,.03);
--serif:"Source Han Serif SC","Noto Serif CJK SC","Songti SC","STSong",serif;
--sans:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif}
body[data-theme="dark"]{--bg:#1b1a18;--card:#23211e;--ink:#efeae1;--ink2:#d6cfc3;--muted:#9c958a;--line:#39352f;--line2:#544e45;
--accent:#e2916f;--accent-soft:#3a2b23;--teal:#87b9ba;--teal-soft:#223332;--shadow:none}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);font-size:15px;line-height:1.85;-webkit-font-smoothing:antialiased}
a{color:inherit}
button{font-family:inherit;cursor:pointer}
.topbar{position:sticky;top:0;z-index:60;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.topbar-in{max-width:1360px;margin:auto;padding:11px 28px;display:flex;align-items:center;gap:18px}
.brand{font-family:var(--serif);font-size:15px;font-weight:600;letter-spacing:.02em;white-space:nowrap}
.brand small{font-family:var(--sans);font-weight:400;color:var(--muted);font-size:11.5px;margin-left:9px;letter-spacing:0}
.top-actions{margin-left:auto;display:flex;gap:8px;align-items:center}
.tbtn{border:1px solid var(--line2);background:var(--card);color:var(--ink2);border-radius:999px;padding:5px 13px;font-size:12px;transition:.18s}
.tbtn:hover{border-color:var(--accent);color:var(--accent)}
.progress{position:absolute;left:0;bottom:-1px;height:2px;background:var(--accent);width:0;transition:width .1s linear}
.layout{max-width:1360px;margin:0 auto;padding:0 28px;display:grid;grid-template-columns:224px minmax(0,1fr);gap:52px}
.sidebar{position:sticky;top:62px;align-self:start;height:calc(100vh - 82px);overflow:auto;padding:26px 0 40px;font-size:12.5px;scrollbar-width:thin}
.sidebar::-webkit-scrollbar{width:4px}.sidebar::-webkit-scrollbar-thumb{background:var(--line2);border-radius:4px}
.side-label{color:var(--muted);letter-spacing:.14em;font-size:10.5px;margin:0 0 12px;text-transform:uppercase}
.sidebar a{display:block;color:var(--muted);text-decoration:none;padding:5px 10px;border-left:2px solid transparent;line-height:1.5}
.sidebar a:hover{color:var(--ink)}
.sidebar a.active{color:var(--accent);border-left-color:var(--accent);background:var(--accent-soft)}
.sidebar a .cnt{color:var(--line2);font-size:11px;float:right}
.side-sep{height:1px;background:var(--line);margin:16px 0}
main{min-width:0;max-width:900px;padding:34px 0 100px}
.hero{padding:22px 0 30px;border-bottom:1px solid var(--line)}
.kicker{color:var(--accent);font-size:11.5px;letter-spacing:.18em;margin-bottom:14px}
h1{font-family:var(--serif);font-size:38px;line-height:1.35;margin:0 0 16px;font-weight:600;letter-spacing:-.01em}
.sub{color:var(--muted);font-size:13.5px;margin:0 0 22px;line-height:1.9}
.stats{display:flex;flex-wrap:wrap;gap:10px}
.stat{border:1px solid var(--line);background:var(--card);border-radius:10px;padding:9px 14px;min-width:104px}
.stat b{display:block;font-family:var(--serif);font-size:21px;line-height:1.2;color:var(--accent);font-weight:600}
.stat span{font-size:11px;color:var(--muted)}
.block{padding:38px 0 6px;border-bottom:1px solid var(--line)}
.block-head{display:flex;align-items:baseline;gap:12px;margin-bottom:8px}
.block-head h2{font-family:var(--serif);font-size:24px;margin:0;font-weight:600}
.block-head .en{font-size:11.5px;color:var(--muted);letter-spacing:.06em}
.lead{color:var(--ink2);font-size:14px;margin:12px 0 20px;line-height:1.95}
.summary-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin:18px 0 6px}
.sum-card{border:1px solid var(--line);background:var(--card);border-radius:10px;padding:14px 16px}
.sum-card b{display:block;font-size:13px;margin-bottom:4px;color:var(--teal)}
.sum-card p{margin:0;font-size:12.5px;color:var(--ink2);line-height:1.8}
.quotes{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:16px 0}
.quote{border-left:2px solid var(--accent);background:var(--accent-soft);padding:10px 14px;font-family:var(--serif);font-size:13.5px;line-height:1.8;border-radius:0 8px 8px 0}
.quote small{display:block;font-family:var(--sans);color:var(--muted);font-size:11px;margin-top:4px}
.viz{margin:26px 0 30px;border:1px solid var(--line);background:var(--card);border-radius:12px;overflow:hidden}
.viz figcaption{padding:18px 20px 12px;border-bottom:1px solid var(--line)}
.viz-tag{display:inline-block;background:var(--teal-soft);color:var(--teal);font-size:10.5px;letter-spacing:.1em;padding:2px 8px;border-radius:4px;margin-bottom:8px}
.viz h4{margin:0 0 6px;font-family:var(--serif);font-size:16.5px;font-weight:600}
.viz figcaption p{margin:0;font-size:12.5px;color:var(--ink2);line-height:1.85}
.viz-body{padding:14px 14px 8px;overflow-x:auto}
.viz svg{display:block;width:100%;height:auto;min-width:620px;font-family:var(--sans)}
.vb{fill:var(--card);stroke:var(--line2);stroke-width:1.1}
.vba{fill:var(--accent-soft);stroke:var(--accent);stroke-width:1.2}
.vbg2{fill:var(--line)}
.vln{stroke:var(--line2);stroke-width:1.3;fill:none}
.vln2{stroke:var(--teal);stroke-width:1.2;fill:none;opacity:.65}
.varr{fill:var(--accent)}
.vdot{fill:var(--accent)}
.vnode{fill:var(--teal-soft);stroke:var(--teal);stroke-width:1.2}
.vnode2{fill:var(--card);stroke:var(--teal);stroke-width:1.1}
.vth{fill:var(--ink);font-size:14px;font-weight:600}
.vtx{fill:var(--ink2);font-size:12.5px}
.vts{fill:var(--muted);font-size:11.5px}
.vacc{fill:var(--accent);font-size:12px;font-weight:600}
.chapter{padding:44px 0 10px;border-bottom:1px solid var(--line)}
.ch-head{display:flex;gap:16px;align-items:flex-start}
.ch-n{font-family:var(--serif);font-size:34px;color:var(--accent);line-height:1;margin-top:4px;min-width:44px}
.ch-title h2{font-family:var(--serif);font-size:25px;margin:0;font-weight:600;line-height:1.4}
.ch-title .en{display:block;color:var(--muted);font-size:11.5px;letter-spacing:.08em;margin-top:2px}
.ch-range{margin-left:auto;font-size:11.5px;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:2px 10px;white-space:nowrap}
.ch-quote{margin:18px 0 4px;border-left:2px solid var(--accent);padding:6px 0 6px 16px;font-family:var(--serif);font-size:15.5px;line-height:1.85}
.ch-quote small{display:block;font-family:var(--sans);font-size:11px;color:var(--muted);margin-top:4px}
.ch-terms{display:flex;flex-wrap:wrap;gap:6px;margin:18px 0 4px;align-items:center}
.ch-terms .lab{font-size:11px;color:var(--muted);margin-right:4px}
.chip{border:1px solid var(--line2);background:var(--card);border-radius:999px;padding:2px 10px;font-size:11.5px;color:var(--teal);transition:.15s}
.chip:hover{border-color:var(--teal);background:var(--teal-soft)}
.ch-toggle{margin-left:auto;font-size:11.5px;color:var(--muted);background:none;border:none;text-decoration:underline;text-underline-offset:3px}
.ch-body{display:block}
.ch-body.collapsed{display:none}
.nodes{margin-top:22px;display:grid;gap:0}
.node{padding:20px 0 20px;border-top:1px dashed var(--line);scroll-margin-top:70px}
.node:first-child{border-top:1px solid var(--line)}
.node-head{display:flex;gap:14px;align-items:baseline;margin-bottom:10px}
.num{font-family:var(--serif);font-size:18px;color:var(--accent);min-width:30px;line-height:1.3}
.node h3{margin:0;font-size:16px;font-weight:600;line-height:1.6;font-family:var(--serif)}
.points{margin:0;padding-left:44px;list-style:none}
.points li{position:relative;font-size:13.5px;color:var(--ink2);line-height:1.9;margin:6px 0}
.points li:before{content:"";position:absolute;left:-16px;top:11px;width:5px;height:5px;border-radius:50%;background:var(--line2)}
.term{color:var(--teal);border-bottom:1px dashed var(--teal);cursor:pointer;padding:0 1px;transition:.15s}
.term:hover{background:var(--teal-soft);border-bottom-style:solid}
.term.on{background:var(--teal-soft);border-bottom-style:solid}
.manual{padding:38px 0 10px}
.manual h2{font-family:var(--serif);font-size:25px;margin:0 0 6px}
.manual .hint{color:var(--muted);font-size:12.5px;margin:0 0 18px}
.search{width:100%;max-width:360px;border:1px solid var(--line2);background:var(--card);color:var(--ink);border-radius:9px;padding:8px 13px;font-size:13px;outline:none}
.search:focus{border-color:var(--teal)}
.cat{margin-top:28px}
.cat h3{font-family:var(--serif);font-size:17px;margin:0 0 2px;font-weight:600}
.cat .cd{font-size:12px;color:var(--muted);margin:0 0 14px}
.tcards{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.tcard{border:1px solid var(--line);background:var(--card);border-radius:10px;padding:14px 16px;scroll-margin-top:80px}
.tcard.flash{border-color:var(--accent);background:var(--accent-soft)}
.tcard h4{margin:0 0 8px;font-size:14px;font-weight:600;color:var(--teal)}
.tcard .p{margin:0 0 8px;font-size:13px;color:var(--ink);line-height:1.8}
.tcard .d{margin:0;font-size:12.3px;color:var(--ink2);line-height:1.85}
.tcard .q{margin:9px 0 0;padding-left:10px;border-left:2px solid var(--line2);font-size:12px;color:var(--muted);line-height:1.7}
.tcard .w{margin:8px 0 0;font-size:11px;color:var(--muted);letter-spacing:.02em}
.roster{margin-top:32px;border:1px solid var(--line);border-radius:10px;overflow:hidden}
.roster table{width:100%;border-collapse:collapse;font-size:12.5px}
.roster th,.roster td{text-align:left;padding:9px 14px;border-bottom:1px solid var(--line);vertical-align:top}
.roster th{background:var(--card);color:var(--muted);font-weight:500;font-size:11.5px}
.roster tr:last-child td{border-bottom:none}
.roster td:first-child{color:var(--teal);white-space:nowrap;width:150px}
.drawer{position:fixed;top:0;right:0;width:min(460px,92vw);height:100%;background:var(--card);border-left:1px solid var(--line2);z-index:90;transform:translateX(102%);transition:transform .26s ease;box-shadow:-12px 0 40px rgba(30,24,16,.08);overflow:auto;padding:26px 26px 60px}
.drawer.open{transform:none}
.drawer .close{position:absolute;right:18px;top:16px;border:none;background:none;color:var(--muted);font-size:20px;line-height:1}
.drawer .dc{font-size:11px;color:var(--teal);letter-spacing:.1em;margin-bottom:8px}
.drawer h3{font-family:var(--serif);font-size:24px;margin:0 0 16px}
.drawer .dp{font-size:14.5px;line-height:1.9;color:var(--ink);border-left:3px solid var(--accent);padding-left:13px;margin:0 0 18px}
.drawer .dd{font-size:13.5px;line-height:2;color:var(--ink2);margin:0 0 20px}
.drawer .dq{background:var(--accent-soft);border-radius:8px;padding:12px 14px;font-family:var(--serif);font-size:13.5px;line-height:1.85;margin:0 0 10px}
.drawer .dw{font-size:11.5px;color:var(--muted)}
.drawer .dnav{display:flex;gap:8px;margin-top:24px;border-top:1px solid var(--line);padding-top:16px}
.veil{position:fixed;inset:0;background:rgba(30,25,18,.22);z-index:80;opacity:0;pointer-events:none;transition:.25s}
.veil.on{opacity:1;pointer-events:auto}
footer{padding:34px 0 10px;font-size:11.5px;color:var(--muted);line-height:1.9}
.totop{position:fixed;right:22px;bottom:22px;border:1px solid var(--line2);background:var(--card);color:var(--ink2);border-radius:50%;width:38px;height:38px;font-size:16px;opacity:0;pointer-events:none;transition:.2s;z-index:40}
.totop.on{opacity:1;pointer-events:auto}
@media(max-width:1000px){.layout{grid-template-columns:1fr;gap:0;padding:0 20px}.sidebar{display:none}main{max-width:none}.tcards,.summary-grid,.quotes{grid-template-columns:1fr}.viz svg{min-width:600px}}
@media(max-width:600px){h1{font-size:29px}.ch-n{font-size:26px;min-width:30px}.ch-title h2{font-size:21px}.topbar-in{padding:9px 14px;gap:8px}.brand{font-size:13px}.brand small{display:none}.top-actions{gap:5px}.tbtn{padding:4px 8px;font-size:11px;white-space:nowrap}.layout{padding:0 16px}.points{padding-left:26px}.node-head{gap:8px}.ch-range{display:none}}
"""

JS = r"""
const TD=JSON.parse(document.getElementById('term-data').textContent);
const AUTO=JSON.parse(document.getElementById('auto-data').textContent);
const drawer=document.getElementById('drawer'),veil=document.getElementById('veil');
function openTerm(name,source){
 const t=TD[name]; if(!t)return;
 document.querySelectorAll('.term.on').forEach(x=>x.classList.remove('on'));
 if(source&&source.classList){source.classList.add('on');}
 drawer.innerHTML='<button class="close" aria-label="关闭">×</button>'+
  '<div class="dc">'+t.c+' · 名词手册</div><h3>'+t.t+'</h3>'+
  '<p class="dp">'+t.p+'</p><p class="dd">'+t.d+'</p>'+
  (t.q?'<div class="dq">「'+t.q+'」</div>':'')+
  '<p class="dw">出现位置：'+t.w+'</p>'+
  '<div class="dnav"><button class="tbtn" id="goCard">在手册中查看</button><button class="tbtn" id="closeD">继续阅读</button></div>';
 drawer.classList.add('open');veil.classList.add('on');
 drawer.querySelector('.close').onclick=closeD;
 drawer.querySelector('#closeD').onclick=closeD;
 drawer.querySelector('#goCard').onclick=()=>{closeD();const c=document.getElementById('term-'+t.t);if(c){c.classList.add('flash');c.scrollIntoView({block:'center',behavior:'smooth'});setTimeout(()=>c.classList.remove('flash'),2200);}};
}
function closeD(){drawer.classList.remove('open');veil.classList.remove('on');document.querySelectorAll('.term.on').forEach(x=>x.classList.remove('on'));}
veil.onclick=closeD;document.addEventListener('keydown',e=>{if(e.key==='Escape')closeD();});
document.addEventListener('click',e=>{
 const el=e.target.closest('.term'); if(el){openTerm(el.dataset.t,el);return;}
 const c=e.target.closest('.chip'); if(c){openTerm(c.dataset.t,c);return;}
});
// 正文自动标注术语
(function(){
 const skip=new Set(['SCRIPT','STYLE','SVG','BUTTON','INPUT','TEXTAREA','A','H1','H2','H3','H4']);
 const re=new RegExp('('+AUTO.map(a=>a.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')','g');
 const root=document.querySelector('main');
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,null);
 const list=[];let n;
 while(n=walker.nextNode()){
   if(!n.nodeValue||!n.nodeValue.trim())continue;
   let p=n.parentElement;
   if(!p||skip.has(p.tagName)||p.closest('.term,.chip,.no-mark,svg,figcaption h4,.tcard,.roster,.viz,.stat,.hint,footer'))continue;
   if(!re.test(n.nodeValue))continue;
   re.lastIndex=0;list.push(n);
 }
 list.forEach(node=>{
   re.lastIndex=0;
   const frag=document.createDocumentFragment();let last=0,m;
   while(m=re.exec(node.nodeValue)){
     if(m.index>last)frag.appendChild(document.createTextNode(node.nodeValue.slice(last,m.index)));
     const sp=document.createElement('span');sp.className='term';sp.dataset.t=AUTO_MAP[m[0]]||m[0];sp.textContent=m[0];
     frag.appendChild(sp);last=m.index+m[0].length;
   }
   if(last<node.nodeValue.length)frag.appendChild(document.createTextNode(node.nodeValue.slice(last)));
   node.parentNode.replaceChild(frag,node);
 });
})();
// 目录滚动高亮 + 进度条
const links=[...document.querySelectorAll('.sidebar a[href^="#"]')];
const tops=[];
function refresh(){document.querySelectorAll('.chapter').forEach(c=>tops.push([c.id,c.offsetTop]));}
refresh();window.addEventListener('resize',refresh);
function onScroll(){
 const y=window.scrollY,h=document.documentElement.scrollHeight-window.innerHeight;
 document.getElementById('progress').style.width=(h>0?(y/h*100):0)+'%';
 let cur='';for(const [id,t] of tops){if(y+140>=t)cur=id;}
 links.forEach(a=>a.classList.toggle('active',a.getAttribute('href')==='#'+cur));
 document.getElementById('totop').classList.toggle('on',y>700);
}
window.addEventListener('scroll',onScroll,{passive:true});onScroll();
document.getElementById('totop').onclick=()=>window.scrollTo({top:0,behavior:'smooth'});
// 章节折叠
document.querySelectorAll('.ch-toggle').forEach(b=>b.onclick=()=>{
 const body=document.getElementById(b.dataset.for);const c=body.classList.toggle('collapsed');
 b.textContent=c?'展开本章':'收起本章';refresh();
});
// 手册搜索
const si=document.getElementById('tsearch');
si.addEventListener('input',()=>{
 const q=si.value.trim().toLowerCase();
 document.querySelectorAll('.tcard').forEach(c=>{c.style.display=(!q||c.dataset.k.toLowerCase().includes(q))?'':'none';});
 document.querySelectorAll('.cat').forEach(cat=>{const vis=[...cat.querySelectorAll('.tcard')].some(c=>c.style.display!=='none');cat.style.display=vis?'':'none';});
});
// 主题
document.getElementById('theme').onclick=()=>{
 const d=document.body.dataset.theme==='dark';document.body.dataset.theme=d?'':'dark';
 document.getElementById('theme').textContent=d?'深色':'浅色';
};
"""


def esc(s):
    return html.escape(str(s), quote=False)


def load_inputs(base, visuals_name):
    def j(name):
        with open(os.path.join(base, name), encoding="utf-8") as f:
            return json.load(f)

    meta = j("atlas.meta.json")
    secs = j("atlas.sections.json")
    terms = j("atlas.terms.json")
    chapters = j("atlas.chapters.json")
    path = os.path.join(base, visuals_name)
    spec = importlib.util.spec_from_file_location("atlas_visuals", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return meta, secs, terms, chapters, mod.V


def alias_map(terms, meta):
    """术语别名 → 规范术语名；用于正文自动标注 + 抽屉查表。"""
    alias2term = {}
    for t in terms:
        for a in [t["t"]] + list(t.get("a", [])):
            a = a.strip()
            if len(a) >= 2:
                alias2term.setdefault(a, t["t"])
    extra = meta.get("extra_aliases", {})
    pairs = extra.items() if isinstance(extra, dict) else extra
    for a, t in pairs:
        if t in {x["t"] for x in terms}:
            alias2term.setdefault(a.strip(), t)
    block = set(meta.get("block_aliases", []))
    auto = sorted([a for a in alias2term if a not in block], key=len, reverse=True)
    return auto, alias2term


def build(meta, secs, terms, chapters, V, out_path):
    by_n = {s["n"]: s for s in secs}
    TD = {t["t"]: t for t in terms}
    AUTO, alias2term = alias_map(terms, meta)
    cats = meta.get("categories", [])
    cat_order = [c[0] for c in cats] if cats else list(dict.fromkeys(t["c"] for t in terms))
    cat_desc = dict(cats) if cats else {}
    used = set()

    def viz(key):
        if key not in V:
            raise KeyError("图 key 不存在于图模块：%s（检查 chapters.visual / after / opening_visuals）" % key)
        used.add(key)
        title, cap, svg = V[key]
        return (f'<figure class="viz" id="viz-{key}"><figcaption><span class="viz-tag">可视化</span>'
                f'<h4>{esc(title)}</h4><p>{esc(cap)}</p></figcaption>'
                f'<div class="viz-body">{svg}</div></figure>')

    def node(s):
        pts = "".join(f"<li>{esc(p)}</li>" for p in s["bullets"])
        return (f'<article class="node" id="s{s["n"]}"><div class="node-head">'
                f'<span class="num">{s["n"]:02d}</span><h3>{esc(s["title"])}</h3></div>'
                f'<ul class="points">{pts}</ul></article>')

    out = io.StringIO()
    W = out.write
    title = meta.get("title", "访谈全景解读")
    W('<!DOCTYPE html>\n<html lang="zh-CN"><head><meta charset="utf-8">')
    W('<meta name="viewport" content="width=device-width,initial-scale=1">')
    W(f'<title>{esc(title.replace("<br>", " "))}</title>')
    W('<style>' + CSS + '</style></head><body>')

    # 顶栏
    W('<header class="topbar"><div class="topbar-in"><div class="brand">'
      + esc(meta.get("brand", title.replace("<br>", "")))
      + (f'<small>{esc(meta["brand_small"])}</small>' if meta.get("brand_small") else '')
      + '</div>')
    W('<div class="top-actions"><button class="tbtn" onclick="location.hash=\'#manual\'">'
      + esc(meta.get("glossary_title", "名词手册")) + '</button>')
    W('<button class="tbtn" onclick="document.querySelectorAll(\'.ch-toggle\').forEach(b=>{const x=document.getElementById(b.dataset.for);if(!x.classList.contains(\'collapsed\')){x.classList.add(\'collapsed\');b.textContent=\'展开本章\'}})">收起全部</button>')
    W('<button class="tbtn" id="theme">深色</button></div><div class="progress" id="progress"></div></div></header>')
    W('<div class="veil" id="veil"></div><aside class="drawer" id="drawer"></aside>')

    # 侧栏
    W('<div class="layout"><nav class="sidebar"><p class="side-label">目录</p><a href="#top">一眼看懂全场</a>')
    for c in chapters:
        W(f'<a href="#{c["id"]}"><span>{c["n"]}. {esc(c["title"])}</span>'
          f'<span class="cnt">{c["to"] - c["from"] + 1}节</span></a>')
    W('<div class="side-sep"></div><p class="side-label">速查</p>')
    W(f'<a href="#manual">{esc(meta.get("glossary_title", "名词手册"))}</a>')
    if meta.get("roster"):
        W(f'<a href="#roster">{esc(meta.get("roster_title", "同期产品与人名"))}</a>')
    W('<div class="side-sep"></div><p class="side-label">阅读提示</p>')
    W('<p style="color:var(--muted);font-size:11.5px;line-height:1.8;padding:0 10px">'
      + meta.get("sidebar_note", "正文中带 <span class=\"term\" style=\"pointer-events:none\">虚线</span> 的词可以点开解释。每张可视化都有文字图注，不看图也能读懂。")
      + '</p></nav><main id="top">')

    # 首屏
    W('<section class="hero">')
    if meta.get("kicker"):
        W(f'<div class="kicker">{esc(meta["kicker"])}</div>')
    W(f'<h1>{meta.get("title_html", esc(title))}</h1>')
    if meta.get("subtitle_html"):
        W(f'<p class="sub">{meta["subtitle_html"]}</p>')
    if meta.get("stats"):
        W('<div class="stats">')
        for b, s in meta["stats"]:
            W(f'<div class="stat"><b>{esc(b)}</b><span>{esc(s)}</span></div>')
        W('</div>')
    W('</section>')

    # 一眼看懂全场
    W('<section class="block"><div class="block-head"><h2>一眼看懂全场</h2><span class="en">THE WHOLE PICTURE</span></div>')
    if meta.get("lead"):
        W(f'<p class="lead">{esc(meta["lead"])}</p>')
    if meta.get("summaries"):
        W('<div class="summary-grid">')
        for t, d in meta["summaries"]:
            W(f'<div class="sum-card"><b>{esc(t)}</b><p>{esc(d)}</p></div>')
        W('</div>')
    if meta.get("quotes"):
        W('<div class="quotes">')
        for q, b in meta["quotes"]:
            W(f'<div class="quote">{esc(q)}<small>{esc(b)}</small></div>')
        W('</div>')
    for k in meta.get("opening_visuals", []):
        W(viz(k))
    W('</section>')

    # 章节主线
    for c in chapters:
        W(f'<section class="chapter" id="{c["id"]}"><div class="ch-head"><div class="ch-n">{c["n"]}</div>'
          f'<div class="ch-title"><h2>{esc(c["title"])}</h2><span class="en">{esc(c.get("en", ""))}</span></div>'
          f'<span class="ch-range">第 {c["from"]}–{c["to"]} 节</span></div>')
        if c.get("lead"):
            W(f'<p class="lead">{esc(c["lead"])}</p>')
        if c.get("quote"):
            W(f'<div class="ch-quote">「{esc(c["quote"])}」'
              f'<small>{esc(c.get("quote_by", ""))}</small></div>')
        W('<div class="ch-terms"><span class="lab">本章留意</span>')
        for t in c.get("terms", []):
            if t in TD:
                W(f'<button class="chip" data-t="{esc(t)}">{esc(t)}</button>')
        W(f'<button class="ch-toggle" data-for="body-{c["id"]}">收起本章</button></div>')
        W(f'<div class="ch-body" id="body-{c["id"]}">')
        if c.get("visual"):
            W(viz(c["visual"]))
        W('<div class="nodes">')
        for n in range(c["from"], c["to"] + 1):
            W(node(by_n[n]))
            k = c.get("after", {}).get(str(n))
            if k:
                W(viz(k))
        W('</div></div></section>')

    # 名词手册
    gt = meta.get("glossary_title", "名词手册")
    W(f'<section class="manual" id="manual"><div class="block-head"><h2>{esc(gt)}</h2>'
      f'<span class="en">{esc(meta.get("glossary_en", "GLOSSARY · 遇到不懂就点"))}</span></div>')
    W(f'<p class="hint">正文里带虚线的词可直接点开；下面按类别收了 {len(terms)} 个术语，'
      '每条都有「一句话白话 + 结合访谈的进一步解释 + 原话 + 出处」。也可以直接搜索：'
      f'<input class="search" id="tsearch" placeholder="{esc(meta.get("search_placeholder", "搜术语…"))}" style="margin-left:8px"></p>')
    for cat in cat_order:
        group = [t for t in terms if t["c"] == cat]
        if not group:
            continue
        W(f'<div class="cat"><h3>{esc(cat)}</h3>')
        if cat_desc.get(cat):
            W(f'<p class="cd">{esc(cat_desc[cat])}</p>')
        W('<div class="tcards">')
        for t in group:
            key = esc(t["t"] + " " + cat + " " + " ".join(t.get("a", [])) + " " + t["p"])
            W(f'<div class="tcard" id="term-{esc(t["t"])}" data-k="{key}"><h4>{esc(t["t"])}</h4>'
              f'<p class="p">{esc(t["p"])}</p><p class="d">{esc(t["d"])}</p>')
            if t.get("q"):
                W(f'<p class="q">「{esc(t["q"])}」</p>')
            W(f'<p class="w">{esc(t["w"])}</p></div>')
        W('</div></div>')

    # 速查表
    if meta.get("roster"):
        W(f'<div class="roster" id="roster"><h3>{esc(meta.get("roster_title", "同期产品与人名"))}</h3>'
          '<table><thead><tr><th>名字</th><th>在这场访谈里是什么</th></tr></thead><tbody>')
        for a, b in meta["roster"]:
            W(f'<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>')
        W('</tbody></table></div>')
    W('</section>')
    if meta.get("footer"):
        W(f'<footer>{meta["footer"]}</footer>')
    W('</main></div><button class="totop" id="totop" aria-label="回到顶部">↑</button>')
    W('<script id="term-data" type="application/json">'
      + json.dumps({t["t"]: t for t in terms}, ensure_ascii=False) + '</script>')
    W('<script id="auto-data" type="application/json">' + json.dumps(AUTO, ensure_ascii=False) + '</script>')
    W('<script>const AUTO_MAP=' + json.dumps(alias2term, ensure_ascii=False) + ';' + JS + '</script>')
    W('</body></html>')

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(out.getvalue())
    inline = len(re.findall(r'class="term"', out.getvalue()))
    print("written:", out_path, len(out.getvalue()), "chars")
    print("sections:", len(secs), "chapters:", len(chapters), "terms:", len(terms),
          "aliases:", len(AUTO), "chips:", inline, "visuals:", len(used), "/", len(V))
    unused = sorted(set(V) - used)
    if unused:
        print("unused visuals:", ", ".join(unused))


def main():
    ap = argparse.ArgumentParser(description="编译播客全景解读 HTML")
    ap.add_argument("--dir", default=".", help="数据目录（默认当前目录）")
    ap.add_argument("--out", default=None, help="输出 HTML 文件名（默认取 atlas.meta.json 的 out）")
    ap.add_argument("--visuals", default="atlas.visuals.py", help="图模块文件名")
    a = ap.parse_args()
    base = os.path.abspath(a.dir)
    meta, secs, terms, chapters, V = load_inputs(base, a.visuals)
    name = a.out or meta.get("out") or "全景解读.html"
    out_path = name if os.path.isabs(name) else os.path.join(base, name)
    build(meta, secs, terms, chapters, V, out_path)


if __name__ == "__main__":
    main()
