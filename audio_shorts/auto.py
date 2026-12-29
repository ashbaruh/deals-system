"""New videos with no writing: the "two budgets" template filled with what the tool answers today.

  python -m audio_shorts.auto list        every combination, with what the tool answers for it now
  python -m audio_shorts.auto next [n]    adds the next n (default 1) to auto.json; film.py and verify.py read it like any script

A combination is skipped when both budgets give the same system, when a total cannot be shown, or when a model is on HOLD.
Nothing here publishes. A person or another session looks at the frames before the first use of a new template."""
import json
import re
import sys
from pathlib import Path

from audio_shorts import film
from audio_shorts.scripts import HOLD, make_duel

STORE = Path(__file__).with_name("auto.json")
MARKETS = {"GB": ("£", "GBP", "pounds"), "US": ("$", "USD", "dollars"), "ES": ("€", "EUR", "euros")}
DUELS = [(co, g, a, b) for g in ("movies", "music", "both") for a, b in ((300, 1000), (500, 1500), (1000, 3000)) for co in ("GB", "US")]


def ask(page, base, lang, q):
    """The first answer of the tool: total, model names and the line that describes the system."""
    page.goto(f"{base}/{lang}/audio-setup?{q}&me=1")
    try:
        page.wait_for_selector("#ga[data-ready] .sys", timeout=6000, state="attached")
    except Exception:                                    # no system fits this budget
        return {"what": "", "total": "", "names": [], "sum": "", "text": ""}
    page.wait_for_timeout(200)
    r = page.evaluate("""()=>{var s=document.querySelector('#ga .sys'),t=s.innerText;return{what:s.querySelector('p').innerText,total:(t.match(/Total:[^\\n]*/)||[''])[0],names:t.split('\\n').filter(function(l){return /(Source|Fuente) ↗/.test(l)}).map(function(l){return l.replace(/(Source|Fuente) ↗.*/,'').replace(/ ×\\d/g,'').replace(/(for the pair|la pareja)\\s*$/,'').trim()}),text:t}}""")
    r["sum"] = (re.search(r"[≈]?\s?[£$]?[\d.,]*\d(?:\s€)?", r["total"][6:]) or [""])[0].strip()
    return r


def answers(p, combos):
    b = film.browser(p)
    g = b.new_page(viewport={"width": 390, "height": 844})
    base = film.serve()
    g.route("**/*", lambda r: r.continue_() if r.request.url.startswith((base, "data:", "blob:")) else r.abort())
    out = []
    for co, goal, lo, hi in combos:
        d = {"id": f"duel_{co.lower()}_{goal}_{lo}_{hi}", "co": co, "goal": goal, "lo": lo, "hi": hi}
        for l in ("en", "es"):                          # English follows its market; Spanish always asks for Spain in euros
            m = co if l == "en" else "ES"
            d[l] = {k: ask(g, base, l, f"r=build&co={m}&c={MARKETS[m][1]}&g={goal}&b={v}") for k, v in (("lo", lo), ("hi", hi))}
        n = [x for l in ("en", "es") for k in ("lo", "hi") for x in d[l][k]["names"]]
        d["skip"] = next((f"HOLD {h}: {why}" for h, why in HOLD.items() if h in n), "") or ("no total" if not all(d[l][k]["sum"] for l in ("en", "es") for k in ("lo", "hi")) else "") or ("same system" if any(d[l]["lo"]["names"] == d[l]["hi"]["names"] for l in ("en", "es")) else "")
        out.append(d)
    b.close()
    return out


def main(a):
    from playwright.sync_api import sync_playwright
    have = json.loads(STORE.read_text(encoding="utf-8")) if STORE.exists() else []
    todo = [c for c in DUELS if not any((h["co"], h["goal"], h["lo"], h["hi"]) == c for h in have)]
    with sync_playwright() as p:
        got = answers(p, DUELS if a[:1] != ["next"] else todo)
    if a[:1] != ["next"]:
        for d in got:
            print(d["id"], "|", d["en"]["lo"]["sum"], d["en"]["lo"]["names"], "|", d["en"]["hi"]["sum"], d["en"]["hi"]["names"], "|", d["skip"] or "ok")
        return
    for d in [x for x in got if not x["skip"]][:int(a[1]) if len(a) > 1 else 1]:
        for l in ("en", "es"):
            for k in ("lo", "hi"):
                d[l][k].pop("text")
        have.append(d)
        make_duel(d)
        print("added", d["id"])
    STORE.write_text(json.dumps(have, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
