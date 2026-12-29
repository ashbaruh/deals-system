"""The growth pages and the five calculators in a real browser: English and Spanish, phone and desktop.
  PYTHONPATH=. python3 -m growth.ui [shots folder]      uses public/ (build the site first)"""
import glob
import re
import sys

from playwright.sync_api import sync_playwright

from growth.pages import WIDGETS, data, url
from growth.topics import PAGES
from tools.user_check import ROOT, serve
from webgen import gear_pages as GP

SHOT = sys.argv[1] if len(sys.argv) > 1 else ""
bad, n = [], 0
ENG = re.compile(r"\b(the|your|you|with|and|not|from|this|that|is|are|driven|stated|maker's?|figure|only|needs?|yes|speakers?|amplifier|seat|room|price|power|measured|condition)\b", re.I)
HOLE = re.compile(r"undefined|NaN|\{\w+\}|\[object|\bnull\b")
FULL = {"en": re.compile(r"not published|publishes no\b", re.I), "es": re.compile(r"no publicado|no publica\b", re.I)}      # we know what our source shows, not what a maker never printed
Q = {"amp": "a=marantz-pm6007&sp=polk-audio-monitor-xt20&d=3", "spl": "w=50&s=87&d=3", "layout": "sofa=wall&sides=both&ceil=no", "sub": "sp=polk-audio-monitor-xt20&a=cambridge-audio-axa35&sb=elac-debut-3-0-ds103", "compare": "kind=speaker&x=polk-audio-monitor-xt20&y=mission-lx-1-mkii"}


def ok(c, m):
    global n
    n += 1
    if not c:
        bad.append(m)
        print("FAIL", m)


def main():
    exe = (glob.glob("/usr/bin/google-chrome*") + [None])[0]
    S = {s["id"]: s for s in data()["scenarios"]}
    with serve(ROOT / "public") as u, sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe)
        for lang in ("en", "es"):
            for w in (390, 1280):
                T = f"{lang}/{w} "
                c = b.new_context(viewport={"width": w, "height": 844}, permissions=["clipboard-read", "clipboard-write"], locale="en-GB" if lang == "en" else "es-ES"); c.set_default_timeout(8000)
                asked, js = [], []

                def net(r):
                    x = r.request.url
                    asked.append(x)
                    # the frame previews and copied codes point at dealim.net: answer them from this build
                    if x.startswith("https://dealim.net/"):
                        return r.fulfill(response=r.fetch(url=u + x[18:]))
                    return r.continue_() if x.startswith((u, "data:", "blob:")) else r.abort()
                c.route("**/*", net)
                g = c.new_page()
                g.on("pageerror", lambda x: js.append(str(x)))

                def look(name, box="article.gp, div.gp"):
                    t = g.inner_text(box)
                    ok(not HOLE.search(t), T + name + ": broken text " + str(HOLE.search(t)))
                    ok(g.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, T + name + ": sideways scroll")
                    ok(not FULL[lang].search(re.sub(r"(ohm|mínimo|minimum|dato|figure|tu receptor)[^.]*", "", t)), T + name + ": says a figure was never published")
                    ok(not js, T + name + ": " + str(js[:2])); js.clear()

                def english(name, sel):
                    if lang == "es":
                        t = " ".join(g.eval_on_selector_all(sel, "e=>e.filter(x=>x.offsetParent).map(x=>x.innerText)"))
                        t = re.sub("|".join(re.escape(x) for x in NAMES), " ", t)
                        m = [x[0] for x in ENG.finditer(t)]
                        ok(not m, T + name + ": English on the Spanish page " + str(m[:5]))
                NAMES = sorted({x["brand"] + " " + x["model"] for x in data()["lite"]["items"]}, key=len, reverse=True)

                # ---- pages
                for k in PAGES:
                    r = g.goto(u + url(lang, k)); g.wait_for_timeout(300)
                    ok(r.status == 200, T + k + " opens"); [d.evaluate("d=>d.open=true") for d in g.query_selector_all("details.oldf")]
                    look(k); english(k, "article.gp h1, article.gp > p:not(.m), article.gp > ul:not(:last-of-type) li, .gc")
                    for f in g.query_selector_all(".gfi"):                          # the table search really narrows
                        rows = "t=>t.parentNode.querySelectorAll('tbody tr:not([hidden])').length"; a = f.evaluate(rows); f.fill("audio"); z = f.evaluate(rows); f.fill("zzzz"); ok(0 < z < a or key_small(a), T + k + f": table search {a} {z}"); ok(f.evaluate(rows) == 0, T + k + ": table search shows no-match rows"); f.fill("")
                    if k in ("tt", "subamp"):
                        t = g.inner_text("article.gp table >> nth=0"); ok(("not verified" if lang == "en" else "sin verificar") in t, T + k + ": partial sockets are not marked")
                    if SHOT: g.screenshot(path=f"{SHOT}/{lang}_{w}_{k}.png", full_page=True)
                    if PAGES[k].get("tool"):
                        h = g.get_attribute("article.gp a.gbtn", "href"); g.goto(u + h); g.wait_for_selector("#ga[data-ready]"); ok(not js and not HOLE.search(g.inner_text("#ga")), T + k + ": the button opens a broken tool")

                # ---- five calculators, on a page of ours and as a frame on another site
                for k in WIDGETS:
                    home = next((x for x in PAGES if PAGES[x]["calc"] == k), None)
                    for where, addr in (("page", home and url(lang, home) + "?" + Q[k]), ("frame", f"/{lang}/audio/w/{k}")):
                        if not addr: continue
                        N = f"calc {k} {where}"; asked.clear(); g.goto(u + addr); g.wait_for_selector(".gc .gca a"); first = g.inner_text(".gco"); look(N, ".gc"); english(N, ".gc")
                        link = g.get_attribute(".gca a", "href"); ok(("ref=aud_embed_" + k if where == "frame" else "slot=calc_" + k) in link, T + N + ": link tag " + link)
                        if k in ("amp", "spl"):
                            g.fill(".gcr input", "9"); ok(g.inner_text(".gco") != first, T + N + ": distance changes nothing")
                            g.fill(".gcr input", ""); look(N + " empty distance", ".gc")
                        if k == "spl":
                            g.fill(".gcf input >> nth=0", "5"); short = g.get_attribute(".gch", "class"); g.fill(".gcf input >> nth=0", "1500"); ok("no" in short and "ok" in g.get_attribute(".gch", "class"), T + N + ": 5 W and 1500 W give the same verdict")
                            g.fill(".gcf input >> nth=0", ""); ok(not g.query_selector(".gch"), T + N + ": an answer without watts")
                        if k in ("amp", "sub", "compare"):                           # search, pick with the keyboard, no match, own figures
                            i = g.query_selector(".gcp input"); i.fill("polk" if k != "amp" else "denon x3"); g.wait_for_selector(".gcs button"); m = len(g.query_selector_all(".gcs button")); ok(m > 0, T + N + ": search"); i.press("Enter"); g.wait_for_timeout(60); look(N + " picked", ".gc"); ok(i.input_value().lower().startswith("polk" if k != "amp" else "denon"), T + N + ": pick")
                            i.fill("qqqq"); ok(g.query_selector(".gcs p"), T + N + ": no-match line"); i.press("Escape")
                        if k == "amp":
                            g.click(".gcp details summary >> nth=0"); g.fill(".gcp details input >> nth=0", "60"); ok(g.query_selector(".gch"), T + N + ": own watts give no answer"); look(N + " own figures", ".gc")
                        if k == "sub":
                            g.click(".gcp details summary"); g.fill(".gcp details input", "55"); ok(re.search(r"\b80\b", g.inner_text(".gch")), T + N + ": 55 Hz gives " + g.inner_text(".gch")); g.select_option(".gcf select", "1"); look(N + " own figure", ".gc")
                        if k == "layout":
                            seen = set()
                            for s0 in ("wall", "free", ""):
                                for s1 in ("both", "one", "none", ""):
                                    for s2 in ("yes", "no", ""):
                                        for x, v in enumerate((s0, s1, s2)): g.select_option(f".gcf select >> nth={x}", v)
                                        seen.add(g.inner_text(".gch")); ok(not HOLE.search(g.inner_text(".gco")), T + N + f" {s0} {s1} {s2}")
                            ok(len(seen) >= 3, T + N + ": the answers change nothing")
                        if k == "compare":
                            for t in ("amp", "avr", "sub", "speaker"):
                                g.select_option(".gcf select", t)
                                for x in (0, 1): i = g.query_selector_all(".gcp input")[x]; i.fill("a"); g.wait_for_timeout(30); g.query_selector_all(".gcp")[x].query_selector_all(".gcs button")[x].click()
                                ok(g.query_selector(".gco table"), T + N + ": no table for " + t); look(N + " " + t, ".gc"); english(N + " " + t, ".gc")
                        if where == "frame":
                            ok(not [x for x in asked if "/ev/" in x or "cloudflareinsights" in x], T + N + ": the frame counts visitors"); ok(not c.cookies() and g.evaluate("localStorage.length") >= 0, T + N + ": cookie")
                        elif k != "layout":
                            g.goto(u + addr); g.wait_for_selector(".gca button"); g.click(".gca button"); g.wait_for_timeout(80); t = g.evaluate("navigator.clipboard.readText()"); ok(t.startswith("https://dealim.net" + url(lang, home)) and "ref=aud_share" in t, T + N + ": copied " + t); d = c.new_page(); d.goto(u + t[18:]); d.wait_for_selector(".gca a"); ok(d.inner_text(".gco ul, .gco table") == g.inner_text(".gco ul, .gco table"), T + N + ": the copied link shows another result"); d.close()
                        g.goto(u + link); g.wait_for_selector("#ga[data-ready]"); g.wait_for_timeout(200); t = g.inner_text("#ga"); ok(not js and not HOLE.search(t), T + N + ": the tool behind the link " + str(js[:1])); js.clear()

                # ---- embed kit: every calculator, both languages, both widths, both heights
                g.goto(u + GP.url(lang, "embed")); look("embed"); english("embed", "article.gp > ul li, article.gp > p, article.gp h2, .gk label")
                for k in (*WIDGETS, "full"):
                    for l2 in ("en", "es"):
                        g.select_option("#gek", k); g.select_option("#gel", l2); g.select_option("#gez", "480"); g.select_option("#gey", "1"); code = g.input_value("#gec"); path = "widget" if k == "full" else "w/" + k
                        ok(f'src="https://dealim.net/{l2}/audio/{path}"' in code and 'width="480"' in code and (("<script>" in code) == (k != "full")), T + f"embed code {k} {l2}: {code[:120]}")
                        g.frame_locator("#gep iframe").locator(".gc .gca a" if k != "full" else "body").first.wait_for(); ok(g.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, T + f"embed preview {k}: sideways scroll")
                        if w == 390 and k != "full":                                   # the copied line on somebody else's page
                            d = c.new_page(); d.route("https://blog.example/*", lambda r, *, code=code: r.fulfill(body="<!doctype html><meta name=viewport content='width=device-width'><body style='margin:8px'><p>x</p>" + code, content_type="text/html")); d.goto("https://blog.example/post"); d.frame_locator("iframe").locator(".gca a").wait_for(); d.wait_for_timeout(250)
                            hi, inner = d.evaluate("document.querySelector('iframe').getBoundingClientRect().height"), d.frames[1].evaluate("document.body.getBoundingClientRect().height"); ok(abs(hi - inner) < 12, T + f"embed {k} {l2}: frame {hi}, content {inner}"); ok(d.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, T + f"embed {k}: wider than the host page"); d.close()
                g.click("#geb"); g.wait_for_timeout(60); ok(g.evaluate("navigator.clipboard.readText()").replace("\r", "") == g.input_value("#gec"), T + "copy code"); ok(not js, T + "embed: " + str(js[:2])); js.clear()

                # ---- scenario library: each card opens the tool on the very same answer
                g.goto(u + url(lang, "lib")); look("library"); english("library", ".gsc h3, .gsc p:not(.m), .gsc li"); cards = g.eval_on_selector_all(".gsc article", "e=>e.map(x=>[x.id,x.innerText,x.querySelector('a.gbtn').getAttribute('href')])"); ok(len(cards) == len(S), T + f"{len(cards)} cards of {len(S)}")
                if SHOT: g.screenshot(path=f"{SHOT}/{lang}_{w}_lib.png", full_page=True)
                for i, txt, h in cards:
                    if w == 1280 and i not in list(S)[::6]: continue                    # all of them on the phone, a sample on the desktop
                    g.goto(u + h); g.wait_for_selector("#ga[data-ready]"); g.wait_for_function("()=>!document.getElementById('ga').hasAttribute('aria-busy')"); t = " ".join(g.inner_text("#ga").split()); o = S[i]["out"][lang]
                    ok(not js and not HOLE.search(t), T + i + ": broken " + str(js[:1])); js.clear()
                    low, flat = t.lower(), lambda x: " ".join(x.split()).lower()
                    if S[i]["r"] == "build":
                        miss = [x for x in (re.sub(r" ×\d+$", "", x) for x in g.eval_on_selector_all("#ga .sys .row b:first-child", "e=>e.map(x=>x.textContent.trim())")) if re.search(r"[a-zA-Z]{3}", x) and not re.search(r"[$£€]", x) and x not in " ".join(txt.split())]
                        ok(not miss and g.query_selector("#ga .sys"), T + i + f": the tool shows {miss}"); ok(re.sub(r"[^\d]", "", o["head"].split(",", 1)[1]) in re.sub(r"[^\d]", "", t), T + i + ": another total than " + o["head"])
                    elif S[i]["r"] == "check": miss = [x for x in o["notes"] if flat(x) not in low]; ok(o["notes"] and not miss, T + i + f": the tool does not say {miss}")
                    elif S[i]["r"] == "upgrade": ok(flat(o["head"].split(". ", 1)[1]) in low, T + i + ": the tool does not say “" + o["head"][:90] + "”")
                    else: ok(all(flat(x) in low for x in o["parts"]) and (lang == "es" or flat(o["head"]) in low), T + i + ": the tool does not say “" + o["head"][:90] + "”")
                c.close()
        b.close()
    print(f"growth ui: {n} checks, {len(bad)} failed")
    return len(bad)


def key_small(a):
    return a < 40


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
