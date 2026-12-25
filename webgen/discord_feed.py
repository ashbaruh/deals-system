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
    (out / "dc.json").write_text(json.dumps({"tz": {l: v["timezone"] for l, v in langs.items()}, "d": d}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return n
