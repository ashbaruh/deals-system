"""A visitor in a real browser (Ash, 24.12.2026: search was broken for weeks because no check ever used the site).
Searches, opens deals, switches tabs and languages, uses the audio tool and the coupon calculator, on a phone and a computer.
Reads the buy links but never opens them, and talks to no other server, so clicks and visits are not counted.

    python -m tools.user_check                  # the site in public/
    python -m tools.user_check https://dealim.net
"""
import contextlib
import functools
import http.server
import json
import pathlib
import re
import sys
import threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
AFF = re.compile(r"^https://[^/]+/g/.*[?&]subid=(he|es|en)_")
SEEN = "e=>[...document.querySelectorAll(e)].filter(x=>x.offsetParent).length"


class _H(http.server.SimpleHTTPRequestHandler):
    """Same addresses as Cloudflare Pages: /x serves x.html, a missing page answers 404."""

    def translate_path(self, path):
        p = pathlib.Path(super().translate_path(path.split("?")[0]))
        h = p.with_name(p.name + ".html")
        return str(h if not p.exists() and h.exists() else p)

    def log_message(self, *a):
        pass


@contextlib.contextmanager
def serve(folder):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_H, directory=str(folder)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{s.server_port}"
    finally:
        s.shutdown()


def _num(t: str) -> float:
    t = re.sub(r"[^\d.,]", "", t or "")
    if re.search(r",\d\d$", t):
        t = t.replace(".", "").replace(",", ".")
    return float(t.replace(",", "") or 0)


class Visit:
    def __init__(self, page, base):
        self.g, self.base, self.bad, self.step, self.js = page, base, [], "", []
        page.on("pageerror", lambda e: self.js.append(str(e)[:120]))

    def fail(self, what):
        self.bad.append(f"{self.step}: {what}")

    def ok(self, cond, what):
        if not cond:
            self.fail(what)
        return bool(cond)

    def open(self, path):
        r = self.g.goto(self.base + path, wait_until="load", timeout=45000)
        return r.status if r else 0

    def n(self, css):
        return self.g.evaluate(SEEN, css)

    def do(self, step, fn, *a):
        """One broken step is reported and the visit goes on."""
        self.step, self.js[:] = step, []
        try:
            fn(*a)
        except Exception as e:  # noqa: BLE001
            self.fail(f"stopped ({type(e).__name__}: {str(e).splitlines()[0][:110]})")
        for m in dict.fromkeys(self.js):
            self.fail(f"script error: {m}")

    # ---- steps
    def home(self, lang):
        self.ok(self.open(f"/{lang}/") == 200, "does not open")
        self.ok(self.n(".deal-row") >= 40, "too few deals on the page")
        self.ok(self.g.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, "page scrolls sideways")
        links = self.g.eval_on_selector_all(".deal-row .go-btn", "a=>a.map(x=>x.href)")
        self.ok(links and all(AFF.search(x) for x in links), "a buy button is not an affiliate link")

    def search(self, lang):
        self.open(f"/{lang}/")
        items = self.g.evaluate("l=>fetch('/'+l+'/search.json').then(r=>r.json())", lang)
        if not self.ok(len(items) >= 400, f"index has only {len(items)} items"):
            return
        # a word from a deal that is NOT on the home page: the search must cover the whole site
        x = next(i for i in items[200:] if re.search(r"[^\W\d_]{5,}", i[0]) and not i[1].startswith("/"))
        word = max(re.findall(r"[^\W\d_]{5,}", x[0]), key=len)
        self.g.fill("#q", "")
        self.g.type("#q", word)
        self.g.wait_for_selector("#found .hcard", timeout=8000)
        hits = self.g.eval_on_selector_all("#found .hcard", "a=>a.map(x=>[x.getAttribute('href'),x.querySelector('.t').textContent,x.querySelector('.price').textContent])")
        extra = {}
        for i in items:                          # the hand-picked audio gear shares one address (the audio category), so its texts are read together: 30.12.2026 a right result failed here and held the site back
            extra[i[1]] = extra.get(i[1], "") + " " + (i[0] + " " + i[5]).lower()
        self.ok(all(word.lower() in extra.get(h[0].split("/deal/")[-1], extra.get(h[0], h[1].lower())) for h in hits), f"results that do not match '{word}'")
        self.ok(any(h[0].endswith(x[1]) for h in hits) or len(hits) >= 60, "a deal of the site is not found")
        self.ok(self.n(".deal-row") == 0, "all the other deals stay on the screen")
        self.g.fill("#q", "qzxqzx")
        self.g.wait_for_timeout(200)
        self.ok(self.n("#found .hcard") == 0 and self.n(".deal-row") == 0 and self.n("#none") == 1
                and len(self.g.inner_text("#none").strip()) > 5, "a word with no results does not say so")
        self.g.fill("#q", "")
        self.g.wait_for_timeout(200)
        self.ok(self.n(".deal-row") >= 40, "clearing the search does not bring the deals back")
        self.g.fill("#q", word)
        self.g.wait_for_selector("#found .hcard >> visible=true", timeout=5000)
        self.g.locator("#found .hcard[href*='/deal/']").first.click()
        self.g.wait_for_selector("article.deal h1", timeout=15000)
        want = next(h[2] for h in hits if "/deal/" in h[0])
        self.ok(abs(_num(self.g.text_content("article.deal .price")) - _num(want)) < 0.02, "price differs between the results and the deal page")
        self.deal_page(lang)
        self.g.fill("#q", word)                 # searching from an inner page
        self.g.press("#q", "Enter")
        self.g.wait_for_selector("#found .hcard", timeout=15000)
        self.ok(f"/{lang}/" in self.g.url, "search from a deal page goes to the wrong place")

    def deal_page(self, lang):
        href = self.g.get_attribute("a.go", "href") or ""
        self.ok(AFF.search(href) and AFF.search(href)[1] == lang, "the buy button on the deal page is not our affiliate link")
        self.ok(self.g.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, "deal page scrolls sideways")

    def tabs(self, lang):
        self.open(f"/{lang}/")
        for k in ("off", "new", "heat"):
            self.g.click(f".tabs button[data-k={k}]")
            v = self.g.evaluate("k=>[...document.querySelectorAll('.deal-row')].slice(0,20).map(x=>parseFloat(x.dataset[k])||0)", k)
            self.ok(v == sorted(v, reverse=True) and len(v) == 20, f"tab '{k}' does not sort")

    def categories(self, lang):
        self.open(f"/{lang}/")
        links = self.g.eval_on_selector_all("header nav a[href*='/niche/']", "a=>[...new Set(a.map(x=>x.getAttribute('href')))]")
        self.ok(len(links) >= 15, f"only {len(links)} categories in the menu")
        for h in links:
            if not self.ok(self.open(h) == 200, f"{h} does not open"):
                continue
            self.ok(self.n(".deal-row:not(.expired),.hcard:not(.expired)") >= 3, f"{h} is nearly empty")

    def language(self, lang):
        other = {"he": "es", "es": "en", "en": "he"}[lang]
        self.open(f"/{lang}/")
        self.g.click(f".langbar a[hreflang={other}]")
        self.g.wait_for_url(re.compile(rf"/{other}/"), timeout=15000)
        self.ok(self.g.evaluate("document.documentElement.lang") == other, "language switch shows the wrong language")

    def coupons(self, lang):
        self.ok(self.open(f"/{lang}/coupons") == 200, "does not open")
        shown, promise = self.n(".cpwrap"), re.search("קודים פעילים|códigos activos|Active Now", self.g.title())
        self.ok(shown or not promise, "the title promises active codes and there are none")
        text = self.g.evaluate("()=>{const b=document.body.cloneNode(true);b.querySelectorAll('script,style').forEach(x=>x.remove());return b.textContent}")      # hidden text too: a crawler reads it (30.12.2026)
        ended = re.search("אין לנו קוד פעיל|הקודים של השבוע הסתיימו|ningún código activo|códigos de esta semana han terminado|no active AliExpress code|week's codes have ended", text)
        self.ok(bool(shown) != bool(ended), "the page says both that there are codes and that there are none, or neither")
        if not shown or not self.g.query_selector("#cs") or not self.n("#calc"):
            return
        k = sorted(json.loads(self.g.text_content("#cd"))["k"], key=lambda x: x["m"])
        top = max((x for x in k if x["m"] <= k[-1]["m"]), key=lambda x: x["o"])
        self.g.fill("#cs", str(k[-1]["m"]))
        self.ok(top["c"] in (self.g.text_content("#co") or ""), "calculator does not give the best code")
        self.g.fill("#cs", str(max(k[0]["m"] - 1, 0.5)))
        first = self.g.text_content("#co p") or ""
        self.ok(not any(x["c"] in first for x in k), "calculator gives a code below its minimum")

    def audio(self, lang):
        self.ok(self.open(f"/{lang}/audio-setup") == 200, "does not open")
        self.g.evaluate("()=>{const d=document.getElementById('oldf');if(d)d.open=true}")      # folded in en/es since the redesign of 29.12.2026
        opts = {g: self.g.eval_on_selector_all(f"#su button[data-g={g}]", "a=>a.map(x=>x.dataset.v)") for g in "sdb"}
        chains = 0
        for s in opts["s"]:
            for d in opts["d"]:
                for b in opts["b"]:
                    for g, v in (("s", s), ("d", d), ("b", b)):
                        self.g.evaluate("a=>document.querySelector(`#su button[data-g=${a[0]}][data-v='${a[1]}']`).click()", [g, v])
                    r = self.g.evaluate("""()=>[...document.querySelectorAll('#out .chain')].map(c=>[c.querySelector('.tot').textContent,
                        [...c.querySelectorAll('.bx span')].map(x=>x.textContent),[...c.querySelectorAll('.bx a')].map(x=>x.href)])""")
                    chains += len(r)
                    name = f"{s}-{d}-{b}"
                    if not r and not self.g.query_selector("#out .box"):
                        self.fail(f"{name} shows nothing")
                    for tot, prices, links in r:
                        t = _num(tot.split(":")[-1])
                        self.ok(abs(t - sum(_num(p.split("·")[0]) for p in prices)) < 0.05, f"{name}: wrong total")
                        self.ok(float(b) == 0 or t <= float(b) + 0.01, f"{name}: over the budget")
                        self.ok(all(AFF.search(x) for x in links), f"{name}: a link is not an affiliate link")
        self.ok(chains >= 40, f"only {chains} setups in total")
        self.g.click("#rq summary")                         # the copyable question for forums (25.12)
        self.g.fill("[data-r=country]", "Testland")
        q = self.g.input_value("#rqt")
        self.ok("Testland" in q and "http" not in q and "undefined" not in q, "the forum question is wrong")

    def advisor(self, lang):
        """Audio advisor (28.12.2026; six routes since 31.12): every route from a share link, a visitor without models, a missing model, the counting pages."""
        import webgen.gear_pages as G
        r = lambda k, q="": G.url(lang, "route", k) + q
        done = lambda: self.g.wait_for_selector("#ga[data-ready]", timeout=15000)
        cases = {"build": "?g=both&b=1500&c=USD&m=3&so=wall&si=one", "upgrade": "?w=bass&i=denon-avr-x4700h~svs-pb-2000", "fix": "?x=speech", "amp": "?sp=focal-aria-evo-x-n2&b=1000&c=EUR&m=3&co=ES",
                 "check": "?s=tv&bx=denon-avr-x4700h&sp=neat-acoustics-momentum-sx3i&sb=svs-pb-2000&a2=vincent-sv-237mk&m=3", "compare": "?ma=svs-pb-2000&mb=svs-pb-2000-pro"}
        for k, q in cases.items():
            self.ok(self.open(r(k, q)) == 200, f"{k} does not open")
            done()
            t = self.g.inner_text("#ga .out")
            self.ok(len(t) > 150 and not re.search(r"undefined|NaN|\{\w+\}|\[object", t), f"{k}: no proper result")
            self.ok(self.g.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, f"{k} scrolls sideways")
            self.ok(not self.g.query_selector("#ga a[href*='/g/'], #ga a[href*='aliexpress']"), f"{k}: a buy link in the neutral tool")
        self.open(r("build"))
        done()
        self.g.click("#ga [data-q=goal] button >> nth=1")
        self.g.fill("#ga [data-q=budget] input", "60")
        self.g.click("#ga .go")
        self.g.wait_for_selector("#ga:not([aria-busy]) .out .res", timeout=9000)      # the tap answers at once, the result follows
        self.ok(self.g.query_selector("#ga .out .res") and not self.g.query_selector("#ga .out .pts"), "a budget of 60 still shows a system")
        self.g.fill("#ga [data-q=budget] input", "1200")
        self.g.wait_for_selector("#ga .out .pts", timeout=5000)
        self.open(r("fix", "?x=bass"))
        done()
        self.g.click("#ga .out .worse")
        self.ok(self.g.query_selector("#ga .out .warnb"), "a change for the worse is not undone")
        self.open(r("check"))
        done()
        m = self.g.query_selector("#ga [data-q=box]")
        m.query_selector("summary").click()
        m.query_selector(".man input[type=number]:visible").fill("50")
        m.query_selector(".man .sec").click()
        self.g.click("#ga .go")
        self.g.wait_for_selector("#ga:not([aria-busy]) .out .res", timeout=9000)      # the tap answers at once, the result follows
        self.ok(self.g.query_selector("#ga .out .res"), "a typed-in model gives no answer")
        self.ok("x-" not in self.g.url, "a typed-in model leaked into the address")
        for k in ("layouts", "catalog", "embed"):
            self.ok(self.open(G.url(lang, k)) == 200 and self.g.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, f"{k} page")
        for k in G.TOPICS:
            self.ok(self.open(G.url(lang, "topic", k)) == 200 and self.n("main .gbtn") and self.g.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, f"{k} page")
        self.ok(self.open(f"/{lang}/audio/widget") == 200 and self.open(f"/ev/{lang}-build-start") == 200, "widget or counting page is missing")
        self.open(f"/{lang}/audio-setup?de=tv&a=pas&p=100&ref=x")
        self.ok(self.g.evaluate("document.getElementById('oldf').compareDocumentPosition(document.getElementById('adv'))&4"), "an old link no longer shows the cable finder first")
        self.ok(not self.js, f"script error {self.js[:1]}")

    def growth(self, lang):
        """Question pages, case library and small calculators (29.12.2026): if one is gone or dead, the previous version of the site stays online."""
        from growth import pages as P
        m = self.g.evaluate("()=>fetch('/sitemap-audio.xml').then(r=>r.ok?r.text():'')")
        for k in [*P.PAGES, "lib"]:
            u = P.url(lang, k)
            self.ok(self.open(u) == 200 and P.BASE + u + "<" in m, f"{u} is missing")
            if k != "lib" and P.PAGES[k]["calc"]:
                self.g.wait_for_selector(".gc .gca a", timeout=9000)
        self.ok(self.n(".gsc article") >= 25, "the case library is nearly empty")
        for k in P.WIDGETS:
            self.ok(self.open(f"/{lang}/audio/w/{k}") == 200, f"calculator {k} is missing")
            self.g.wait_for_selector(".gc .gca a", timeout=9000)
        self.open(f"/{lang}/")
        self.ok(self.g.query_selector("a.audio-home"), "the home page does not link to the audio tool")
        self.ok(not self.js, f"script error {self.js[:1]}")

    def discord(self, lang):
        self.ok(self.open(f"/{lang}/discord") == 200, "does not open")
        self.ok(self.g.query_selector("main a[href*='discord.com/oauth2/authorize?client_id=']"), "no install button")
        d = self.g.evaluate("()=>Promise.all(['/dc.json','/dc-audio.json'].map(u=>fetch(u).then(r=>r.json())))")
        self.ok(len(d[0]["d"][lang].get("all", [])) >= 8, "the Discord bot has no deals")
        self.ok(all(AFF.search(x[6] + "&subid=" + lang + "_") and x[2] for x in d[0]["d"][lang]["all"]), "a Discord deal has no affiliate link or price")
        self.ok(sum(bool(v) for v in d[1][lang]["ch"].values()) >= 18, "the Discord audio command has too few setups")

    def guides(self, lang):
        for f in self.g.evaluate("()=>fetch('/sitemap.xml').then(r=>r.text())").split("<loc>")[1:]:
            path = re.sub(r"^https?://[^/]+", "", f.split("<")[0])
            if path.startswith(f"/{lang}/guide/"):
                self.ok(self.open(path) == 200, f"{path} does not open")
                self.ok(self.g.evaluate("document.documentElement.scrollWidth-innerWidth") <= 1, f"{path} scrolls sideways")
                self.ok(self.g.query_selector("main a[href*='/g/']"), f"{path} has no buy link")

    def missing(self, lang):
        self.ok(self.open(f"/{lang}/deal/no-such-deal-check") == 404, "a missing page does not answer 404")


def run(base: str) -> list:
    from playwright.sync_api import sync_playwright
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, size in (("phone", (390, 844)), ("computer", (1366, 900))):
            c = b.new_context(viewport={"width": size[0], "height": size[1]}, user_agent="Mozilla/5.0 (dealim-usercheck)")
            c.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
            for lang in ("he", "es", "en"):
                v = Visit(c.new_page(), base)
                for s in ("home", "search", "tabs", "language", "coupons") + (("categories", "guides", "missing") if name == "phone" else ()) + (("advisor",) if lang != "he" else ()) \
                        + (("audio",) + (("discord", "growth") if lang != "he" else ()) if name == "computer" else ()):
                    v.do(f"{name}/{lang}/{s}", getattr(v, s), lang)
                out += v.bad
                v.g.close()
            c.close()
        b.close()
    return list(dict.fromkeys(out))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        res = run(sys.argv[1].rstrip("/"))
    else:
        with serve(ROOT / "public") as u:
            res = run(u)
    print("\n".join(res[:40]) or "OK: a visitor can use the whole site")
    sys.exit(1 if res else 0)
