"""Read-only check of the live site. Exit 1 on a problem, so GitHub emails the owner. Changes nothing."""
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, ".")
from webgen import coupons as C  # noqa: E402

BASE = "https://dealim.net"
problems = []


def get(path: str) -> str:
    for attempt in range(3):
        try:
            req = urllib.request.Request(BASE + path, headers={"User-Agent": "Mozilla/5.0 (dealim-healthcheck)"})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(10)
    problems.append(f"{path}: {type(err).__name__} {err}")
    return ""


# The check runs right after the commit, while Cloudflare is still publishing the previous version (it failed for
# that reason on 13.12, 18.12 and 21.12). A problem counts only if it is still there after 5 more minutes.
def site_checks() -> int:
    cfg = C.cfg()
    for lang in ("he", "es", "en"):
        expired = {x["code"] for b in ("public", "new_user") if C.market_day(lang) > cfg[b]["valid_until"] for x in cfg[b]["codes"]}      # by the clock of that market, as on the page
        home = get(f"/{lang}/")
        links = len(re.findall(r"(?:rzekl\.com|xnmik\.com)/g/", home))
        if home and links < 20:
            problems.append(f"/{lang}/: only {links} affiliate links")
        shown = set(re.findall(r'class="cpc">([A-Z0-9]+)', get(f"/{lang}/coupons")))
        if shown & expired:
            problems.append(f"/{lang}/coupons: expired codes shown {sorted(shown & expired)}")
    if "?ref=tt" not in get("/es/tt"):
        problems.append("/es/tt: short link used in videos is missing (visits lose their source)")
    try:
        with urllib.request.urlopen(urllib.request.Request(BASE + "/no-such-page-check", headers={"User-Agent": "Mozilla/5.0 (dealim-healthcheck)"}), timeout=40) as r:
            problems.append(f"missing pages answer {r.status} instead of 404")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            problems.append(f"missing pages answer {e.code} instead of 404")
    except Exception as e:  # noqa: BLE001
        problems.append(f"404 check: {e}")
    sm = get("/sitemap.xml")
    urls = sm.count("<loc>")
    if urls < 80:      # no deal pages since 1.1.2027
        problems.append(f"sitemap has only {urls} urls")
    if "/deal/" in sm:
        problems.append(f"sitemap lists {sm.count('/deal/')} deal pages (they are noindex)")
    return urls


for _try in range(6):
    problems.clear()
    urls = site_checks()
    if not problems:
        break
    if _try < 5:
        time.sleep(60)
last = subprocess.run(["git", "log", "-1", "--format=%ct", "--grep=^Deals run"], capture_output=True, text=True).stdout.strip()
if last and time.time() - int(last) > 13 * 3600:      # 4 runs a day, longest gap 9 h (was 26 h: a stopped scheduler was hidden by the nightly backup run)
    problems.append(f"no Deals run commit for {int((time.time() - int(last)) / 3600)} hours")

# Cloudflare Pages (free) publishes 500 times a month; past that the site freezes until the 1st (24.12: 324 used, over half for nothing).
def builds_this_month() -> int:
    n, since = 0, time.strftime("%Y-%m-01T00:00:00Z", time.gmtime())
    for page in range(1, 12):
        req = urllib.request.Request(f"https://api.github.com/repos/ashbaruh/deals-system/commits?since={since}&per_page=100&page={page}", headers={"User-Agent": "dealim"})
        if os.environ.get("GH_TOKEN"):
            req.add_header("Authorization", "Bearer " + os.environ["GH_TOKEN"])
        with urllib.request.urlopen(req, timeout=30) as r:
            rows = json.loads(r.read())
        n += sum(not c["commit"]["message"].startswith("[CF-Pages-Skip]") for c in rows)
        if len(rows) < 100:
            break
    return n


if os.environ.get("GITHUB_WORKFLOW") == "Health check":       # twice a day is enough
    try:
        _n = builds_this_month()
        print(f"site builds this month: {_n} of 500")
        if _n > 440:
            problems.append(f"{_n} of Cloudflare's 500 monthly site builds are used; at 500 the site stops updating until the 1st. Push less often and use [CF-Pages-Skip].")
    except Exception as e:  # noqa: BLE001
        print("build count not checked:", type(e).__name__)

# COMMISSION RULE: every hand-picked product must have a recent SiteStripe commission check ("comm_ok" date in config/settings.json).
import json  # noqa: E402
from datetime import date as _d  # noqa: E402
_s = json.load(open("config/settings.json", encoding="utf-8"))
for _k in ("talia_picks", "fashion_picks", "audiophile_picks"):
    _bad = [x["id"] for x in _s.get(_k, []) if not x.get("comm_ok") or (_d.today() - _d.fromisoformat(x["comm_ok"])).days > 10]
    if _bad:
        problems.append(f"{_k}: no commission check in the last 10 days: {_bad[:8]}")

_mc = _s.get("manual_checks", {})
_bad = [i for i, d in _mc.items() if not d or (_d.today() - _d.fromisoformat(d)).days > 10]
if _bad:
    problems.append(f"manual_checks: no commission/link check in the last 10 days: {_bad[:8]}")
if not _mc:
    problems.append("manual_checks is empty")

# Is the content true? (prices, dead products, store names, ended events, links): tools/data_check.py
sys.path.insert(0, ".")
from tools.data_check import run as data_check  # noqa: E402
problems += data_check()

print("\n".join(problems) or f"OK: sitemap {urls} urls")
sys.exit(1 if problems else 0)
