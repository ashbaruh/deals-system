"""Renders videos, captions, posters and share cards. Free tools only: Kokoro (Apache-2.0) voice, own SVG drawings, Chrome, ffmpeg.

  python -m gear.studio cards                       share cards for the five topics
  python -m gear.studio long dialogue en es         horizontal video
  python -m gear.studio short boomy en es           vertical video
  python -m gear.studio auto                        next amplifier + speaker pair, both languages
Models: KOKORO_DIR (kokoro-v1.0.int8.onnx, voices-v1.0.bin; workflow gear.yml downloads them)."""
import base64
import hashlib
import html
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

import numpy as np

from gear.draw import bars, pictures
from gear.scripts import LONG, SHORT
from gear.topics import TOPICS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "gear_media"
BASE = "https://dealim.net"
SR = 24000
VOICE = {"en": ("af_heart", "en-us"), "es": ("ef_dora", "es")}
BABBLE = {"en": ["am_michael", "bf_emma", "bm_george", "af_bella"], "es": ["em_alex", "ef_dora", "em_santa", "ef_dora"]}
CROWD = {"en": ["We could take the other road and stop for lunch on the way back home.", "They painted the whole kitchen last week and it still smells of it.", "I think the second one was better, but nobody asked me about it.", "Put those boxes over there and come and sit down for a minute."],
         "es": ["Podemos ir por la otra carretera y parar a comer de camino a casa.", "Pintaron toda la cocina la semana pasada y todavía huele.", "A mí me gustó más el segundo, pero nadie me preguntó.", "Deja esas cajas ahí y ven a sentarte un momento."]}
_k = None


def tts(text, lang, voice=None, speed=0.95):
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        d = Path(os.environ.get("KOKORO_DIR", "/home/claude/tts"))
        _k = Kokoro(str(d / "kokoro-v1.0.int8.onnx"), str(d / "voices-v1.0.bin"))
    v, l = VOICE[lang]
    a, sr = _k.create(text, voice=voice or v, speed=speed, lang=l)
    assert sr == SR
    a = np.asarray(a, dtype=np.float32)
    on = np.flatnonzero(np.abs(a) > 0.01)
    return a[max(0, on[0] - 600):on[-1] + 2400]


def rms(a):
    return float(np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2)))


def test_clip(text, lang, seed):
    """Own sentence over an own background (four overlapping voices, turned down, plus soft noise). Same level relation in both tests: +2 dB."""
    v = tts(text, lang)
    n = len(v) + SR
    bg = np.zeros(n, np.float32)
    for i, (w, s) in enumerate(zip(BABBLE[lang], CROWD[lang])):
        b = tts(s, lang, w, 1.05)
        b = np.roll(np.resize(np.concatenate([b, np.zeros(SR // 3, np.float32)]), n), (seed * 7919 + i * 11003) % n)
        bg += b / rms(b) * 0.05
    noise = np.random.default_rng(seed).standard_normal(n).astype(np.float32)
    noise = np.convolve(noise, np.ones(24, np.float32) / 24, "same")
    bg += noise / float(np.std(noise)) * 0.03
    bg *= rms(v) / 10 ** (2 / 20) / float(np.sqrt(np.mean(bg ** 2)))
    fade = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / (0.25 * SR)).astype(np.float32)
    o = bg * fade
    o[SR // 2:SR // 2 + len(v)] += v
    return o


# ------------------------------------------------------------------ frames ----
def font():
    return base64.b64encode((ROOT / "webgen" / "Rubik.ttf").read_bytes()).decode()


def qr(u):
    import qrcode
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=3, box_size=12)
    q.add_data(u)
    q.make(fit=True)
    b = io.BytesIO()
    q.make_image().save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


CSS = """*{box-sizing:border-box;margin:0}body{width:%(w)dpx;height:%(h)dpx;overflow:hidden;font-family:R,Arial,sans-serif;color:#fff;background:radial-gradient(circle at 78%% 18%%,#1b8f82 0,#12564f 32%%,#0d1b2a 78%%);--di:#1b1f26;--dc:#fff}
@font-face{font-family:R;src:url(data:font/ttf;base64,%(f)s);font-weight:300 900}@font-face{font-family:Rubik;src:url(data:font/ttf;base64,%(f)s);font-weight:300 900}
.s{position:absolute;inset:0;display:flex;align-items:%(al)s;padding:%(p)s;gap:%(g)dpx;%(dir)s}.a{flex:1;display:flex;flex-direction:column;justify-content:center;gap:%(g2)dpx;min-width:0}
h1{font-size:%(h1)dpx;line-height:1.08;font-weight:800;letter-spacing:-.01em;white-space:pre-line;text-wrap:balance}.big{font-size:%(h0)dpx}.sm{font-size:%(sm)dpx;line-height:1.3;color:#d8efeb;display:flex;gap:18px}.sm:before{content:"";flex:none;width:12px;border-radius:6px;background:#ff8a00;margin:.18em 0}
.un{font-size:%(sm)dpx;color:#ffd9ae;font-weight:600}.card{background:#fff;border-radius:36px;padding:%(cp)dpx;color:#1b1f26;display:flex;align-items:center;justify-content:center;flex:%(cf)s}.card svg,.card img{width:100%%;height:auto;max-height:%(mh)dpx}
.op{display:grid;grid-template-columns:1fr 1fr;gap:24px}.op div{background:#fff;color:#0d1b2a;border-radius:24px;padding:30px 34px;font-size:%(sm)dpx;font-weight:700}
.cap{position:absolute;left:6%%;right:6%%;bottom:%(cb)dpx;text-align:center;font-size:%(cs)dpx;line-height:1.25;font-weight:600}.cap span{background:rgba(6,14,22,.86);border-radius:14px;padding:8px 20px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.ai{position:absolute;%(ai)s;font-size:%(as)dpx;color:#bfe3dd}.solo h1{font-size:%(h2)dpx}.solo .sm,.solo .un{font-size:%(s2)dpx}.wv{display:flex;align-items:center;gap:14px;height:200px}.wv i{width:22px;border-radius:11px;background:#ff8a00}.u{font-size:%(sm)dpx;font-weight:700;color:#fff}"""
GEO = {"long": dict(w=1920, h=1080, al="center", h2=112, s2=56, p="90px 120px 170px", g=80, g2=34, h1=84, h0=124, sm=44, cp=34, cf="0 0 760px", mh=640, cb=54, cs=40, ai="right:120px;top:48px", dir=""),
       "short": dict(w=1080, h=1920, al="stretch", h2=88, s2=50, p="230px 80px 560px", g=50, g2=36, h1=88, h0=118, sm=48, cp=34, cf="0 0 auto", mh=720, cb=400, cs=52, ai="left:80px;top:130px", dir="flex-direction:column;justify-content:center"),
       "card": dict(w=1200, h=1200, al="stretch", h2=76, s2=40, p="80px", g=44, g2=26, h1=76, h0=76, sm=40, cp=26, cf="0 0 auto", mh=520, cb=0, cs=0, ai="display:none", dir="flex-direction:column;justify-content:center")}


def scene_html(sc, fmt, lang, topic, url, k):
    e = html.escape
    w = GEO[fmt]
    small = "".join(f'<div class="sm an">{e(x)}</div>' for x in sc.get("small", []))
    left, right = f'<h1 class="an {"big" if sc["kind"] in ("title", "test") else ""}">{e(sc["big"])}</h1>', ""
    kind = sc["kind"]
    if kind == "title":
        pic = pictures(lang).get(topic)
        if pic and "\n+" not in sc["big"]:
            right = f'<div class="card an">{pic[0][0]}</div>'
        left += f'<div class="sm an">{"Voz sintética" if lang == "es" else "Synthetic voice"}</div>'
    elif kind == "pic":
        right = f'<div class="card an">{pictures(lang)[topic][sc["pic"]][0]}</div>'
    elif kind == "bars":
        lo = min(r[1] for r in sc["rows"]) - 8
        right = f'<div class="card an">{bars([(a, x, y, "#14766b" if i == 0 else "#cf4a00") for i, (a, x, y) in enumerate(sc["rows"])], lo=lo, hi=max(r[2] for r in sc["rows"]) + 8)}</div>'
    elif kind == "test":
        right = '<div class="wv an">' + "".join(f'<i style="height:{30 + (i * 53 + k * 17) % 160}px"></i>' for i in range(18)) + "</div>"
    elif kind == "pick":
        left += '<div class="op an">' + "".join(f"<div>{e(x)}</div>" for x in sc["opts"]) + "</div>"
    elif kind == "end":
        right = f'<div class="card an" style="flex:0 0 auto"><img src="{qr(url)}" style="width:{560 if fmt == "long" else 620}px"></div>'
        small = f'<div class="u an">{e(url.split("?")[0].removeprefix("https://"))}</div>' if fmt == "long" else '<div class="u an">dealim.net</div>'
    elif kind == "text" and sc.get("menu"):
        right = f'<div class="card an">{menu(sc["menu"])}</div>'
    undo = f'<div class="un an">{e(sc["undo"])}</div>' if sc.get("undo") else ""
    return (f'<!doctype html><meta charset="utf-8"><style>{CSS % {**w, "f": font(), "as": 26}}</style><body><div class="s {"" if right or kind == "pick" else "solo"}"><div class="a" style="{"flex:0 0 auto" if fmt != "long" and right else ""}">{left}{small}{undo}</div>{right}</div>'
            f'<div class="cap" id="cap"></div><script>var A=[].slice.call(document.querySelectorAll(".an"));function seek(t){{A.forEach(function(x,i){{var p=Math.min(1,Math.max(0,(t-i*.12)/.45));p=1-Math.pow(1-p,3);x.style.opacity=p;x.style.transform="translateY("+(1-p)*40+"px)"}})}}'
            f'function cap(s){{var c=document.getElementById("cap");c.textContent="";if(s){{var z=document.createElement("span");z.textContent=s;c.appendChild(z)}}}}</script></body>')


def menu(rows):
    """A drawn settings menu (no real device's look): the last row is the one to switch on."""
    o = f'<text x="34" y="58" font-size="34" font-weight="800" fill="#1b1f26" font-family="R">{html.escape(rows[0])}</text>'
    for i, r in enumerate(rows[1:]):
        y, on = 88 + i * 92, i == len(rows) - 2
        o += f'<rect x="20" y="{y}" width="560" height="78" rx="16" fill="{"#d5f0df" if on else "#eef0f4"}"/><text x="44" y="{y+50}" font-size="30" font-weight="{700 if on else 500}" fill="#1b1f26" font-family="R">{html.escape(r)}</text>'
        o += f'<rect x="472" y="{y+20}" width="80" height="38" rx="19" fill="{"#14766b" if on else "#b9c0ca"}"/><circle cx="{533 if on else 491}" cy="{y+39}" r="15" fill="#fff"/>'
    return f'<svg viewBox="0 0 600 {92 + 92 * (len(rows) - 1)}">{o}</svg>'


def chunks(text, n=64):
    """Caption lines: a new sentence starts a new line, a long sentence breaks between words into even parts."""
    out = []
    for z in re.split(r"(?<=[.?!:])\s+", text):
        k = -(-len(z) // n)
        l, lim = "", len(z) / k + 5
        for w in z.split():
            if l and len(l) + len(w) + 1 > lim:
                out.append(l)
                l = w
            else:
                l = f"{l} {w}".strip()
        out.append(l)
    return out


def written(s, lang):
    """Spoken form -> caption form."""
    for a, b in (("five point one", "5.1"), ("seven point one", "7.1"), ("three point one", "3.1"), ("cinco punto uno", "5.1"), ("siete punto uno", "7.1"), ("tres punto uno", "3.1"), ("P C M", "PCM"), ("pe ce eme", "PCM"), ("forty centimetres", "40 cm"), ("cuarenta centímetros", "40 cm")):
        s = re.sub(a, b, s, flags=re.I)
    return re.sub(r"(\d) (?:point|coma) (\d)", lambda m: m[1] + ("," if lang == "es" else ".") + m[2], s)


def render(topic, lang, fmt, script, url, name):
    from playwright.sync_api import sync_playwright
    import soundfile as sf
    OUT.mkdir(exist_ok=True)
    g, fps = GEO[fmt], 25
    tmp = Path(tempfile.mkdtemp())
    audio, caps, frames, t = [], [], [], 0.0
    gap = lambda s: np.zeros(int(SR * s), np.float32)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME") or ("/usr/bin/google-chrome" if Path("/usr/bin/google-chrome").exists() else None))
        pg = b.new_page(viewport={"width": g["w"], "height": g["h"]})
        for k, sc in enumerate(script["scenes"]):
            pg.set_content(scene_html(sc, fmt, lang, topic, url, k))
            pg.evaluate("document.fonts.ready")
            parts = [(None, gap(.25))]
            for s in sc["say"]:
                parts += [(written(s, lang), tts(s, lang)), (None, gap(.3))]
            if sc.get("test"):
                parts += [(sc["test"], test_clip(sc["test"], lang, sc["seed"])), ("=" + sc["test"], gap(2.8))]
            parts.append((None, gap({"end": 3.5 if fmt == "long" else 1.8, "pick": 1.5, "text": .6}.get(sc["kind"], .3))))
            t0, marks = t, []
            for txt, a in parts:
                d = len(a) / SR
                if txt and txt[0] == "=":                    # the words are shown only after the test, never during it
                    marks.append((t + .3, t + d, txt[1:]))
                elif txt:
                    cs = chunks(txt, 64 if fmt == "long" else 34)
                    tot, x = sum(map(len, cs)), t
                    for c in cs:
                        y = x + d * len(c) / tot
                        caps.append((x, y, c))
                        if fmt == "short":
                            marks.append((x, y, c))
                        x = y
                audio.append(a)
                t += d
            # entrance is animated frame by frame; after it a new picture only when the caption changes
            burn = fmt == "short" or bool(sc.get("test"))
            n0, n1 = round(t0 * fps), round(t * fps)
            last = None
            for f in range(n0, n1):
                now = f / fps
                c = next((c for x, y, c in marks if x <= now < y), "") if burn else ""
                anim = now - t0 < 1.3
                if anim or c != last:
                    pg.evaluate("([t,c])=>{seek(t);cap(c)}", [now - t0 if anim else 9, c])
                    fn = tmp / f"{f:06d}.jpg"
                    pg.screenshot(path=str(fn), type="jpeg", quality=92)
                    frames.append((f, fn))
                    last = c
        # poster = first scene, settled
        pg.set_content(scene_html(script["scenes"][0], fmt, lang, topic, url, 0))
        pg.evaluate("document.fonts.ready")
        pg.evaluate("seek(9)")
        pg.screenshot(path=str(OUT / f"{name}.jpg"), type="jpeg", quality=88)
        b.close()
    total = round(t * fps)
    lst = "".join(f"file '{fn}'\nduration {((frames[i + 1][0] if i + 1 < len(frames) else total) - f) / fps:.3f}\n" for i, (f, fn) in enumerate(frames)) + f"file '{frames[-1][1]}'\n"
    (tmp / "l.txt").write_text(lst)
    a = np.concatenate(audio)
    sf.write(tmp / "a.wav", a, SR)
    # one fixed gain for the whole file: the relation between voice and background in the tests must not change
    i = json.loads(re.search(r"\{[^{}]*input_i[^{}]*\}", subprocess.run(["ffmpeg", "-i", str(tmp / "a.wav"), "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr)[0])
    gain = -16.5 - float(i["input_i"])      # the few peaks above -2.5 dB are caught by a limiter
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "l.txt"), "-i", str(tmp / "a.wav"), "-vf", f"fps={fps},format=yuv420p", "-af", f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.75:attack=2:release=40:level=disabled,aresample=48000", "-ac", "2",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-tune", "stillimage", "-c:a", "aac", "-b:a", "160k", "-t", f"{t:.2f}", "-movflags", "+faststart", str(OUT / f"{name}.mp4")], check=True)
    ts = lambda s, c: f"{int(s // 3600):02d}:{int(s // 60) % 60:02d}:{int(s) % 60:02d}{c}{int(s * 1000) % 1000:03d}"
    (OUT / f"{name}.vtt").write_text("WEBVTT\n\n" + "\n".join(f"{ts(x, '.')} --> {ts(y, '.')}\n{c}\n" for x, y, c in caps), encoding="utf-8")
    (OUT / f"{name}.srt").write_text("\n".join(f"{i}\n{ts(x, ',')} --> {ts(y, ',')}\n{c}\n" for i, (x, y, c) in enumerate(caps, 1)), encoding="utf-8")
    rec = {"id": name, "topic": topic, "lang": lang, "format": fmt, "title": script["title"], "file": f"{name}.mp4", "poster": f"{name}.jpg", "vtt": f"{name}.vtt", "seconds": round(t, 1), "url": url, "made": date.today().isoformat(),
           "v": hashlib.sha1(json.dumps(script, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:10], **({"pair": script["pair"], "src": script["src"], "brands": script["brands"]} if script.get("pair") else {})}
    from gear.check_media import check
    rec["checks"] = check(OUT, rec)
    f = OUT / "index.json"
    idx = [x for x in (json.loads(f.read_text(encoding="utf-8")) if f.exists() else []) if x["id"] != name] + [rec]
    f.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
    print(name, rec["seconds"], "s", rec["checks"])
    return rec


def page_url(topic, lang, ref):
    return f"{BASE}/{lang}/audio/{TOPICS[topic][lang]['slug']}?ref={ref}"


def cards():
    from playwright.sync_api import sync_playwright
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME") or ("/usr/bin/google-chrome" if Path("/usr/bin/google-chrome").exists() else None))
        pg = b.new_page(viewport={"width": 1200, "height": 1200})
        for k, v in TOPICS.items():
            for lang in ("en", "es"):
                pg.set_content(scene_html({"kind": "pic", "pic": 0, "big": v[lang]["h1"], "small": v[lang]["card"]}, "card", lang, k, "", 0))
                pg.evaluate("document.fonts.ready")
                pg.evaluate("seek(9)")
                pg.screenshot(path=str(OUT / f"card-{k}-{lang}.jpg"), type="jpeg", quality=88)
        b.close()


def auto():
    from gear.auto import next_pair, script
    f = OUT / "index.json"
    idx = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    done = [x["pair"] for x in idx if x.get("pair")]
    p = next_pair(done, [b for x in idx[-6:] for b in x.get("brands", [])])
    out = []
    for lang in ("en", "es"):
        s = {**script(p, lang), "pair": p["k"], "src": p["src"], "brands": [p["ab"], p["sb"]]}
        from webgen.gear_pages import url
        out.append(render("ampmatch", lang, "short", s, f"{BASE}{url(lang, 'route', 'check')}?bx={p['aid']}&sp={p['sid']}&m=3&ref=aud_short", f"pair-{p['k']}-{lang}"))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "cards":
        cards()
    elif a[0] == "auto":
        auto()
    else:
        for l in a[2:] or ["en", "es"]:
            render(a[1], l, a[0], (LONG if a[0] == "long" else SHORT)[a[1]][l], page_url(a[1], l, "aud_video" if a[0] == "long" else "aud_short"), f"{a[1]}-{a[0]}-{l}")
