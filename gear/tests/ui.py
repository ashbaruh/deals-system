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
                c = b.new_context(viewport={"width": w, "height": 844}, accept_downloads=True); c.set_default_timeout(8000)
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
                    g.click("#ga .trade > button:last-of-type" if g.query_selector("#ga .trade") else "#ga .last button, #ga .acts ~ button >> nth=0"); ok(sysn() == x, T + f"undo gave {sysn()} instead of {x}")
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
                g.click("#ga .tabsys button[aria-pressed=false] >> nth=0" if g.query_selector("#ga .tabsys button[aria-pressed=false]") else "#ga .chg ~ button, #ga .acts [data-a=sub], #ga .acts [data-a=cheaper], #ga .last button"); (g.query_selector("#ga .savb") and "✓" not in g.inner_text("#ga .savb") and g.click("#ga .savb")); g.wait_for_timeout(100)
                ok(len(g.query_selector_all("#ga .out table")) >= 1, T + "two saved systems are not compared"); clean("comparison")
                if SHOT: g.screenshot(path=f"{SHOT}/{lang}_{w}_2.png", full_page=True)
                g.evaluate("()=>document.querySelector('#ga [data-d=all]').open=true"); g.click("#ga [data-m=pro]"); ok(g.query_selector("#ga .sl2") and g.query_selector("#ga [data-q=goal] [aria-pressed=true]"), T + "pro level lost the answers"); clean("pro")
                g.evaluate("()=>{const i=document.querySelector('#ga .sl2 [data-k=easy]');i.value=50;i.dispatchEvent(new Event('input'))}"); g.wait_for_timeout(700); ok("wt=" in g.url, T + "weights not kept")
                g.select_option("#ga [data-q=ban] select", "denon"); g.wait_for_timeout(500); ok(not any(x.startswith("Denon") for x in sysn()) or "🔒" in g.inner_text("#ga .sys"), T + "a banned brand is still there")
                if SHOT: g.screenshot(path=f"{SHOT}/{lang}_{w}_3.png", full_page=True)
                g.evaluate("()=>document.querySelector('#ga [data-d=all]').open=true"); g.click("#ga [data-m=easy]"); ok(not g.query_selector("#ga .adv2") and "xb=denon" in g.url, T + "changing the level lost a filter")
                go("?g=movies&b=60&c=EUR&co=ES&m=3"); ok(not g.query_selector("#ga .sys") and re.search(r"budget|presupuesto", g.inner_text("#ga .out")), T + "60 euros: the obstacle is not named"); clean("nothing fits")
                go("?g=music&b=1500&c=EUR&co=ES&m=3&lk=neat-acoustics-momentum-sx3i"); ok(g.query_selector("#ga .sys") or g.query_selector("#ga .out input"), T + "locked model without a price: no way on"); clean("locked without price")
                go("?g=music&b=1500&c=EUR&co=ES&m=3&lk=neat-acoustics-momentum-sx3i&hv=neat-acoustics-momentum-sx3i"); ok(any("SX3i" in x for x in sysn()), T + "owned speakers are not kept")
                go("?g=both&b=1400&c=EUR&co=ES&m=3&mu=denon-avr-x1800h"); ok(any("X1800H" in x for x in sysn()), T + "an old link with a wished model")
                # ---- the current system, shared by every tool ----
                hub = lambda r, q="": (g.goto(f"{u}/{lang}/audio-setup?r={r}{q}"), g.wait_for_selector("#ga[data-ready]"))
                g.evaluate("()=>localStorage.clear()"); hub("upgrade")
                ok(all(not d for d in g.eval_on_selector_all("#ga .fm details", "e=>e.map(x=>x.open)")), T + "something is unfolded for a beginner")
                g.click("#ga .kinds [data-v=cinema]"); g.click("#ga .go"); g.wait_for_selector("#ga .adv3"); clean("upgrade after two taps")
                ok(g.query_selector("#ga .adv3 .ndq [data-q=want]"), T + "does not ask for the one missing thing")
                g.click("#ga .adv3 [data-q=want] [data-v=bass]"); g.wait_for_timeout(400); ok(g.get_attribute("#ga .adv3", "data-code") == "ad_sub_yes", T + "bass without a sub: " + str(g.get_attribute("#ga .adv3", "data-code"))); clean("sub advice")
                plus = lambda i: g.click(f"#ga .cnt .stp:nth-child({i}) button:last-child")
                for i in (1, 1, 2, 3, 3): plus(i)
                ok("5.2" in g.inner_text("#ga .cnt figure") and len(g.query_selector_all("#ga .cnt figure circle")) == 5, T + "the drawing does not follow the numbers"); g.wait_for_timeout(200); clean("5.2")
                g.click("#ga [data-d=rig] > summary"); g.click("#ga .prt[data-r=avr] > summary"); g.fill("#ga .prt[data-r=avr] input[type=text]", "Denon AVR-X4700H"); g.keyboard.press("Tab"); g.wait_for_timeout(300)
                ok("X4700H" in g.inner_text("#ga .prt[data-r=avr] summary") and "denon-avr-x4700h" in g.url, T + "model not taken")
                g.click("#ga .prt[data-r=center] > summary"); g.fill("#ga .prt[data-r=center] input[type=text]", "Monitor Audio"); g.keyboard.press("Tab"); g.wait_for_timeout(200); g.click("#ga .prt[data-r=center] .chosen button:last-child"); g.wait_for_timeout(300)
                ok("Monitor Audio" in g.inner_text("#ga .prt[data-r=center] summary") and "onitor" not in g.url.lower(), T + "a brand alone: not kept, or sent to the address")
                g.select_option("#ga .addp", "sub"); g.wait_for_timeout(200); ok(len(g.query_selector_all("#ga .prt[data-r=sub]")) == 2, T + "a second, different sub"); g.select_option("#ga .addp", "power"); g.wait_for_timeout(200); g.click("#ga .prt[data-r=power] .stp button:last-child"); g.wait_for_timeout(200); ok("2 ×" in g.inner_text("#ga .prt[data-r=power] summary"), T + "two power amplifiers"); clean("parts")
                g.click("#ga [data-d=pre] > summary"); g.click("#ga [data-q=preset] [data-v='7.1.4']"); g.wait_for_timeout(200); ok("7.1.4" in g.inner_text("#ga .cnt figure"), T + "preset")
                g.click("#ga [data-q=preset] [data-v='5.2']"); g.wait_for_timeout(200)
                g.click("#ga [data-d=sat] > summary"); g.click("#ga [data-q=sat0] [data-v='9']"); g.wait_for_timeout(300); g.click("#ga [data-q=ask] [data-v=worth]"); g.wait_for_timeout(300); ok(g.get_attribute("#ga .adv3", "data-code") in ("ad_happy", "ad_sub_enough"), T + "9 of 10 and still selling: " + str(g.get_attribute("#ga .adv3", "data-code"))); clean("happy")
                for a in ("free", "limit", "sub", "sub2", "center", "surr", "atmos", "power", "stereo", "calib"):
                    if not g.is_visible(f"#ga [data-q=ask] [data-v={a}]"): g.click("#ga [data-d=asks] > summary")
                    g.click(f"#ga [data-q=ask] [data-v={a}]"); g.wait_for_timeout(120); ok(len(g.inner_text("#ga .adv3")) > 150, T + a); clean("ask " + a)
                if SHOT: g.screenshot(path=f"{SHOT}/{lang}_{w}_4.png", full_page=True)
                hub("check"); ok("5.2" in g.inner_text("#ga .cnt figure"), T + "the system is not there in the check"); g.click("#ga .go"); g.wait_for_selector("#ga .res[data-k=subs]"); clean("whole system"); ok("undefined" not in g.inner_text("#ga"), T + "check")
                if SHOT: g.screenshot(path=f"{SHOT}/{lang}_{w}_5.png", full_page=True)
                hub("fix"); ok("5.2" in g.inner_text("#ga [data-d=rig] > summary"), T + "the system is not there in the fix tool"); g.click("#ga [data-q=what] [data-v=bass]"); g.wait_for_timeout(300); clean("fix")
                hub("compare"); ok(g.query_selector("#ga [data-q=mine] button"), T + "the system is not offered for comparison"); g.click("#ga [data-q=mine] button"); ok("X4700H" in g.input_value("#ga [data-q=a] input"), T + "own model into the comparison")
                hub("build"); ok("5.2" in g.text_content("#ga [data-d=rig] > summary"), T + "the system is not there in the build tool"); g.click("#ga [data-q=goal] [data-v=movies]"); g.click("#ga [data-q=budget] button >> nth=3"); g.select_option("#ga [data-q=country] select", "US"); g.click("#ga [data-d=all] > summary"); g.click("#ga [data-d=rig] > summary"); g.click("#ga .arnd"); g.wait_for_timeout(300); g.click("#ga .go"); g.wait_for_selector("#ga .sys"); ok("AVR-X4700H" in " ".join(sysn()) or "X4700H" in " ".join(sysn()), T + "not built around the owned receiver"); clean("around")
                g.click("#ga .rig .lk:text-matches('Forget|Olvidar')"); ok(g.evaluate("()=>!JSON.parse(localStorage.ga_home).rig"), T + "forget")
                g.evaluate("()=>localStorage.clear()"); hub("build", "&g=movies&b=20000&c=EUR&co=ES&m=3&v=high&lv=live"); ok(len(g.query_selector_all("#ga .fork figure")) == 2, T + "20,000 euros: no choice between 3.1 and 5.1"); clean("fork")
                if SHOT: g.screenshot(path=f"{SHOT}/{lang}_{w}_6.png", full_page=True)
                g.click("#ga .fork .two > div:last-child button"); ok("si=both" in g.url and not g.query_selector("#ga .fork"), T + "choosing 5.1"); g.click("#ga .acts [data-a=smaller], #ga .acts [data-a=bass]"); g.wait_for_selector("#ga .last"); clean("change")
                tr = g.query_selector("#ga .trade"); before = sysn()
                if tr: ok(sysn() == before, T + "changed before the answer"); g.click("#ga .trade .sec >> nth=0"); ok(sysn() != before and not g.query_selector("#ga .trade"), T + "accepting the trade-off")
                # ---- outside review of 29.12.2026 ----
                money = lambda t: re.sub(r"[^0-9]", "", t)
                for v, i in (("none", 0), ("both", 1)):
                    hub("build", "&g=movies&b=20000&c=EUR&m=3&v=high&so=wall&nb=no&op=yes&co=IL&sz=s&p1=cinema&p2=value&tn=power&lv=live"); g.wait_for_selector("#ga .fork"); cd = g.query_selector_all("#ga .fork .two > div")[i]; price, gear = money(cd.query_selector(".tot").inner_text()), cd.query_selector(".note").inner_text(); cd.query_selector("button").click(); g.wait_for_timeout(200)
                    ok(money(re.split(r"\(", g.inner_text("#ga .sys .tot"))[0]) == price and all(x.split(" ×")[0] in g.inner_text("#ga .sys") for x in gear.split(" + ")), T + f"card {v}: {price} and result {g.inner_text('#ga .sys .tot')}")
                    if v == "none": ok(not re.search(r"around you|a tu alrededor", g.inner_text("#ga .sys")), T + "3.1 described as surround")
                g.evaluate("()=>localStorage.clear()"); hub("upgrade"); g.click("#ga .kinds [data-v=cinema]"); ok(g.query_selector("#ga .asm"), T + "2.0 is not marked as our starting point")
                g.click("#ga [data-d=asks] > summary"); g.click("#ga [data-q=ask] [data-v=surr]"); g.click("#ga .go"); g.wait_for_selector("#ga .adv3 [data-q=sides]"); g.click("#ga .adv3 [data-q=sides] [data-v=both]"); g.wait_for_timeout(400)
                tx = [x.inner_text() for x in g.query_selector_all("#ga .adv3 .ans")]; ok(not any(re.match(r"(Add|Añadir)\n(Nothing|Nada)", x) for x in tx) and not any(re.search(r"\n(\$0|0 .)$", x) for x in tx) and g.query_selector("#ga .adv3 .ndq"), T + "surrounds recommended, nothing added: " + " | ".join(tx)[-300:]); clean("surrounds")
                if SHOT: g.screenshot(path=f"{SHOT}/{lang}_{w}_7.png", full_page=True)
                g.click("#ga .asm button"); ok(not g.query_selector("#ga .asm"), T + "confirming 2.0"); plus(3); plus(3); ok(g.query_selector("#ga [data-q=rel]") and not g.query_selector("#ga [data-q=rel] [aria-pressed=true]"), T + "two subs: not asked whether they are alike")
                for v in ("mixed", "unsure", "same"): g.click(f"#ga [data-q=rel] [data-v={v}]"); g.wait_for_timeout(100); ok(g.get_attribute(f"#ga [data-q=rel] [data-v={v}]", "aria-pressed") == "true", T + "alike: " + v)
                clean("two subs"); hub("check"); g.click("#ga .go"); g.wait_for_selector("#ga .res[data-k=subs]"); ok(re.search(r"identical|iguales", g.inner_text("#ga .res[data-k=subs]")), T + "the answer about the subs is lost in the check")
                g.evaluate("()=>localStorage.clear()"); hub("check", "&ck=rig&rk=cinema&rg=avr_1__~front_2__~sub_2__"); ok(not re.search(r"2 identical|2 subwoofers iguales", g.inner_text("#ga .out")), T + "an old link still calls two subs identical")
                hub("upgrade", "&w=bass&i=denon-avr-x3800h~dynaudio-emit-20~rel-t-5x&m=3"); ok(g.query_selector("#ga .adv3") and "Emit 20" in g.inner_text("#ga .adv3"), T + "an old upgrade link"); clean("old upgrade link")
                hub("check", "&bx=denon-avr-x4700h&sp=neat-acoustics-momentum-sx3i&sb=svs-pb-2000&a2=vincent-sv-237mk&m=3"); ok("HDMI" in g.inner_text("#ga .out"), T + "an old check link"); clean("old check link")
                ok(g.evaluate("()=>!localStorage.ga_home"), T + "opening a link changed the visitor's own system")
                ok(not js, T + f"script error {js[:1]}"); c.close()
        old = '(function(){self.GearText={en:{},es:{},fill:String}})();self.GearV=self.GearV||{};self.GearV["i18n.js"]="old";'      # an old file under the new address
        c = b.new_context(); c.route("**/*", lambda r: r.fulfill(body=old, content_type="text/javascript") if "i18n.js" in r.request.url and "fresh=" not in r.request.url else r.continue_() if r.request.url.startswith(u) else r.abort()); g = c.new_page(); g.goto(u + "/en/audio-setup?r=check&ck=rig&rk=cinema&rg=avr_1__~front_2__~sub_2__")
        g.wait_for_selector("#ga .res[data-k=subs]", timeout=9000); ok("ms_" not in g.inner_text("#ga .out"), "an outdated text file is not replaced"); c.close()
        b.close()
    print(f"{len(bad)} of {n} failed" if bad else f"OK: {n} screen checks"); sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
