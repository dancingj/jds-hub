# -*- coding: utf-8 -*-
"""jds-podcast-atlas · 真实浏览器端到端验证

用法：
    python qa_render.py <生成的.html> [--chrome "C:/.../chrome.exe"] [--shots 目录]

依赖 playwright（本机已验证可用）：pip install playwright；浏览器用本机 Chrome，无需下载。
降级：没有 playwright 时仍可用
    chrome --headless=new --disable-gpu --window-size=1440,1100 --screenshot=... file:///...
人工看顶部与插图区，但交互项无法自动验证。
"""
import argparse
import json
import os
import sys

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--chrome", default=None)
    ap.add_argument("--shots", default=None)
    a = ap.parse_args()
    path = os.path.abspath(a.html)
    url = "file:///" + path.replace("\\", "/")
    chrome = a.chrome or next((c for c in CHROME_CANDIDATES if os.path.exists(c)), None)
    if not chrome:
        print("ERROR: 找不到 Chrome/Edge，用 --chrome 指定")
        return 2
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("ERROR: 缺 playwright，见文件头降级说明")
        return 2

    result = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=chrome, headless=True, args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1440, "height": 1100})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url, wait_until="load")
        pg.wait_for_timeout(400)
        result["page_errors"] = errs
        result["counts"] = {k: pg.locator(k).count() for k in
                            [".node", ".viz", ".tcard", ".term", ".chip", ".chapter"]}
        result["scroll_width_desktop"] = pg.evaluate("document.documentElement.scrollWidth")
        result["client_width_desktop"] = pg.evaluate("document.documentElement.clientWidth")

        # SVG 文字是否跑出 viewBox
        result["svg_text_overflow"] = pg.evaluate("""() => {
          const out=[];
          document.querySelectorAll('.viz svg').forEach(s=>{
            const vb=s.viewBox.baseVal;
            s.querySelectorAll('text').forEach(t=>{
              let bb; try{bb=t.getBBox()}catch(e){return}
              if(bb.x < -2 || bb.y < -2 || bb.x+bb.width > vb.width+3 || bb.y+bb.height > vb.height+3)
                out.push({fig:s.closest('figure').id, text:t.textContent.slice(0,24),
                          x:Math.round(bb.x), right:Math.round(bb.x+bb.width), w:vb.width});
            });
          }); return out;
        }""")

        # 交互
        t = pg.locator(".points .term, .lead .term, .ch-quote .term").first
        if t.count():
            t.scroll_into_view_if_needed(); t.click(); pg.wait_for_timeout(250)
            result["drawer_open"] = "open" in (pg.locator("#drawer").get_attribute("class") or "")
            result["drawer_title"] = pg.locator("#drawer h3").inner_text() if result["drawer_open"] else ""
            pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
            result["drawer_esc"] = "open" not in (pg.locator("#drawer").get_attribute("class") or "")
        if pg.locator("#tsearch").count():
            pg.locator("#tsearch").fill("zzzz"); pg.wait_for_timeout(200)
            result["search_visible_cards"] = pg.evaluate(
                "[...document.querySelectorAll('.tcard')].filter(c=>c.style.display!=='none').length")
            pg.locator("#tsearch").fill("")
        if pg.locator(".ch-toggle").count():
            pg.locator(".ch-toggle").first.click(); pg.wait_for_timeout(150)
            result["collapse"] = "collapsed" in (pg.locator(".ch-body").first.get_attribute("class") or "")
            pg.locator(".ch-toggle").first.click()
        if pg.locator("#theme").count():
            pg.locator("#theme").click(); pg.wait_for_timeout(150)
            result["dark_theme"] = pg.evaluate("document.body.dataset.theme") == "dark"
            pg.locator("#theme").click()

        # 移动端
        m = b.new_page(viewport={"width": 390, "height": 844})
        m.goto(url, wait_until="load"); m.wait_for_timeout(300)
        result["scroll_width_mobile"] = m.evaluate("document.documentElement.scrollWidth")
        result["client_width_mobile"] = m.evaluate("document.documentElement.clientWidth")

        if a.shots:
            os.makedirs(a.shots, exist_ok=True)
            for name, sel in [("top", "#top"), ("first_viz", ".viz"), ("manual", "#manual")]:
                el = pg.locator(sel).first
                if el.count():
                    el.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
                    pg.screenshot(path=os.path.join(a.shots, name + ".png"))
            m.screenshot(path=os.path.join(a.shots, "mobile.png"))
        b.close()

    bad = []
    if result["page_errors"]: bad.append("JS 报错")
    if result["counts"][".node"] == 0: bad.append("没有分节节点")
    if result["counts"][".viz"] == 0: bad.append("没有可视化图")
    if result["svg_text_overflow"]: bad.append(f"SVG 文字越界 {len(result['svg_text_overflow'])} 处")
    for k, c in [("scroll_width_desktop", "client_width_desktop"), ("scroll_width_mobile", "client_width_mobile")]:
        if result[k] > result[c] + 2: bad.append(f"{k} 横向溢出")
    for k in ["drawer_open", "drawer_esc", "collapse", "dark_theme"]:
        if result.get(k) is False: bad.append(k + " 失效")
    result["verdict"] = "FAIL: " + "; ".join(bad) if bad else "PASS"
    print(json.dumps(result, ensure_ascii=False, indent=1))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
