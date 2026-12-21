"""Short link for one product shown in a video: dealim.net/v/N -> AliExpress (affiliate, subid <lang>_<src>_video, subid1=<src>).

    python3 -m tools.video_link --id 1005009094595686 --lang es --src tt

Refuses a product without a known commission (COMMISSION RULE, CLAUDE.md): a hand pick with comm_ok in the last
10 days, or a live deal with a feed commission > 0. Writes data/live_links_v.json (kept by every site build) and
public/v/N.html + public/v/index.html so the link works as soon as Cloudflare Pages deploys this commit.
Commit both (git add data/live_links_v.json public/v) and push; then check https://dealim.net/v/N answers.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/"


def find(iid: str, lang: str):
    s = json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8"))
    since = (date.today() - timedelta(days=10)).isoformat()
    for key in ("audiophile_picks", "talia_picks", "fashion_picks"):
        for x in s.get(key, []):
            if str(x["id"]) == iid:
                if (x.get("comm_ok") or "") < since:
                    sys.exit(f"{iid}: comm_ok {x.get('comm_ok')} is older than 10 days. Check SiteStripe first.")
                return dict(name=x.get(f"name_{lang}") or x["name"], img=x.get("img", ""), usd=x.get("price_usd"), old=x.get("list_usd"))
    for d in json.loads((ROOT / "data" / f"deals_{lang}.json").read_text(encoding="utf-8")):
        if str(d["pid"]).endswith(":" + iid) and not d.get("expired") and (d.get("commission") or 0) > 0:
            return dict(name=d.get("title_local") or d["title"], img=d.get("image", ""), usd=d.get("price_usd"), old=d.get("old_price_usd"))
    sys.exit(f"{iid}: no known commission (not a checked pick, not a live deal). No link.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--lang", choices=["es", "en", "he"], required=True)
    ap.add_argument("--src", default="tt", choices=["tt", "yt", "ig", "fb"])
    a = ap.parse_args()
    from engine.core import LANGS
    from video.live import redirect_html, index_html
    p = find(a.id, a.lang)
    f = ROOT / "data" / "live_links_v.json"
    links = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    url = (BASE + "?ulp=" + urllib.parse.quote(f"https://www.aliexpress.com/item/{a.id}.html", safe="")
           + f"&subid={a.lang}_{a.src}_video&subid1={a.src}")
    hit = next((x for x in links if x["url"] == url), None)
    if not hit:
        c = LANGS[a.lang]
        money = lambda u: (f"{float(u) * c['currency_rate_from_usd']:,.2f} {c['currency']}" if a.lang == "he"
                           else f"{c['currency']}{float(u) * c['currency_rate_from_usd']:,.2f}") if u else ""
        off = f"-{round((1 - float(p['usd']) / float(p['old'])) * 100)}%" if p.get("old") and p.get("usd") and float(p["old"]) > float(p["usd"]) else ""
        hit = dict(n=max([x["n"] for x in links] or [0]) + 1, url=url, name=p["name"][:60], img=p["img"], price=money(p["usd"]), off=off,
                   slug=f"{a.lang}-{a.id}", day=date.today().isoformat())
        links.append(hit)
        f.write_text(json.dumps(links, indent=1, ensure_ascii=False), encoding="utf-8")
    out = ROOT / "public" / "v"
    out.mkdir(parents=True, exist_ok=True)
    for x in links:
        (out / f"{x['n']}.html").write_text(redirect_html(x["url"]), encoding="utf-8")
    (out / "index.html").write_text(index_html(links[::-1][:60], "v"), encoding="utf-8")
    print(f"dealim.net/v/{hit['n']}")


if __name__ == "__main__":
    main()
