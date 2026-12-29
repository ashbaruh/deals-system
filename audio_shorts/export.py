"""Readable scripts and ready texts from scripts.py:  python -m audio_shorts.export <folder>
SCRIPTS.md = every script (hook, shots, on-screen text, voice, caption, link, inputs). posts.json = the same texts per channel for a publisher."""
import json
import re
import sys
from pathlib import Path

from audio_shorts.film import L, OUT, WRITTEN
from audio_shorts.scripts import S

SITE = "https://dealim.net"
CH = {"tt": "TikTok", "ys": "YouTube Shorts", "tg": "Telegram", "fb": "Facebook Page", "ig": "Instagram", "th": "Threads"}
LAND = {"budget": "&g=movies&b=2000", "boomy": "&x=bass", "dialogue": "&x=speech", "lipsync": "&x=sync", "oneside": "&x=lr", "free": "&ak=free", "keep": "&ak=worth"}   # the video starts empty, the link shows the answer
OPS = {"tap": "tap", "type": "type", "see": "camera to", "cut": "cut to", "ring": "ring on", "must": "must be on screen", "open": "open", "swipe": "swipe"}


def link(key, lang, ch):
    """The tool with the same answers as in the video, so the visitor lands on the result just seen."""
    q = L(S[key].get("q", ""), lang) + LAND.get(key, "")
    return f"{SITE}/{lang}/audio-setup?{q + '&' if q else ''}ref=gx_{ch}_{key}"


def nice(s):
    s = re.sub(r"^text:", "", s)
    s = re.sub(r'#ga (?:\.adv3 )?\[data-q=(\w+)\] button\[data-v="([^"]+)"\]', r"[\1 = \2]", s)
    return {"#ga .go": "[recommendation button]", "#ga .sys": "result card", "#ga .adv3": "answer card", "#ga .last": "“what changed” card"}.get(s, s.replace("#ga ", ""))


def shots(s):
    o = []
    if s["k"] == "tool":
        for x in s.get("do", []):
            if x[0] in ("unring", "see", "cut", "open", "load"):
                continue
            o.append(f"{OPS.get(x[0], x[0])} {' / '.join(nice(str(y)) for y in x[2:] if isinstance(y, str) and y not in ('top',))}")
        return "The real tool in a phone: " + "; ".join(o or ["scroll through the answer"])
    for k, n in (("room", "drawing of the room, seen from above"), ("meter", "loudness bars"), ("chain", "cable chain"), ("vs", "two number cards"), ("list", "list"), ("emoji", "large symbol"), ("art", "animation")):
        if s.get(k):
            o.append(n + (": " + " → ".join(x["l"] for x in s[k]["nodes"]) if k == "chain" else ": " + "; ".join(f"{x['l']}: {x['v']} ({x['s']})" for x in s[k]) if k == "vs" else ": " + "; ".join(x["l"].replace("*", "") for x in s[k]) if k == "list" else ": " + ", ".join(f"{x['l']} {x['v']}" for x in s[k]["rows"]) if k == "meter" else ""))
    return "; ".join(o) or "address typed on screen, “free, no sign-up”"


def main(folder):
    f, posts = Path(folder), []
    f.mkdir(parents=True, exist_ok=True)
    o = ["# Scripts, English and Spanish", "", "Made from audio_shorts/scripts.py. Every result was read from the real tool; each video stops rendering if the words under “must be on screen” are not there.", ""]
    for n, (k, v) in enumerate(S.items(), 1):
        o += [f"## {n}. {k}", ""]
        for l in ("en", "es"):
            sc = L(v["scenes"], l)
            r = OUT / f"{k}-{l}.json"
            m = json.loads(r.read_text(encoding="utf-8")) if r.exists() else {}
            t = L(v["title"], l)
            o += [f"### {l.upper()}: {t}", "", f"- File: {k}-{l}.mp4" + (f" ({m['seconds']} s)" if m else " (not rendered)"), f"- Hook: {sc[0]['big'].replace('*', '').replace(chr(10), ' ')}",
                  f"- Inputs of the tool: `{L(v.get('q', ''), l) or 'none'}`", "", "| # | Shot | Text on screen | Voice |", "|---|---|---|---|"]
            for i, s in enumerate(sc, 1):
                head = (s.get("head") or s.get("big") or "").replace("*", "").replace("\n", " ")
                o.append(f"| {i} | {shots(s)} | {head} | {' '.join(WRITTEN(x) for x in s['say'])} |".replace("\n", " "))
            links = {c: link(k, l, c) for c in CH}
            o += ["", f"- Caption: {L(v['post'], l)}", f"- Link (Telegram; other channels change the tag): {links['tg']}", f"- Help page on the topic: {SITE}{L(v['page'], l)}", ""]
            posts.append({"id": f"{k}-{l}", "topic": k, "lang": l, "title": t, "caption": L(v["post"], l), "file": f"{k}-{l}.mp4", "cover": f"{k}-{l}.jpg", "srt": f"{k}-{l}.srt", "seconds": m.get("seconds"), "links": links, "page": SITE + L(v["page"], l), "status": "waiting for approval"})
    (f / "SCRIPTS.md").write_text("\n".join(o), encoding="utf-8")
    (f / "posts.json").write_text(json.dumps(posts, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(posts), "texts")


if __name__ == "__main__":
    main(sys.argv[1])
