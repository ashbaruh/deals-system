"""Vertical videos that show the real audio advisor at work. Free tools only: the site itself, Chromium, Kokoro, ffmpeg.

  python -m audio_shorts.film list                       what exists
  python -m audio_shorts.film make budget en es          render (output: audio_shorts_out/, or SHORTS_OUT)
  python -m audio_shorts.film make all [en|es]           everything that is missing or changed
  python -m audio_shorts.film still budget en 6.5 a.jpg  one frame, for looking at a design
  python -m audio_shorts.film still budget en 1.5 x-sheet.jpg   a frame every 1.5 seconds on one sheet

The phone in the picture is the tool from public/, opened in an iframe and pressed for real. `must` lines name words that have
to be on the screen at that moment: when a price or a rule changes, the render stops instead of showing something untrue."""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import functools
import http.server
from datetime import date
from pathlib import Path

import numpy as np

from audio_shorts import sound
from audio_shorts.scripts import ADDR, S, SUB

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = Path(os.environ.get("SHORTS_OUT", ROOT / "audio_shorts_out"))
FPS, SR = 30, sound.SR


class _H(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        p = self.path.split("?")[0]
        own = {"/__stage": HERE / "stage.html", "/__font.ttf": ROOT / "webgen" / "Rubik.ttf"}.get(p)
        if own:
            b = own.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8" if p == "/__stage" else "font/ttf")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
            return
        if not Path(p).suffix and not p.endswith("/"):
            self.path = p + ".html"
        super().do_GET()

    def log_message(self, *a):
        pass


def serve():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_H, directory=str(ROOT / "public")))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{s.server_port}"


SPOKEN = lambda s: re.sub(r"\{([^|{}]*)\|[^{}]*\}", r"\1", s)
WRITTEN = lambda s: re.sub(r"\{[^|{}]*\|([^{}]*)\}", r"\1", s)


def chunks(s, n=30):
    """Caption pieces: break at sentence marks and commas first, then between words into even parts."""
    out = []
    for z in re.split(r"(?<=[.?!,:;])\s+", s):
        k = -(-len(z) // n)
        lim, l = len(z) / k + 4, ""
        for w in z.split():
            if l and len(l) + 1 + len(w) > lim:
                out.append(l)
                l = w
            else:
                l = f"{l} {w}".strip()
        out.append(l)
    r = []
    for c in out:                                       # a very short piece joins the one before it
        if r and len(c) < 9 and len(r[-1]) + len(c) < n + 6 and r[-1][-1] not in ".?!":
            r[-1] += " " + c
        else:
            r.append(c)
    return r


def L(v, lang):
    """Picks the language anywhere in the script: {'en':…, 'es':…} becomes one of them."""
    if isinstance(v, dict):
        return L(v[lang], lang) if set(v) == {"en", "es"} else {k: L(x, lang) for k, x in v.items()}
    return [L(x, lang) for x in v] if isinstance(v, list) else v


def plan(key, lang):
    """Script -> scenes with times, voice track, captions and a list of things to do on the phone."""
    sc = L(S[key]["scenes"], lang)
    voice, caps, todo, t = [], [], [], 0.0
    for i, s in enumerate(sc):
        s["t0"] = t
        s["marks"] = []
        lead = .06 if i == 0 else .22
        voice.append(np.zeros(int(lead * SR), np.float32))
        t += lead
        for x in s["say"]:
            a = sound.tts(SPOKEN(x), lang)
            d = len(a) / SR
            s["marks"].append([t, t + d])
            cs, tot, y = chunks(WRITTEN(x)), 0, t
            tot = sum(len(c) + 3 for c in cs)
            for c in cs:
                z = y + d * (len(c) + 3) / tot
                caps.append([y, z + (.12 if c is cs[-1] else 0), c])
                y = z
            pause = np.zeros(int(s.get("gap", .16) * SR), np.float32)
            voice += [a, pause]
            t += d + len(pause) / SR
        tail = s.get("tail", 2.2 if s["k"] == "end" else .12)
        voice.append(np.zeros(int(tail * SR), np.float32))
        t += tail
        s["t1"] = t
        T = lambda at: s["t1"] + at - len(s["marks"]) if int(at) >= len(s["marks"]) else s["marks"][int(at)][0] + (at % 1) * (s["marks"][int(at)][1] - s["marks"][int(at)][0])
        for o in s.get("do", []):
            todo.append([T(o[1]) if o[1] is not None else s["t0"], *([o[0]] + o[2:])])
    for k in range(1, len(caps)):                       # captions never overlap
        caps[k - 1][1] = min(caps[k - 1][1], caps[k][0])
    if sc[-1]["k"] == "end":
        sc[-1].setdefault("url", ADDR[lang])
        sc[-1].setdefault("sub", SUB[lang])
    return sc, np.concatenate(voice), caps, todo, t


def events(todo):
    ev, taps = [], []
    for t, op, *a in todo:
        if op == "tap":
            if not (len(a) > 1 and a[1] == "still"):
                ev.append((t - .75, "see", a[0], 0, "", .6))
            ev += [(t - .47, "mark", a[0], t), (t + .07, "click", a[0])]
            taps.append(t)
        elif op == "type":
            ev += [(t - .75, "see", a[0], 0, "", .6), (t - .47, "mark", a[0], t)]
            ev += [(t + .34 + i * .12, "key", a[0], a[1][:i + 1], i + 1 == len(a[1])) for i in range(len(a[1]))]
            taps += [t]
        elif op == "see":
            ev.append((t, "see", a[0], a[1] if len(a) > 1 else 0, a[2] if len(a) > 2 else "", .8))
        else:
            ev.append((t, op, *a))
    return sorted(ev, key=lambda e: e[0]), taps


def browser(p):
    exe = os.environ.get("CHROME") or next((x for x in ("/usr/bin/google-chrome", "/tmp/chromium") if Path(x).exists()), None)
    return p.chromium.launch(executable_path=exe, args=["--no-sandbox", "--disable-lcd-text", "--force-color-profile=srgb", "--hide-scrollbars"])


def open_stage(p, base, key, lang, scenes, caps):
    b = browser(p)
    g = b.new_page(viewport={"width": 1080, "height": 1920})
    g.route("**/*", lambda r: r.continue_() if r.request.url.startswith((base, "data:", "blob:")) else r.abort())
    g.goto(base + "/__stage")
    g.evaluate("document.fonts.load('900 40px R')")
    g.evaluate("p=>load(p)", {"scenes": scenes, "caps": caps, "addr": ADDR[lang]})
    go(g, lang, L(S[key].get("q", ""), lang))
    return b, g


def go(g, lang, q):
    g.evaluate("u=>new Promise(r=>{var f=$('f');f.onload=()=>r();f.src=u})", f"/{lang}/audio-setup?{q}&me=1")
    fr = g.query_selector("#f").content_frame()
    fr.wait_for_selector("#ga[data-ready]", timeout=15000, state="attached")
    g.evaluate("prep()")
    fr.evaluate("document.fonts.load('700 16px Rubik')")
    g.wait_for_timeout(150)


def act(g, lang, e):
    try:
        _act(g, lang, e)
    except SystemExit:
        raise
    except Exception as x:
        raise SystemExit(f"step {e} failed: {str(x).splitlines()[0]}")


def _act(g, lang, e):
    t, op, a = e[0], e[1], e[2:]
    if op == "see":
        g.evaluate("a=>see(...a)", [t, a[0], a[1] or None, a[2], a[3]])
    elif op == "cut":
        g.evaluate("a=>see(...a)", [t, a[0], a[1] if len(a) > 1 else None, a[2] if len(a) > 2 else "", .001])
    elif op == "mark":
        g.evaluate("a=>tapAt(...a)", [a[1], a[0]])
    elif op == "click":
        y = g.evaluate("s=>{var e=pick(s),y=rect(e).y;e.click();return y}", a[0])
        g.wait_for_timeout(450)                          # the tool redraws on its own clock
        g.evaluate("a=>{try{var d=rect(pick(a[0])).y-a[1]}catch(e){return}if(Math.abs(d)>2)shift(a[2],d)}", [a[0], y, t])
    elif op == "key":
        g.evaluate("a=>{var e=pick(a[0]);e.value=a[1];e.dispatchEvent(new e.ownerDocument.defaultView.Event('input',{bubbles:true}))}", list(a[:2]))
        if a[2]:
            g.wait_for_timeout(1000)                     # the tool waits for the last digit before it answers
    elif op == "ring":
        g.evaluate("a=>mark(...a)", [t, a[0]])
    elif op == "unring":
        g.evaluate("t=>{if(ring)ring.end=t}", t)
    elif op == "swipe":
        g.evaluate("a=>swipe(...a)", [t, a[0], a[1]])
    elif op == "open":
        g.evaluate("s=>{pick(s).open=true}", a[0])
        g.wait_for_timeout(200)
    elif op == "load":
        go(g, lang, a[0])
    elif op == "must":
        txt = re.sub(r"\s+", " ", g.query_selector("#f").content_frame().inner_text("#ga"))
        for m in a:
            if re.sub(r"\s+", " ", m) not in txt:
                raise SystemExit(f"NOT ON SCREEN any more: “{m}”. The tool's answer changed; the script has to be read again.")
    else:
        raise SystemExit("unknown step " + op)


def facts(key):
    """Spoken numbers that are not on the phone's screen: asked again from the engine before every render."""
    l = S[key].get("facts", [])
    got = json.loads(subprocess.run(["node", str(HERE / "facts.js"), json.dumps([x[:-1] for x in l])], capture_output=True, text=True, check=True).stdout) if l else []
    for x, y in zip(l, got):
        if x[-1] != y:
            raise SystemExit(f"{key}: the engine now says {y} for {x[:-1]}, the script says {x[-1]}")


def digest(key, lang):
    return hashlib.sha1(json.dumps([L(S[key], lang), (HERE / "stage.html").read_text(encoding="utf-8"), (HERE / "sound.py").read_text(encoding="utf-8")], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def make(key, lang, still=None):
    from playwright.sync_api import sync_playwright
    import soundfile as sf
    OUT.mkdir(parents=True, exist_ok=True)
    name = f"{key}-{lang}"
    facts(key)
    scenes, voice, caps, todo, sec = plan(key, lang)
    ev, taps = events(todo)
    base = serve()
    lev = [float(np.sqrt(np.mean(voice[int(f / FPS * SR):int((f + 3) / FPS * SR)] ** 2) or 0)) / .16 for f in range(int(sec * FPS) + 1)]
    with sync_playwright() as p:
        b, g = open_stage(p, base, key, lang, scenes, caps)
        cdp = g.context.new_cdp_session(g)
        if still is not None:
            from PIL import Image
            import io
            step, pics, k = still[0], [], 0
            for t in [x * step for x in range(int(sec / step) + 1)] if still[1].endswith("sheet.jpg") else [step]:
                while k < len(ev) and ev[k][0] <= t:
                    act(g, lang, ev[k])
                    k += 1
                g.evaluate("a=>seek(...a)", [t, .4])
                pics.append(Image.open(io.BytesIO(g.screenshot(type="jpeg", quality=88))))
            b.close()
            if len(pics) > 1:
                pics = [x.resize((360, 640)) for x in pics]
                n = min(9, len(pics))
                o = Image.new("RGB", (366 * n, 646 * -(-len(pics) // n)))
                for i, x in enumerate(pics):
                    o.paste(x, (366 * (i % n), 646 * (i // n)))
                pics = [o]
            pics[0].save(still[1], quality=88)
            print(f"{key}-{lang} {sec:.1f} s")
            return
        tmp = Path(tempfile.mkdtemp())
        a = sound.mix(voice, sec, taps, [s["t0"] for s in scenes[1:]], int(hashlib.sha1(key.encode()).hexdigest()[:6], 16), not S[key].get("dry"))
        sf.write(tmp / "a.wav", a, SR)
        m = json.loads(re.search(r"\{[^{}]*input_i[^{}]*\}", subprocess.run(["ffmpeg", "-i", str(tmp / "a.wav"), "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr)[0])
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-", "-i", str(tmp / "a.wav"),
                               "-af", f"volume={-14.5 - float(m['input_i']):.2f}dB,aresample=192000,alimiter=limit=0.8:attack=2:release=60:level=disabled,aresample=48000", "-ac", "2",
                               "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "160k", "-t", f"{sec:.3f}", "-movflags", "+faststart", str(OUT / f"{name}.mp4")], stdin=subprocess.PIPE)
        import base64
        k = 0
        for f in range(int(sec * FPS)):
            t = f / FPS
            while k < len(ev) and ev[k][0] <= t:
                act(g, lang, ev[k])
                k += 1
            g.evaluate("a=>seek(...a)", [t, min(1, lev[f])])
            j = base64.b64decode(cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 93, "optimizeForSpeed": True})["data"])
            if f == 0:
                (OUT / f"{name}.jpg").write_bytes(j)
            ff.stdin.write(j)
        ff.stdin.close()
        b.close()
        if ff.wait():
            raise SystemExit("ffmpeg failed")
    ts = lambda s, c: f"{int(s // 3600):02d}:{int(s // 60) % 60:02d}:{int(s) % 60:02d}{c}{int(s * 1000) % 1000:03d}"
    (OUT / f"{name}.srt").write_text("\n".join(f"{i}\n{ts(x, ',')} --> {ts(y, ',')}\n{c}\n" for i, (x, y, c) in enumerate(caps, 1)), encoding="utf-8")
    s = S[key]
    rec = {"id": name, "topic": key, "lang": lang, "title": L(s["title"], lang), "file": f"{name}.mp4", "cover": f"{name}.jpg", "seconds": round(sec, 1), "address": scenes[-1]["url"], "made": date.today().isoformat(), "digest": digest(key, lang)}
    from audio_shorts.check import check
    rec["checks"] = check(OUT, rec, caps)
    (OUT / f"{name}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(name, rec["seconds"], "s", rec["checks"], flush=True)


def main():
    a = sys.argv[1:] or ["list"]
    if a[0] == "list":
        for k, v in S.items():
            print(k, "|", v["title"]["en"], "|", v["title"]["es"])
    elif a[0] == "still":
        make(a[1], a[2], (float(a[3]), a[4]))
    elif a[0] == "make":
        langs = [x for x in a if x in ("en", "es")] or ["en", "es"]
        keys = [x for x in a[1:] if x in S] or (list(S) if "all" in a else [])
        for k in keys:
            for l in langs:
                r = OUT / f"{k}-{l}.json"
                if "all" in a and r.exists() and json.loads(r.read_text(encoding="utf-8"))["digest"] == digest(k, l):
                    continue
                make(k, l)


if __name__ == "__main__":
    main()
