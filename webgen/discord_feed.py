"""public/dc.json: the deals the Discord bot (cloudflare/scheduler-worker.js) may post in servers that switched it on.

Same selection as the Telegram community bot (engine/groups.py candidates): known commission > 0, real discount, fresh.
Portuguese servers get the English deals in US dollars: the site has no Portuguese deals.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.groups import TOPICS, candidates
from engine.telegram import fmt_price

PER_TOPIC = 40          # 2 a day without a repeat for 20 days


def audio(lang: str, settings: dict) -> dict:
    """Data of the audio setup tool for the /audio command. Buy links stay on the site."""
    from webgen import audio_setup as A
    d, clean = A.data(lang, settings), lambda x: x.split(" ", 1)[1]           # drop the leading emoji
    t = d["t"]
    foot = {"es": f"Precios del {d['d']}, sin cables, envío ni impuestos. La web lleva enlaces de afiliado de dealim.net.",
            "en": f"Prices from {d['d']}, without cables, shipping or tax. The page has dealim.net affiliate links."}[lang]
    return dict(p={i: [x["n"], x["p"]] for i, x in d["p"].items()}, ch=d["ch"], src=d["src"], dst=d["dst"], sn=[clean(x) for x in t["src"]], dn=[clean(x) for x in t["dst"]],
                short=t["short"], tier=t["tier"], one=t["one"], none=t["none"], nothing=t["nothing"], notes=t["notes"], foot=foot,
                see={"es": "Ver aparatos, cables y precios", "en": "See the gear, cables and prices"}[lang])


def build(out: Path, langs: dict) -> int:
    d, n = {}, 0
    for lang in langs:
        d[lang] = {}
        for topic in TOPICS:
            rows = [[str(x["pid"]).split(":")[-1], x["title"][:120], fmt_price(x["price"], lang), fmt_price(x["was"], lang),
                     round(x["off"] * 100), x["img"], x["url"]] for x in candidates(lang, topic)[:PER_TOPIC]]
            if len(rows) >= 8:                              # a topic with fewer would soon go silent
                d[lang][topic] = rows
                n += len(rows)
    s = json.loads((Path(__file__).resolve().parents[1] / "config" / "settings.json").read_text(encoding="utf-8"))
    (out / "dc-audio.json").write_text(json.dumps({l: audio(l, s) for l in ("es", "en")}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / "dc.json").write_text(json.dumps({"tz": {l: v["timezone"] for l, v in langs.items()}, "d": d}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return n
