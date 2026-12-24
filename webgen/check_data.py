"""public/check.json: what the "paste a link" Telegram bot (Cloudflare Worker, cloudflare/scheduler-worker.js) may answer.

Only products whose commission we know (feed rate > 0, or a hand-picked item with a SiteStripe check in the last
10 days, per the COMMISSION RULE in CLAUDE.md). Everything else gets no buy link from the bot.
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/"


def build(out: Path, archives: dict, langs: dict) -> int:
    s = json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8"))
    today = date.today()
    fresh = (today - timedelta(days=21)).isoformat()
    picks_ok = (today - timedelta(days=10)).isoformat()
    p: dict = {}
    for lang, ds in archives.items():
        for d in ds:
            if d.get("store") != "aliexpress" or d.get("expired") or not (d.get("commission") or 0) > 0 or not d.get("price_usd"):
                continue
            seen = d.get("seen") or d.get("day") or ""
            if seen < fresh:
                continue
            iid = str(d["pid"]).split(":")[-1]
            r = p.setdefault(iid, {"u": float(d["price_usd"]), "o": d.get("old_price_usd"), "c": round(float(d["commission"]) * 100, 1),
                                   "s": seen, "t": {}})
            if seen > r["s"]:
                r.update(u=float(d["price_usd"]), o=d.get("old_price_usd"), s=seen)
            r["t"].setdefault("en", d["title"][:80])      # shop title: an English visitor never gets a Spanish name (22.12)
            r["t"][lang] = ((d.get("title_local") or d["title"]) if lang != "en" else d["title"])[:80]
    for key in ("audiophile_picks", "talia_picks", "fashion_picks"):
        for x in s.get(key, []):
            if (x.get("comm_ok") or "") < picks_ok or not x.get("price_usd"):
                continue
            r = p.setdefault(str(x["id"]), {"c": None, "t": {}})
            r.update(u=float(x["price_usd"]), o=x.get("list_usd"), s=x.get("checked") or x["comm_ok"])
            for lang in langs:
                r["t"].setdefault(lang, (x.get(f"name_{lang}") or x["name"])[:80])
    for r in p.values():
        if r.get("o") is not None:
            try:
                r["o"] = float(r["o"]) if r["u"] < float(r["o"]) <= r["u"] / (1 - s.get("max_shown_discount", 0.75)) else None
            except (TypeError, ValueError):
                r["o"] = None
        r.pop("c", None)      # public file: the bot never reads the commission rate (24.12)
    from webgen import coupons as C
    c = C.cfg()
    tl = C.local_today()
    codes = {}
    for lang in langs:
        rows = [dict(x, cur="$") for b in ("public",) for x in C._active(c[b], tl, lang)] + C.admitad_codes(lang, c, tl)
        codes[lang] = [[x["code"], x["off"], x["min"], x.get("cur") or "$"] for x in rows if x.get("off") and x.get("min") and "NEW" not in x["code"].upper()]  # new-user-only codes would mislead most people
    data = {"base": s.get("affiliate_base") or BASE, "day": today.isoformat(), "codes": codes,
            "cur": {l: [v["currency"], v["currency_rate_from_usd"]] for l, v in langs.items()}, "p": p}
    (out / "check.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return len(p)
