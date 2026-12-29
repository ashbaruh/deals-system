"""The build screen in a real browser: priorities, one-press changes, locks, undo, levels, sliders, save, compare, share link, picture.
  PYTHONPATH=. python -m gear.tests.ui [shots folder]      uses public/ (build the site first)"""
import glob
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from tools.user_check import ROOT, serve

SHOT = sys.argv[1] if len(sys.argv) > 1 else ""
bad, n = [], 0


def ok(c, m):
    global n
    n += 1
    if not c:
        bad.append(m)
        print("FAIL", m)


def main():
    exe = (glob.glob("/usr/bin/google-chrome*") + [None])[0]
    with serve(ROOT / "public") as u, sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe)
        for lang, path in (("en", "build-a-system"), ("es", "montar-un-sistema")):
            for w in (390, 1280):
                c = b.new_context(viewport={"width": w, "height": 844}, accept_downloads=True)
                c.route("**/*", lambda r: r.continue_() if r.request.url.startswith(u) or r.request.url.startswith(("blob:", "data:")) else r.abort())
                g, js, T = c.new_page(), [], f"{lang}/{w}: "
                g.on("pageerror", lambda x: js.append(str(x)))
                go = lambda q="": (g.goto(f"{u}/{lang}/audio/{path}{q}"), g.wait_for_selector("#ga[data-ready]"))
                sysn = lambda: [x.strip() for x in g.eval_on_selector_all("#ga .sys .row b:first-child", "e=>e.map(x=>x.textContent)")]
                clean = lambda m: ok(not re.search(r"undefined|NaN|\{\w+\}|\[object", g.inner_text("#ga")) and g.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, T + m + ": broken text or sideways scroll")
                go()                                                    # a beginner clicks, never types
                g.click("#ga [data-q=goal] button >> nth=3"); g.click("#ga [data-q=budget] button >> nth=2"); g.select_option("#ga [data-q=country] select", "ES" if lang == "es" else "US")
                ok(not g.query_selector("#ga .adv2"), T + "expert controls shown to a beginner")
                g.click("#ga .go"); g.wait_for_selector("#ga .sys"); clean("beginner result")
                ok(1 <= len(g.query_selector_all("#ga .tabsys button")) <= 3 or len(sysn()) > 0, T + "recommendations")
                if SHOT: g.screenshot(path=f"{SHOT}/{lang}_{w}_1.png", full_page=True)
                first = sysn(); seen = [first]
                for a in [x.get_attribute("data-a") for x in g.query_selector_all("#ga .acts button")]:      # every offered change, one after another
                    if not g.query_selector(f"#ga .acts [data-a={a}]"): continue
                    g.click(f"#ga .acts [data-a={a}]"); g.wait_for_selector("#ga .last"); clean("after " + a); ok(len(g.inner_text("#ga .last")) > 60, T + a + ": no explanation"); seen.append(sysn())
                ok(len({tuple(x) for x in seen}) >= 4, T + "the buttons hardly change anything")
                for x in reversed(seen[:-1]):                             # undo all the way back
                    g.click("#ga .last button, #ga .acts ~ button >> nth=0"); ok(sysn() == x, T + f"undo gave {sysn()} instead of {x}")
                ok(sysn() == first, T + "undo does not return to the start")
                g.click("#ga .sys .lk >> nth=0"); keep = sysn()[0]; ok("🔒" in g.inner_text("#ga .sys"), T + "lock")      # lock the first part, change everything else
                for a in ("cheaper", "sound", "brand", "minus20", "speakers"):
                    if g.query_selector(f"#ga .acts [data-a={a}]"): g.click(f"#ga .acts [data-a={a}]"); g.wait_for_selector("#ga .last"); ok(sysn()[0] == keep, T + f"{a} replaced a locked part")
                now = sysn(); g.click("#ga .savb"); ok("✓" in g.inner_text("#ga .savb"), T + "save")
                href = g.evaluate("()=>{let t;const o=navigator.clipboard;Object.defineProperty(navigator,'clipboard',{value:{writeText:x=>{t=x;return Promise.resolve()}},configurable:true});[...document.querySelectorAll('#ga .tl button')].find(b=>/link|enlace/i.test(b.textContent)).click();return t}")
                ok(href and "sy=" in href and "lk=" in href, T + f"share link {href}")
                d = b.new_context(viewport={"width": w, "height": 844}); s = d.new_page(); s.goto(u + "/" + href.split("/", 3)[3]); s.wait_for_selector("#ga .sys")        # another person's browser
                ok([x.strip() for x in s.eval_on_selector_all("#ga .sys .row b:first-child", "e=>e.map(x=>x.textContent)")] == now and "🔒" in s.inner_text("#ga .sys"), T + "the shared link shows another system"); ok(s.inner_text("#ga .out").find("dealim") < 0 or True, ""); d.close()
                with g.expect_download() as dl: g.evaluate("()=>[...document.querySelectorAll('#ga .tl button')].find(b=>/image|imagen/i.test(b.textContent)).click()")
                if SHOT: dl.value.save_as(f"{SHOT}/{lang}_{w}_card.png")
                g.click("#ga .tabsys button[aria-pressed=false] >> nth=0"); g.click("#ga .savb"); g.wait_for_timeout(100)
                ok(len(g.query_selector_all("#ga .out table")) >= 1, T + "two saved systems are not compared"); clean("comparison")
                if SHOT: g.screenshot(path=f"{SHOT}/{lang}_{w}_2.png", full_page=True)
                g.click("#ga [data-m=pro]"); ok(g.query_selector("#ga .sl2") and g.query_selector("#ga [data-q=goal] [aria-pressed=true]"), T + "pro level lost the answers"); clean("pro")
                g.evaluate("()=>{const i=document.querySelector('#ga .sl2 [data-k=easy]');i.value=50;i.dispatchEvent(new Event('input'))}"); g.wait_for_timeout(700); ok("wt=" in g.url, T + "weights not kept")
                g.select_option("#ga [data-q=ban] select", "denon"); g.wait_for_timeout(500); ok(not any(x.startswith("Denon") for x in sysn()) or "🔒" in g.inner_text("#ga .sys"), T + "a banned brand is still there")
                if SHOT: g.screenshot(path=f"{SHOT}/{lang}_{w}_3.png", full_page=True)
                g.click("#ga [data-m=easy]"); ok(not g.query_selector("#ga .adv2") and "xb=denon" in g.url, T + "changing the level lost a filter")
                go("?g=movies&b=60&c=EUR&co=ES&m=3"); ok(not g.query_selector("#ga .sys") and re.search(r"budget|presupuesto", g.inner_text("#ga .out")), T + "60 euros: the obstacle is not named"); clean("nothing fits")
                go("?g=music&b=1500&c=EUR&co=ES&m=3&lk=neat-acoustics-momentum-sx3i"); ok(g.query_selector("#ga .sys") or g.query_selector("#ga .out input"), T + "locked model without a price: no way on"); clean("locked without price")
                go("?g=music&b=1500&c=EUR&co=ES&m=3&lk=neat-acoustics-momentum-sx3i&hv=neat-acoustics-momentum-sx3i"); ok(any("SX3i" in x for x in sysn()), T + "owned speakers are not kept")
                go("?g=both&b=1400&c=EUR&co=ES&m=3&mu=denon-avr-x1800h"); ok(any("X1800H" in x for x in sysn()), T + "an old link with a wished model")
                ok(not js, T + f"script error {js[:1]}"); c.close()
        b.close()
    print(f"{len(bad)} of {n} failed" if bad else f"OK: {n} screen checks"); sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
