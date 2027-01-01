"""Automatic checks on what the site really says (added 23.12.2026 after the scan of 22.12).
healthcheck.py checks that pages answer; this one checks that the content is true. Runs inside healthcheck, after every
Deals run, without a computer or a browser. Each check stands for a fault that really happened."""
import json
import pathlib
import re
import sys
import urllib.request
from datetime import date, datetime, timedelta

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.core import _BAD_LISTING_RE, refile  # noqa: E402
from engine.run import is_manual  # noqa: E402
from engine.translate import _FOREIGN, wrong_language  # noqa: E402

S = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8"))
CHANNELS = {"he": "mivtzaim_kuponim", "es": "ofertas_descuentos_es", "en": "discount_deals_promo"}


PUB = ROOT / "public"      # the gate also checks the live version from another folder


def data_problems(lang: str, deals: list, today: date) -> list:
    out, live = [], [d for d in deals if not d.get("expired")]
    ali = [d for d in live if d.get("store") == "aliexpress"]
    limit = (today - timedelta(days=S.get("expire_absent_days", 4) + 3)).isoformat()

    def add(name, rows):
        if rows:
            out.append(f"{lang}: {name}: {len(rows)} ({', '.join(d['pid'].split(':')[-1] for d in rows[:4])})")
    if len(live) < 600:
        out.append(f"{lang}: only {len(live)} live deals")
    add("'was' price above the shop's own", [d for d in ali if d.get("old_price_usd") and d["old_price_usd"] > d["price_usd"] and d["median_30d"] > d["old_price_usd"] * 1.01])
    add("test, fake or medical-claim listing", [d for d in live if not is_manual(d) and _BAD_LISTING_RE.search(d["title"])])
    add("filed in the wrong category", [d for d in live if not is_manual(d) and refile(d["title"], d.get("niche", "")) != d.get("niche", "")])
    add("gone from the feed but still live", [d for d in ali if not is_manual(d) and d.get("seen") and d["seen"] < limit])
    add("no commission", [d for d in ali if not is_manual(d) and not d.get("commission")])
    add("foreign letters in title", [d for d in live if _FOREIGN.search(d.get("title_local") or "")])
    add("Hebrew page, untranslated title", [d for d in live if wrong_language(d.get("title_local") or "", lang)])
    return out


def rate_problems(today: date) -> list:
    """The shekel rate was a fixed 3.70 while the market was 3.31 (24.12.2026)."""
    try:
        day = date.fromisoformat(json.loads((ROOT / "data/fx.json").read_text(encoding="utf-8"))["day"])
    except (OSError, KeyError, ValueError):
        return ["no shekel rate file (data/fx.json)"]
    return [f"shekel rate not refreshed since {day}"] if (today - day).days > 5 else []


def search_problems(lang: str) -> list:
    """Search showed every deal for any word (24.12.2026): it needs the index and the rule that makes [hidden] hide."""
    pub = PUB / lang
    try:
        n = len(json.loads((pub / "search.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return [f"{lang}: no search index"]
    ok = "[hidden]{display:none!important}" in (pub / "index.html").read_text(encoding="utf-8")
    return [] if n >= 600 and ok else [f"{lang}: site search broken ({n} items)"]


def page_problems(lang: str, today: str) -> list:
    out, pub = [], PUB / lang
    for f in [pub / "index.html", *sorted((pub / "niche").glob("*.html"))]:
        for href, txt in re.findall(r'<a class="go-btn"[^>]*href="([^"]+)"[^>]*>([^<]+)</a>', f.read_text(encoding="utf-8")):
            if re.search(r"joom\.com|chicme\.com", href) and re.search("AliExpress|אליאקספרס", txt):
                out.append(f"{lang}/{f.name}: button says AliExpress but goes to another store")
                break
    for ev in S.get("events", []):
        f = pub / "event" / f"{ev['key']}.html"
        if today > ev["end"] and f.exists() and 'class="ended"' not in f.read_text(encoding="utf-8"):
            out.append(f"{lang}: event {ev['key']} is over but shown as active")
    return out


def broken_links() -> list:
    pub, bad = PUB, set()
    for f in pub.glob("**/*.html"):
        for h in set(re.findall(r'href="(/[^/"][^"]*)"', f.read_text(encoding="utf-8"))):
            p = pub / h.split("?")[0].split("#")[0].strip("/")
            if not (p.is_file() or p.with_name(p.name + ".html").is_file() or (p / "index.html").is_file()):
                bad.add(h.split("?")[0])
    return [f"broken internal links: {len(bad)} ({', '.join(sorted(bad)[:4])})"] if bad else []


def coupon_repeats(lang: str) -> list:
    """The coupons post must go out once a day per channel (it went out twice on 22.12)."""
    try:
        req = urllib.request.Request(f"https://t.me/s/{CHANNELS[lang]}", headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        print(f"telegram {lang}: not checked ({e})")
        return []
    n: dict = {}
    for m in html.split('class="tgme_widget_message_wrap')[1:]:
        t = re.search(r'<time[^>]*datetime="(\d{4}-\d\d-\d\d)', m)
        if t and "🎟" in m and re.search(r"(?:BD|SN|IL)[A-Z]*\d\d", m):
            n[t[1]] = n.get(t[1], 0) + 1
    since = max("2026-12-23", (date.today() - timedelta(days=1)).isoformat())
    return [f"{lang}: coupons post sent {c} times on {d}" for d, c in n.items() if c > 1 and d >= since]


def amp_prices() -> list:
    """Setup tool amps must carry the price WITH a power supply (it showed the price without one until 23.12.2026)."""
    from webgen import audio_setup as AS
    amps = {AS.NS10, AS.NS01, AS.A07P, AS.A07M, AS.V3, AS.ZA3}   # Topping Mini 300 always ships with one
    bad = [x["name"] for x in S.get("audiophile_picks", []) if x["id"] in amps and (x.get("psu_usd") or 0) <= (x.get("price_usd") or 0)]
    return [f"amps without a valid power-supply price: {', '.join(bad)}"] if bad else []


def site_only(pub) -> list:
    """Checks of the built pages alone (used before publishing)."""
    global PUB
    keep, PUB = PUB, pathlib.Path(pub)
    try:
        out = []
        for lang in CHANNELS:
            out += search_problems(lang)
            n = len(list((PUB / lang / "deal").glob("*.html")))
            if n < 1000:
                out.append(f"{lang}: only {n} deal pages were built")
            out += page_problems(lang, date.today().isoformat())
        sm = (PUB / "sitemap.xml").read_text(encoding="utf-8") if (PUB / "sitemap.xml").exists() else ""
        urls = sm.count("<loc>")
        if urls < 80:      # no deal pages since 1.1.2027
            out.append(f"sitemap has only {urls} urls")
        if "/deal/" in sm:
            out.append(f"sitemap lists {sm.count('/deal/')} deal pages (they are noindex)")
        return out + broken_links()
    finally:
        PUB = keep


def market_rates() -> list:
    """Every currency number in the code against a second source, not the one engine/fx.py uses."""
    from engine.core import LANGS
    try:
        with urllib.request.urlopen("https://open.er-api.com/v6/latest/USD", timeout=20) as r:
            m = json.loads(r.read())["rates"]
    except Exception as e:  # noqa: BLE001
        print(f"market rates: not checked ({type(e).__name__})")
        return []
    return [f"{lang}: rate {LANGS[lang]['currency_rate_from_usd']} is far from the market {m[c]:.3f}" for lang, c in (("he", "ILS"), ("es", "EUR"))
            if abs(LANGS[lang]["currency_rate_from_usd"] / m[c] - 1) > 0.04]


def run() -> list:
    today, out = date.today(), []
    for lang in CHANNELS:
        deals = json.loads((ROOT / f"data/deals_{lang}.json").read_text(encoding="utf-8"))
        out += data_problems(lang, deals, today) + page_problems(lang, today.isoformat()) + coupon_repeats(lang) + search_problems(lang)
    return out + rate_problems(today) + market_rates() + amp_prices() + broken_links()


if __name__ == "__main__":
    p = run()
    print("\n".join(p) or f"OK: content checks {datetime.now():%Y-%m-%d %H:%M}")
    sys.exit(1 if p else 0)
