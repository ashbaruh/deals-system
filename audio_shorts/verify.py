"""Is every video still true? Presses through each script in the real tool, without voice or rendering (about 3 seconds each).

  python -m audio_shorts.verify            all topics, both languages; exit 1 and a list when an answer changed
  python -m audio_shorts.verify budget es  one

Run it before any upload: prices and rules change, and a video cannot be corrected after it is out."""
import json
import sys

import numpy as np

from audio_shorts import film, sound
from audio_shorts.scripts import HOLD, S


def one(p, base, key, lang):
    film.facts(key)
    scenes, _, caps, todo, _ = film.plan(key, lang)
    b, g = film.open_stage(p, base, key, lang, scenes, caps)
    try:
        for e in film.events(todo)[0]:
            film.act(g, lang, e)
            if e[1] in ("must", "click", "cut"):
                t = " ".join(x.inner_text() for x in g.query_selector("#f").content_frame().query_selector_all("#ga .sys"))
                bad = next((h for h in HOLD if h in t), None)
                if bad:
                    raise SystemExit(f"shows a model on hold: {bad}: {HOLD[bad]}")
    finally:
        b.close()


def main(a):
    from playwright.sync_api import sync_playwright
    sound.tts = lambda text, lang: np.zeros(int(sound.SR * (.4 + len(text) * .06)), np.float32)   # timing only
    keys, langs = [x for x in a if x in S] or list(S), [x for x in a if x in ("en", "es")] or ["en", "es"]
    base, bad = film.serve(), {}
    with sync_playwright() as p:
        for k in keys:
            for l in langs:
                try:
                    one(p, base, k, l)
                    print("ok   ", k, l, flush=True)
                except SystemExit as x:
                    bad[f"{k}-{l}"] = str(x)
                    print("STALE", k, l, x, flush=True)
    if "--json" in a:
        print(json.dumps(bad, ensure_ascii=False))
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
