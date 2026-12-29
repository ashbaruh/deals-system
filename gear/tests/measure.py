"""Steps by channel, in a real browser on the real address (served from public/): what is asked for under /ev/, and what must never be.
  PYTHONPATH=. python -m gear.tests.measure      build the site first"""
import glob
import sys
import urllib.error
import urllib.request

from playwright.sync_api import sync_playwright

from tools.user_check import ROOT, serve

BASE, bad, n = "https://dealim.net", [], 0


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

        def visitor(me=False, bot=False, gpc=False, src2=None):
            c = b.new_context(viewport={"width": 390, "height": 844}); c.set_default_timeout(8000); seen = []

            def serve_it(r):
                x = r.request.url
                if not x.startswith(BASE):
                    return r.abort()
                try:
                    a = urllib.request.urlopen(u + x[len(BASE):]); code, body, t = a.status, a.read(), a.headers.get("Content-Type")
                except urllib.error.HTTPError as e:
                    code, body, t = e.code, b"", "text/html"
                if "/ev/" in x:
                    seen.append(x[len(BASE):]); ok(code == 200, f"{x} answers {code}")
                r.fulfill(status=code, body=body, headers={"Content-Type": t or "text/html"})
            c.route("**/*", serve_it)
            if not bot: c.add_init_script("Object.defineProperty(Navigator.prototype,'webdriver',{get:()=>false})")
            if gpc: c.add_init_script("Object.defineProperty(Navigator.prototype,'globalPrivacyControl',{get:()=>true})")
            if me or src2: c.add_init_script("if(!localStorage.getItem('_i')){localStorage.setItem('_i','1');" + ("localStorage.setItem('ga_me','1');" if me else "") + (f"localStorage.setItem('src2',JSON.stringify({{r:'{src2[0]}',t:Date.now()-{src2[1]}*6e4}}))" if src2 else "") + "}")
            g = c.new_page(); g.on("pageerror", lambda e: ok(False, f"script error {e}")); return c, g, seen

        def go(g, path): g.goto(BASE + path); g.wait_for_selector("#ga[data-ready]"); g.wait_for_timeout(150)
        def settle(g): g.wait_for_function("()=>!document.getElementById('ga').hasAttribute('aria-busy')"); g.wait_for_timeout(350)
        src = lambda s: [x[8:] for x in s if x.startswith("/ev/src/")]
        for lang, slug in (("en", "build-a-system"), ("es", "montar-un-sistema")):
            c, g, s = visitor(); go(g, f"/{lang}/audio/{slug}?ref=gx_reddit0105")
            ok(src(s) == [f"{lang}-build-gx_reddit-visit"], f"{lang} visit: {src(s)}")
            g.click("#ga [data-q=goal] button >> nth=3"); g.click("#ga [data-q=budget] button >> nth=2"); settle(g)
            ok(src(s)[1:] == [f"{lang}-build-gx_reddit-start"], f"{lang} start: {src(s)}")
            g.click("#ga .go"); g.wait_for_selector("#ga .sys"); settle(g)
            three = [f"{lang}-build-gx_reddit-{x}" for x in ("visit", "start", "done")]
            ok(src(s) == three, f"{lang} done: {src(s)}")
            for i in range(4):                      # four changed recommendations, undo, reload: still one of each
                g.click(f"#ga .acts button >> nth={i}"); settle(g)
            g.reload(); g.wait_for_selector("#ga[data-ready]"); settle(g); g.click("#ga [data-q=budget] button >> nth=1"); settle(g)
            ok(src(s) == three, f"{lang} counted twice: {src(s)}")
            ok(f"/ev/{lang}-build-rec" in s and f"/ev/{lang}-build-start" in s, "the existing events stopped")
            ok(g.evaluate("JSON.parse(localStorage.getItem('src2')).r") == "gx_reddit0105", "the Admitad source changed"); ok(not c.cookies(), "a cookie was set"); c.close()

            c, g, s = visitor(); go(g, f"/{lang}/audio-setup?ref=fba0105"); ok(src(s) == [f"{lang}-hub-fba-visit"], f"hub: {src(s)}")
            g.click("#ga .tabs5 [data-r=check]"); g.wait_for_timeout(200); ok(src(s)[1:] == [f"{lang}-check-fba-visit"], f"hub to route: {src(s)}"); c.close()
            c, g, s = visitor(); go(g, f"/{lang}/audio-setup?r=build&g=movies&b=2000&c=EUR&sz=m&ref=aud_share"); g.wait_for_selector("#ga .sys"); settle(g)
            ok(src(s) == [f"{lang}-build-aud_share-visit"], f"a shared link counted as an answer: {src(s)}"); c.close()
        for k, v in (("me", {"me": True}), ("bot", {"bot": True}), ("gpc", {"gpc": True})):
            c, g, s = visitor(**v); go(g, "/en/audio/build-a-system?ref=gx_reddit0105"); g.click("#ga [data-q=goal] button >> nth=1"); g.click("#ga .go"); g.wait_for_selector("#ga .sys"); settle(g); ok(not s, f"{k} was counted: {s}"); c.close()
        for me in (True, False):                    # our controlled test: channel "test" only, ordinary events silent
            c, g, s = visitor(me=me); go(g, "/en/audio/build-a-system?ref=gx_test1229"); g.click("#ga [data-q=goal] button >> nth=1"); g.click("#ga .go"); g.wait_for_selector("#ga .sys"); settle(g)
            ok(s == [f"/ev/src/en-build-test-{x}" for x in ("visit", "start", "done")], f"controlled test: {s}"); c.close()
        for s2, want in ((("s_google", 5), "s_google"), (("s_google", 45), "none"), (("tg_audio", 2), "tg")):
            c, g, s = visitor(src2=s2); go(g, "/en/audio/build-a-system"); ok(src(s) == [f"en-build-{want}-visit"], f"{s2}: {src(s)}"); c.close()
        c, g, s = visitor(); go(g, "/en/audio/build-a-system")
        for r, want in {"qa1222": "qa", "ytp0105": "yt", "fbb0105": "fbb", "fbt0105": "fb", "tg_share": "tg", "aud_embed_calc": "aud_embed", "gx_yt_twosubs": "gx_yt", "gx_zzz1": "gx_other", "somebody@x": "other", "test": "other", "gx_test3": "test", "dc_audio": "dc", "li0105": "li", "tt": "tt", "": "none"}.items():
            c2, g2, s3 = visitor(); go(g2, "/en/audio/build-a-system?ref=" + r); ok(src(s3) == [f"en-build-{want}-visit"], f"ref {r}: {src(s3)}"); c2.close()
        c.close(); b.close()
    print(f"measure: {n} checks, {len(bad)} failed"); return len(bad)


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
