"""Fix what can be fixed without a person, before the site is published (Ash, 24.12.2026: "the system must fix itself").
Runs after the engine on every Deals run. A single bad product never blocks the rest: it is corrected or taken down,
the site is rebuilt, and every action is written to data/heal_log.json. Hand-picked items (manual_checks) are never touched.
If a rule wants to take down more than MAX_SHARE of a language, the rule itself is suspect: nothing is removed and the run reports it."""
import json
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

sys.path.insert(0, ".")
from engine.core import DATA, LANGS, SETTINGS, _BAD_LISTING_RE, refile, today_iso  # noqa: E402
from engine.run import cap_was, dead_pids, is_manual  # noqa: E402
from engine.translate import _FOREIGN, wrong_language  # noqa: E402

MAX_SHARE = 0.10
LOG = DATA / "heal_log.json"
AFFILIATE = re.compile(r"^https://[^/]+/g/")


def bad_reason(d: dict, dead: set, limit: str) -> str:
    """Why this live deal must not be on the site ("" = fine)."""
    price = d.get("price_usd")
    if not isinstance(price, (int, float)) or price <= 0:
        return "no price"
    if not (d.get("title") or "").strip() or not str(d.get("image") or "").startswith("http"):
        return "no title or image"
    if not AFFILIATE.search(d.get("url") or ""):
        return "buy link is not an affiliate link"
    if d["pid"] in dead:
        return "on the dead list"
    if _BAD_LISTING_RE.search(d["title"]):
        return "blocked kind of listing"
    if d.get("store") == "aliexpress":
        if not d.get("commission"):
            return "no commission"
        if d.get("seen") and d["seen"] < limit:
            return "gone from the feed"
    return ""


def correct(d: dict, lang: str) -> list:
    """Repairs that keep the deal on the site."""
    done = []
    n = refile(d["title"], d.get("niche", ""))
    if n != d.get("niche", ""):
        d["niche"] = n
        done.append("moved category")
    old = d.get("old_price_usd")
    if d.get("store") == "aliexpress" and old and old > d["price_usd"] and d.get("median_30d", 0) > old * 1.01:
        cap_was(d, old)
        done.append("corrected 'was' price")
    t = d.get("title_local") or ""
    if t and (_FOREIGN.search(t) or wrong_language(t, lang)):
        d["title_local"] = ""                  # shows the shop's title now, translated again on the next run
        done.append("dropped a bad translation")
    return done


def missing_image(d: dict) -> bool:
    """True only for a definite "not there" answer; a timeout or a block proves nothing."""
    try:
        req = urllib.request.Request(d["image"], method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
        urllib.request.urlopen(req, timeout=12).close()
    except urllib.error.HTTPError as e:
        return e.code in (404, 410)
    except Exception:  # noqa: BLE001
        return False
    return False


def heal(lang: str, deals: list, images: bool = True) -> tuple:
    """-> (log rows, problems). Changes deals in place."""
    today, rows, problems = today_iso(), [], []
    limit = (date.fromisoformat(today) - timedelta(days=SETTINGS.get("expire_absent_days", 4) + 3)).isoformat()
    dead, live = dead_pids(lang), [d for d in deals if not d.get("expired")]
    out = {}
    for d in live:
        if is_manual(d):
            continue
        why = bad_reason(d, dead, limit)
        if why:
            out[d["pid"]] = why
        else:
            rows += [[today, lang, d["pid"], x] for x in correct(d, lang)]
    if images:                                  # what visitors see first
        top = sorted((d for d in live if d["pid"] not in out and not is_manual(d)), key=lambda d: -d.get("heat", 0))[:80]
        with ThreadPoolExecutor(12) as ex:
            gone = [d for d, m in zip(top, ex.map(missing_image, top)) if m]
        if len(gone) <= 10:                     # more than that = the image host refuses this machine
            out.update({d["pid"]: "picture is gone" for d in gone})
    if len(out) > MAX_SHARE * max(len(live), 1):
        why = max(set(out.values()), key=list(out.values()).count)
        return rows, [f"{lang}: self-heal wanted to remove {len(out)} of {len(live)} deals (mostly: {why}); removed none"]
    for d in deals:
        if d["pid"] in out and not d.get("expired"):
            d["expired"], d["ended"] = True, today
            rows.append([today, lang, d["pid"], "taken down: " + out[d["pid"]]])
    return rows, problems


def main() -> int:
    rows, problems = [], []
    for lang in LANGS:
        f = DATA / f"deals_{lang}.json"
        deals = json.loads(f.read_text(encoding="utf-8"))
        r, p = heal(lang, deals)
        rows += r
        problems += p
        if r:
            f.write_text(json.dumps(deals, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(" ".join(r) for r in rows) or "self-heal: nothing to fix")
    if rows:
        old = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else []
        LOG.write_text(json.dumps((rows + old)[:400], ensure_ascii=False, indent=0), encoding="utf-8")
        from webgen.build import build
        print("site pages:", build())
    if problems:
        print("\n".join(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
