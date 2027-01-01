"""One full run: feeds -> history -> deals -> archive -> Telegram -> site.

Feed sources per language come from env vars (GitHub Secrets), e.g.
  FEEDS_HE="aliexpress=https://...admitad feed url...,banggood=https://..."
If a language has no feed configured, the mock feed in mock/ is used (local testing).
"""
from __future__ import annotations

import time
from pathlib import Path
import json
from datetime import date, timedelta
import os
import sys
import traceback

from .core import out_of_season, site_floor, DATA, LANGS, ROOT, SETTINGS, History, select_deals, stream_products, today_iso, too_low
from .telegram import notify_owner, post_deal
from .translate import localize
from . import bot

ARCHIVE_MAX = 900
RETIRED_MAX = 2000      # ended deals whose pages stay up for search engines


def feed_sources(lang: str) -> list[tuple[str, str]]:
    raw = os.environ.get(f"FEEDS_{lang.upper()}", "").strip()
    if not raw:
        # Mock data only on explicit request – never in production.
        mock = ROOT / "mock" / "feed.csv"
        if os.environ.get("DEALS_MOCK") == "1" and mock.exists():
            return [("aliexpress", str(mock))]
        return []
    out = []
    for part in raw.split(","):
        part = part.strip()
        if part.startswith("http"):             # bare link pasted without "store=" prefix
            store = "banggood" if "banggood" in part.lower() else "aliexpress"
            out.append((store, part))
            continue
        store, _, url = part.partition("=")
        if url.startswith("http"):
            out.append((store.strip(), url.strip()))
    return out


_FEED_CACHE: dict[str, list] = {}


def _keep(p) -> bool:
    """Keep only products that match a niche (the feed has millions of rows)."""
    from .core import assign_niche
    return bool(assign_niche(p, next(iter(LANGS))))


def _load_cached_buckets():
    """Products saved by the parallel bucket-fetch jobs (engine.fetch), or None."""
    d = os.environ.get("FEED_CACHE_DIR")
    # Hot Products (15830) first: when a pid is also in a price bucket, keep the hot link and rate.
    hot = f"products_{SETTINGS.get('hot_feed_id', 15830)}."
    files = sorted(Path(d).glob("products_*.json.gz"), key=lambda f: (not f.name.startswith(hot), f.name)) \
        if d and Path(d).is_dir() else []
    if not files:
        return None
    import gzip
    from .core import Product
    seen, out = set(), []
    for f in files:
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for r in json.load(fh):
                if r["pid"] not in seen:
                    seen.add(r["pid"])
                    out.append(Product(**r))
        print(f"[feed] {f.name}: total now {len(out)}", flush=True)
    return out


def load_products(lang: str, errors: list[str]):
    if "buckets" not in _FEED_CACHE:
        _FEED_CACHE["buckets"] = _load_cached_buckets()
    if _FEED_CACHE["buckets"]:
        return list(_FEED_CACHE["buckets"])
    products = []
    for store, src in feed_sources(lang):
        if src in _FEED_CACHE:                  # same feed shared by several languages
            products += _FEED_CACHE[src]
            continue
        print(f"[feed:{store}] downloading...", flush=True)
        for attempt in range(2):
            try:
                stats = {} if os.environ.get("PREVIEW") == "1" else None
                url = src
                hours = SETTINGS.get("feed_delta_hours")
                if hours and url.startswith("http") and "last_import" not in url:
                    # Only products changed since then: far smaller than the ~4 GB full feed,
                    # and every category is included (the full download gets cut off part-way).
                    from datetime import datetime, timedelta, timezone
                    since = (datetime.now(timezone.utc) - timedelta(hours=hours)).strftime("%Y.%m.%d.%H.%M")
                    url += ("&" if "?" in url else "?") + f"last_import={since}"
                    print(f"[feed:{store}] delta mode: changes since {since} UTC", flush=True)
                items = stream_products(url, store, _keep, stats)
                if stats is not None:
                    top = sorted(stats["categories"].items(), key=lambda kv: -kv[1])[:400]
                    (DATA / "feed_diag.json").write_text(json.dumps(
                        {"total": stats["total"], "kept": stats["kept"], "top_categories": top},
                        ensure_ascii=False, indent=1), encoding="utf-8")
                _FEED_CACHE[src] = items
                products += items
                break
            except Exception as e:  # network or format problem: retry, then report
                print(f"[feed:{store}] attempt {attempt + 1} failed: {e}", flush=True)
                if attempt == 1:
                    errors.append(f"{lang}/{store}: feed failed ({e.__class__.__name__}: {str(e)[:120]})")
                else:
                    import time
                    time.sleep(180)          # give the feed server a breather before retrying
    return products


def _still_valid(a: dict, lang: str) -> bool:
    """Drop archived deals that today's (stricter) category rules would not accept."""
    from .core import Product, assign_niche
    if a.get("store") == "chicme" and LANGS[lang]["country"] not in ("ES", "US"):
        return False                            # ChicMe does not ship to Israel (checkout, 1.12)
    p = Product(pid=a["pid"], store=a.get("store", ""), title=a["title"], price_usd=a["price_usd"],
                old_price_usd=None, url="", image="", category=a.get("category", ""))
    p.price_usd = a.get("entry_price", a["price_usd"])   # later price changes never remove a deal
    n = assign_niche(p, lang)
    if a.get("niche") == "dollar":
        return bool(n) and n in SETTINGS.get("dollar_from_niches", [])
    top = SETTINGS.get(f"max_price_usd_{n}", SETTINGS.get("max_price_usd", 1e9))
    low = SETTINGS.get(f"min_price_usd_{n}", SETTINGS.get("min_price_usd", 0))
    return n == a.get("niche") and low <= p.price_usd <= top


def joom_showcase(products, lang: str, today: str) -> list:
    """Products from stores with no reference price (Joom: Spanish site; ChicMe: all sites), shown
    while their own price history builds up. No discount claim, just the price. Rotates daily,
    a few per category, and keeps at most `<store>_showcase` of each store on the site."""
    stores = (["joom"] if lang == "es" else []) + ["chicme"]
    return [d for st in stores for d in _store_showcase(products, lang, today, st)]


def _store_showcase(products, lang: str, today: str, store: str) -> list:
    import hashlib
    from .core import Deal
    want = SETTINGS.get(f"{store}_showcase", 0)
    if not want:
        return []
    path = DATA / f"deals_{lang}.json"
    live = sum(1 for a in (json.loads(path.read_text(encoding="utf-8")) if path.exists() else [])
               if a.get("showcase") and not a.get("expired") and a.get("store", "joom") == store)
    need = max(0, want - live)
    if not need:
        return []
    per = SETTINGS.get(f"{store}_showcase_per_niche", 3)
    lo, hi = SETTINGS.get(f"{store}_showcase_price_usd", [8, 90])
    country = LANGS[lang]["country"]
    pool = [p for p in products if p.store == store and p.niche and p.image and lo <= p.price_usd <= hi
            and (not p.ships_to or country in p.ships_to)
            and 20 <= len(p.title) <= 140]
    pool.sort(key=lambda p: hashlib.md5(f"{today}{p.pid}".encode()).hexdigest())
    out, cnt = [], {}
    for p in pool:
        if cnt.get(p.niche, 0) >= per:
            continue
        cnt[p.niche] = cnt.get(p.niche, 0) + 1
        out.append(Deal(product=p, lang=lang, median_30d=p.price_usd, discount=0.0, heat=40.0, history=[]))
        if len(out) >= need:
            break
    print(f"[{lang}] {store} showcase: +{len(out)} (live {live}, pool {len(pool)})", flush=True)
    return out


def dead_pids(lang: str) -> set:
    """Products found removed or wrong on the store (manual list in settings "dead_pids")."""
    return set(SETTINGS.get("dead_pids", {}).get(lang, []))


def is_manual(a: dict) -> bool:
    """Hand-added deals (settings "manual_checks"): never trimmed, expired or re-filtered. Only dead_pids removes them."""
    return a["pid"].split(":")[-1] in SETTINGS.get("manual_checks", {})


def cap_was(d: dict, shop_old=None):
    """Keep the shown "was" price at or below the shop's own original price, and the % in line with it."""
    if shop_old:
        d["old_price_usd"] = round(shop_old, 2)
    old, was = d.get("old_price_usd"), d.get("median_30d")
    if old and was and old < was:
        d["median_30d"] = round(max(old, d["price_usd"]), 2)
        d["discount"] = round(max(0.0, 1 - d["price_usd"] / d["median_30d"]), 3)


def drop_too_low(archive: list, today: str, keep: int = 4) -> int:
    """End deals whose price is probably not the product's (core.too_low), the most extreme first. A category keeps
    `keep` deals, so the visitor check never finds it empty; the rest go on a later run, once it has been refilled."""
    live, n = {}, 0
    for d in archive:
        if not d.get("expired"):
            live[d["niche"]] = live.get(d["niche"], 0) + 1
    bad = [d for d in archive if not d.get("expired") and not is_manual(d) and too_low(d.get("store"), d["price_usd"], d.get("old_price_usd"))]
    for d in sorted(bad, key=lambda d: d["price_usd"] / d["old_price_usd"]):
        if live[d["niche"]] > keep:
            d["expired"], d["ended"] = True, today
            live[d["niche"]] -= 1
            n += 1
    return n


def update_archive(lang: str, new_deals, products, today: str):
    from webgen.build import slug  # local import keeps engine importable without site/
    path = DATA / f"deals_{lang}.json"
    archive = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    from .core import Product as _P, assign_niche as _an, refile as _rf
    for a in archive:                       # seasonal niche takes over matching items that were filed elsewhere
        if is_manual(a):
            continue
        a["niche"] = _rf(a["title"], a.get("niche", ""))    # items the shop filed in the wrong category (23.12)
        if a.get("niche") not in ("christmas", "dollar") and a.get("store") not in ("joom", "chicme"):
            if _an(_P(pid=a["pid"], store=a.get("store", ""), title=a["title"], price_usd=a["price_usd"],
                      old_price_usd=None, url="", image="", category=a.get("category", "")), lang) == "christmas":
                a["niche"] = "christmas"
    archive = [a for a in archive if is_manual(a) or _still_valid(a, lang)]
    if products is not None:                # None = publishing a reviewed preview, no fresh prices
        current = {p.pid: p.price_usd for p in products}
        links = {p.pid: (p.url, p.commission) for p in products if p.url}
        shop_old = {p.pid: p.old_price_usd for p in products if p.old_price_usd}
        floor = site_floor()
        cutoff = (date.fromisoformat(today) - timedelta(days=3)).isoformat()
        live = {}
        for d in archive:
            if not d.get("expired"):
                live[d["niche"]] = live.get(d["niche"], 0) + 1
        dead = dead_pids(lang)
        stores = {p.store for p in products}
        absent = SETTINGS.get("expire_absent_days", 10)
        # Age by absence only on a full feed: not in delta mode or a single-niche fill.
        full = not SETTINGS.get("feed_delta_hours") and not os.environ.get("ONLY_NICHE") and not os.environ.get("FEED_MISSING")
        stale_cut = (date.fromisoformat(today) - timedelta(days=absent)).isoformat()
        aged = 0
        for d in sorted(archive, key=lambda a: a.get("day", today)):   # oldest first
            if d["pid"] in dead:
                if not d.get("expired"):
                    d["expired"], d["ended"] = True, today
                    live[d["niche"]] -= 1
                continue
            if d.get("expired"):
                continue
            now = current.get(d["pid"])
            # The feed is partial and rotates, so absence is weak evidence. A price rise never
            # expires a deal (Ash 12.12: keep the site full); only when absent 3+ days AND the niche still keeps its minimum on the site.
            gone = now is None and not SETTINGS.get("feed_delta_hours") and d.get("day", today) < cutoff \
                and live.get(d["niche"], 0) > floor
            # "seen" = last day the pid was in the feed (clock starts on the first run that tracks it).
            if now is not None:
                d["seen"] = today
                if d["pid"] in links:                  # use the current (possibly higher-paying) link
                    d["url"] = links[d["pid"]][0]
                    if links[d["pid"]][1] is not None:
                        d["commission"] = links[d["pid"]][1]
            elif full and d.get("store") in stores and d.setdefault("seen", today) < stale_cut:
                gone, aged = True, aged + 1
            if gone and not is_manual(d):
                d["expired"], d["ended"] = True, today
                live[d["niche"]] -= 1
            elif now is not None and now != d["price_usd"]:       # show today's price and discount
                d.setdefault("entry_price", d["price_usd"])
                d["price_usd"] = round(now, 2)
                d["mod"] = today                       # sitemap lastmod
                if d.get("discount", 0) > 0 and d.get("median_30d"):
                    d["discount"] = round(max(0.0, 1 - now / d["median_30d"]), 3)
                else:
                    d["median_30d"] = round(now, 2)
        for d in archive:                      # the "was" price follows the shop's current one, never above it (22.12)
            if not d.get("expired") and d.get("store") == "aliexpress":
                cap_was(d, shop_old.get(d["pid"]))
        drop_too_low(archive, today)
        if aged:
            print(f"[{lang}] expired {aged} deals absent {absent}+ days", flush=True)
    def same(x):   # same listing under another pid: identical title and price
        return (x.get("title"), x.get("price_usd"))
    shown = {same(a): a["pid"] for a in archive if not a.get("expired")}
    for deal in new_deals:
        d = deal.to_dict()
        if shown.setdefault(same(d), d["pid"]) != d["pid"]:
            continue
        if d.get("store") in ("joom", "chicme") and d.get("discount", 0) < 0.05:
            d["showcase"] = True
        d["slug"] = slug(d["title"], d["pid"])
        d["day"] = today
        archive = [a for a in archive if a["pid"] != d["pid"]]
        archive.insert(0, d)
    dropped = []
    if len(archive) > ARCHIVE_MAX:          # trim expired first, then the oldest of crowded niches
        floor = site_floor()
        archive = [a for a in archive if not a.get("expired")] + [a for a in archive if a.get("expired")]
        cnt = {}
        for a in archive:
            cnt[a["niche"]] = cnt.get(a["niche"], 0) + 1
        for a in sorted(reversed(list(archive)), key=lambda a: not (a.get("expired") or out_of_season(a["niche"]))):   # stable: ended and past-season first, then the oldest
            if len(archive) <= ARCHIVE_MAX:
                break
            if a.get("expired") or ((cnt[a["niche"]] > floor or out_of_season(a["niche"])) and not is_manual(a)):
                archive.remove(a); cnt[a["niche"]] -= 1
                dropped.append(a)
    retire(lang, dropped, archive)
    path.write_text(json.dumps(archive, ensure_ascii=False, indent=1), encoding="utf-8")
    return archive


def retire(lang: str, dropped: list, archive: list):
    """Deals trimmed from the archive keep their page (shown as ended) so Google doesn't hit a 404
    and drop it from the index. Newest RETIRED_MAX per language; never a pid that is live again."""
    path = DATA / f"retired_{lang}.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    live = {a["pid"] for a in archive}
    seen, out = set(), []
    today = date.today().isoformat()
    newly = [dict(x, expired=True) if x.get("expired") else dict(x, expired=True, ended=today) for x in dropped]
    for d in newly + old:
        if d["pid"] in live or d["pid"] in seen:
            continue
        seen.add(d["pid"]); out.append(d)
    out = out[:RETIRED_MAX]
    if dropped or len(out) != len(old):
        path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


def retranslate(hist) -> int:
    """Translate titles of deals already on the site (no feed download), then rebuild."""
    from types import SimpleNamespace as NS
    from webgen.build import build
    for lang in LANGS:
        if lang == "en":
            continue
        path = DATA / f"deals_{lang}.json"
        archive = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        if os.environ.get("RETRANSLATE_ALL") == "1":   # redo every title with the item check in translate._batch
            db = hist.db
            db.execute("CREATE TABLE IF NOT EXISTS titles(pid TEXT, lang TEXT, title TEXT, PRIMARY KEY(pid, lang))")
            db.executemany("DELETE FROM titles WHERE pid=? AND lang=?", [(a["pid"], lang) for a in archive])
            db.commit()
            for a in archive:
                a["title_local"] = ""
        todo = [NS(product=NS(pid=a["pid"], title=a["title"], title_local="")) for a in archive if not a.get("title_local")]
        localize(todo, lang, hist)
        got = {t.product.pid: t.product.title_local for t in todo if t.product.title_local}
        for a in archive:
            if a["pid"] in got:
                a["title_local"] = got[a["pid"]]
        path.write_text(json.dumps(archive, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{lang}: translated {len(got)} of {len(todo)} titles", flush=True)
    print("site pages:", build())
    return 0


def publish_preview(hist, today, base, errors) -> int:
    """Post the picks saved by the last preview run, without downloading the feed again."""
    from dataclasses import fields
    from .core import Deal, Product
    from webgen.build import click_url, build
    names = {f.name for f in fields(Product)}
    total = 0
    for lang in LANGS:
        f = DATA / f"preview_{lang}.json"
        if not f.exists():
            continue
        deals, site_only = [], []
        for d in json.loads(f.read_text(encoding="utf-8")):
            p = Product(**{k: v for k, v in d.items() if k in names})
            (site_only if d.get("site_only") else deals).append(Deal(product=p, lang=lang, median_30d=d["median_30d"], discount=d["discount"],
                              heat=d["heat"], history=[tuple(x) for x in d["history"]]))
        archive = update_archive(lang, deals + site_only, None, today)
        by_pid = {a["pid"]: a for a in archive}
        links, posted = {}, []
        for deal in deals:
            a = by_pid.get(deal.product.pid)
            if a is None:              # duplicate listing kept off the site
                continue
            links[deal.product.pid] = click_url(a, "tg")
            if post_deal(deal, links[deal.product.pid], f"{base}/{lang}/deal/{a['slug']}.html"):
                hist.mark_posted(deal.product.pid, lang, today)
                posted.append(deal)
                total += 1
            time.sleep(4)                   # stay well under Telegram's per-channel rate limit
        bot.send_alerts(hist, lang, posted, links)
        f.unlink()
        print(f"{lang}: published {len(posted)} reviewed deals")
    print("site pages:", build())
    if errors:
        notify_owner("Deals run issues:\n" + "\n".join(errors))
    print(f"done: {total} posts")
    return 0


def main() -> int:
    today = today_iso()
    errors: list[str] = []
    if SETTINGS.get("paused"):
        print("paused via settings.json")
        return 0
    from . import fx
    fx.refresh()
    hist = History()
    posted_total = 0
    base = (os.environ.get("SITE_BASE_URL") or SETTINGS["site_base_url"]).rstrip("/")
    bot.ensure_owner()
    if os.environ.get("CLEANUP") == "1":
        bot.cleanup(hist)
        hist.db.execute("DELETE FROM posted")
        hist.db.commit()
        for l in LANGS:
            (DATA / f"deals_{l}.json").write_text("[]", encoding="utf-8")
    try:
        print("alert subscriptions moved to the private store:", bot.migrate_private(hist))
    except Exception as e:  # noqa: BLE001
        print(f"[bot] private store: {type(e).__name__}")
    bot.ensure_welcome(hist)

    bot.maintenance(hist)
    if os.environ.get("RETRANSLATE") == "1":
        bot.pre_event_posts(hist, today)
        bot.event_posts(hist, today)
        bot.promo_video(hist)
        return retranslate(hist)
    if os.environ.get("PUBLISH_PREVIEW") == "1":
        return publish_preview(hist, today, base, errors)

    loaded = {}
    for lang in LANGS:
        if SETTINGS.get("single_feed", True) and any(loaded.values()):
            # Same AliExpress catalogue for every language: download the ~1 GB feed once
            # (repeated downloads get throttled by the feed server).
            loaded[lang] = next(p for p in loaded.values() if p)
            continue
        try:
            loaded[lang] = load_products(lang, errors)
        except Exception:
            loaded[lang] = []
    fallback = next((p for p in loaded.values() if p), [])
    for lang in LANGS:
        if not loaded[lang] and fallback:
            # Same AliExpress catalogue and same affiliate account: if this language's
            # feed URL failed, use another language's download rather than post nothing.
            loaded[lang] = fallback
            errors.append(f"{lang}: own feed failed, used another language's feed")

    only = os.environ.get("ONLY_NICHE")
    if only:
        # Targeted fill: keep one niche, put everything on the site, post nothing now
        # (regular runs post from it under the normal daily limits).
        from .core import assign_niche
        SETTINGS["max_posts_per_run"] = 0
        for lang in LANGS:
            loaded[lang] = [p for p in loaded[lang] if assign_niche(p, lang) == only]
            print(f"[{lang}] only {only}: {len(loaded[lang])} products", flush=True)

    for lang in LANGS:
        try:
            # Never list a product the feed marks as paying nothing.
            products = [p for p in loaded[lang] if p.pid not in dead_pids(lang) and p.commission != 0]
            if not products:
                errors.append(f"{lang}: no products loaded – skipped (nothing posted)")
                continue
            hist.record(products, today)
            arch_path = DATA / f"deals_{lang}.json"
            prev = json.loads(arch_path.read_text(encoding="utf-8")) if arch_path.exists() else []
            from collections import Counter
            posted_today = Counter(a.get("niche") for a in prev if a.get("day") == today)
            if SETTINGS.get("posts_per_run_total", {}).get(lang):
                # Posts are spread over the day's runs: only what really went to the channel counts toward
                # the niche cap. Site-only deals added earlier today would otherwise block the later runs.
                sent = {r[0] for r in hist.db.execute("SELECT pid FROM posted WHERE lang=? AND day=?", (lang, today))}
                posted_today = Counter(a.get("niche") for a in prev if a["pid"] in sent)
            live_on_site = Counter(a.get("niche") for a in prev if not a.get("expired"))
            # Daily cap per channel (several scheduled runs a day, incl. backups GitHub may or may not fire)
            done_today = hist.db.execute("SELECT COUNT(*) FROM posted WHERE lang=? AND day=?", (lang, today)).fetchone()[0]
            run_cap = SETTINGS["max_posts_per_run"]
            SETTINGS["max_posts_per_run"] = max(0, min(run_cap, SETTINGS.get("max_posts_per_day", 10) - done_today))
            SETTINGS["_daily_left"] = max(0, SETTINGS.get("max_posts_per_day", 10) - done_today)
            # GitHub often fires scheduled runs hours late: never post into the audience's night
            from datetime import datetime as _dt
            from zoneinfo import ZoneInfo
            tz = {"he": "Asia/Jerusalem", "es": "Europe/Madrid", "en": "America/New_York"}.get(lang, "UTC")
            hour = _dt.now(ZoneInfo(tz)).hour
            if not (8 <= hour < 23) and not os.environ.get("PUBLISH_ANYTIME"):
                print(f"[{lang}] local hour {hour}: night, site only", flush=True)
                SETTINGS["max_posts_per_run"] = 0
            # One-off (Ash 29.11): the next run that posts to Telegram sends only "Talia's Closet" picks.
            # settings.telegram_talia_only = token; a marker in data/ makes it run once per channel.
            tok = SETTINGS.get("telegram_talia_only")
            marker = DATA / f"talia_tg_{tok}_{lang}.done"
            if tok and not marker.exists() and SETTINGS["max_posts_per_run"] > 0 and not only \
                    and not SETTINGS.get("preview_only"):
                import urllib.parse
                from webgen.build import TALIA
                from .telegram import post_talia
                picks = [x for x in SETTINGS.get("talia_picks", []) if x.get("live", True) and x.get("comm_ok") and lang not in x.get("hide_langs", [])]
                seen = {r[0] for r in hist.db.execute("SELECT pid FROM posted WHERE lang=? AND pid LIKE 'talia:%'", (lang,))}
                picks = [x for x in picks if "talia:" + x["id"] not in seen] or picks
                picks.sort(key=lambda x: x["price_usd"] / x["list_usd"] if x.get("list_usd") else 1)
                aff = SETTINGS.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
                n = 0
                for x in picks[:SETTINGS["max_posts_per_run"]]:
                    url = aff + "?ulp=" + urllib.parse.quote("https://www.aliexpress.com/item/" + x["id"] + ".html", safe="") \
                        + f"&subid={lang}_tg_talia"
                    if post_talia(x, lang, url, f"{base}/{lang}/talia", TALIA[lang]["t"]):
                        hist.mark_posted("talia:" + x["id"], lang, today)
                        n += 1
                        posted_total += 1
                        time.sleep(3)
                marker.write_text(f"{today} {n}\n", encoding="utf-8")
                print(f"[{lang}] Talia-only run: {n} posted, regular deals skipped", flush=True)
                SETTINGS["max_posts_per_run"] = 0
                SETTINGS["_daily_left"] = 0
            # Daily coupons post (Ash 10.12): once per day per channel, in posting hours only, outside the deal cap.
            cmark = DATA / f"coupons_tg_{today}_{lang}.done"
            if (8 <= hour < 23 or bool(os.environ.get("PUBLISH_ANYTIME"))) and not cmark.exists() and not only and not SETTINGS.get("preview_only"):
                try:
                    from .telegram import post_coupons
                    ok = post_coupons(lang, f"{base}/{lang}/coupons")
                    cmark.write_text(f"{today} {int(bool(ok))}\n", encoding="utf-8")
                    print(f"[{lang}] coupons post: {'sent' if ok else 'skipped'}", flush=True)
                except Exception as e:
                    print(f"[{lang}] coupons post failed: {type(e).__name__} {e}", flush=True)
            SETTINGS["_audio_extra_ok"] = SETTINGS["_daily_left"] > 0 \
                and (8 <= hour < 23 or bool(os.environ.get("PUBLISH_ANYTIME"))) and not only and not SETTINGS.get("preview_only")
            deals, site_only = select_deals(products, lang, hist, today, posted_today, live_on_site)
            SETTINGS["_audio_extra_ok"] = False
            SETTINGS.pop("_daily_left", None)
            SETTINGS["max_posts_per_run"] = run_cap
            site_only = site_only + joom_showcase(products, lang, today)
            localize(deals, lang, hist)
            localize(site_only, lang, hist)
            if SETTINGS.get("preview_only"):
                # Review mode: nothing goes public. The owner gets the picks privately
                # and they are saved for inspection; channels and site stay untouched.
                (DATA / f"preview_{lang}.json").write_text(json.dumps(
                    [d.to_dict() for d in deals] + [dict(d.to_dict(), site_only=True) for d in site_only],
                    ensure_ascii=False, indent=1), encoding="utf-8")
                lines = [f"{round(d.heat)}° -{round(d.discount * 100)}% ${d.product.price_usd:.2f} [{d.product.niche}] {d.product.title[:60]}" for d in deals]
                notify_owner(f"👀 Preview {lang} ({len(deals)}):\n" + "\n".join(lines))
                print(f"{lang}: {len(products)} products, {len(deals)} to post + {len(site_only)} site-only PREVIEW")
                continue
            archive = update_archive(lang, deals + site_only, products, today)
            by_pid = {a["pid"]: a for a in archive}
            from webgen.build import click_url
            links, posted = {}, []
            for deal in deals:
                a = by_pid.get(deal.product.pid)
                if a is None:          # duplicate listing kept off the site: don't post it either
                    continue
                links[deal.product.pid] = click_url(a, "tg")
                if post_deal(deal, links[deal.product.pid], f"{base}/{lang}/deal/{a['slug']}.html"):
                    hist.mark_posted(deal.product.pid, lang, today)
                    posted_total += 1
                    posted.append(deal)
            print(f"{lang}: alerts sent", bot.send_alerts(hist, lang, posted, links))
            if lang == "en" and posted:
                try:
                    from . import bluesky
                    n = 0
                    from .core import active_keyword_events
                    evs = active_keyword_events(today)
                    def _ev(d):     # deals that belong to a live keyword event (GTA 6...) go first
                        t = d.product.title
                        return next((e for e in evs if e["_rx"].search(t) and not (e["_ex"] and e["_ex"].search(t))), None)
                    for deal in sorted(posted, key=lambda d: _ev(d) is None)[:SETTINGS.get("bluesky_per_run", 2)]:
                        a = by_pid[deal.product.pid]
                        pct = round(deal.discount * 100)
                        name = " ".join((a.get("title_local") or a["title"]).split())[:90]
                        ev = _ev(deal)
                        tags = f"#AliExpress #deals #{a.get('niche', 'sale')}" + (" " + " ".join(ev.get("hashtags", [])) if ev else "")
                        text = (f"🔥 {name}\n${a['price_usd']:.2f} (-{pct}% {'vs price history' if len(deal.history) > 7 else 'vs store price'})\n" + tags)
                        n += bluesky.post(text, f"{base}/en/deal/{a['slug']}", name,
                                          f"Now ${a['price_usd']:.2f}, was ${a['median_30d']:.2f}. Prices can change.",
                                          a.get("image"))
                    print(f"en: bluesky posts {n}")
                except Exception:
                    errors.append("bluesky failed\n" + traceback.format_exc(limit=2))
            print(f"{lang}: {len(products)} products, {len(deals)} deals posted, {len(site_only)} site-only")
        except Exception:
            errors.append(f"{lang}: crashed\n{traceback.format_exc(limit=3)}")

    try:
        from webgen.build import build
        print("site pages:", build())
    except Exception:
        errors.append("site build failed – previous version stays online\n" + traceback.format_exc(limit=3))

    try:
        bot.event_posts(hist, today)
        bot.pre_event_posts(hist, today)
    except Exception:
        errors.append("event post failed\n" + traceback.format_exc(limit=2))
    try:
        bot.weekly(hist, today)
    except Exception:
        errors.append("weekly summary failed\n" + traceback.format_exc(limit=2))
    hist.prune(SETTINGS["history_retention_days"], today)
    try:
        from . import private_store
        print("posting memory backed up:", private_store.backup_memory(hist.db))
    except Exception as e:  # noqa: BLE001 - a backup must never break a run
        print(f"[backup] failed: {type(e).__name__}")
    if errors:
        notify_owner("⚠️ Deals run issues:\n" + "\n".join(errors))
    print(f"done: {posted_total} posts, {len(errors)} issues")
    return 1 if errors and posted_total == 0 and any("crashed" in e for e in errors) else 0


if __name__ == "__main__":
    sys.exit(main())
