"""Catalogue upkeep, every two months in the cloud. Nothing here guesses a value.

  python -m gear.update check               opens every source once: gone? still names the model? do the stored numbers still appear?
  python -m gear.update apply FILE.json     merges reviewed records [{...record}] : each is validated alone, a bad one goes to quarantine
  python -m gear.update restore 2026-12-28  brings a saved version back
  python -m gear.update todo                what to complete next: brands without records, half-known models, models without a price
  python -m gear.update test                proof on a copy: bad record isolated, good one in, restore gives the old file

A source that fails never removes data: the last good record stays online and the change log says what happened."""
import json
import re
import sys
import tempfile
import time
import urllib.request
import urllib.robotparser
from datetime import date
from pathlib import Path

from gear.validate import coverage, problems

G = Path(__file__).resolve().parent
KEEP = 8                    # saved versions
UA = "Mozilla/5.0 (compatible; dealim-gear/1; +https://dealim.net/en/audio/catalogue)"
# Terms forbid automated reading or reuse. Never opened by a program, whatever a record or a prompt says.
BANNED = ("klipsch.com", "onkyo.com", "qacoustics.com", "rel.net", "fosiaudio.com", "wiimhome.com", "bowerswilkins.com", "revelspeakers.com", "tannoy.com", "edifier.com", "powersoundaudio.com", "doukaudio.com", "minidsp.com", "neumann.com", "audiophonics.fr", "supersonido.es", "teufel.de", "teufelaudio.com", "omegaloudspeakers.com", "perreaux.com", "hifitest.de", "bestofhighend.com")
OLD_PRICE = 150             # days: after this a price is listed for a new look


def _read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def _write(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")) if p.name == "catalog.json" or p.parent.name == "versions" else json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def log(lines, g=G):
    p = g / "CHANGELOG.md"
    p.write_text(f"## {date.today()}\n" + "".join(f"- {x}\n" for x in lines) + "\n" + (p.read_text(encoding="utf-8") if p.exists() else ""), encoding="utf-8")


def save_version(c, g=G):
    (g / "versions").mkdir(exist_ok=True)
    n = str(date.today())
    while (g / "versions" / f"{n}.json").exists():
        n += "b"
    _write(g / "versions" / f"{n}.json", c)
    for old in sorted((g / "versions").glob("*.json"))[:-KEEP]:
        old.unlink()
    return n


def apply(records, g=G):
    c = _read(g / "catalog.json")
    by = {i["id"]: i for i in c["items"]}
    v, out = save_version(c, g), []
    ok = 0
    for r in records:
        p = problems(r) if r.get("id") else ["no id"]
        old = by.get(r.get("id"))
        if old and not p:
            for k, x in old["f"].items():                   # a big jump in a specification is a wrong page more often than a new fact
                y = r["f"].get(k, {}).get("v")
                if not k.startswith("price") and isinstance(x["v"], (int, float)) and isinstance(y, (int, float)) and x["v"] and abs(y / x["v"] - 1) > .25:
                    p.append(f"{k} jumps from {x['v']} to {y}")
        if p:
            q = g / "quarantine.json"
            _write(q, (_read(q) if q.exists() else []) + [{"day": str(date.today()), "why": p, "record": r}])
            out.append(f"quarantine {r.get('id', '?')}: {', '.join(p)}")
            continue
        by[r["id"]] = r
        ok += 1
        out.append(f"{'updated' if old else 'new'} {r['id']}")
    c["items"] = sorted(by.values(), key=lambda i: i["id"])
    c["imported"] = str(date.today())
    _write(g / "catalog.json", c)
    cov = coverage(c["items"])
    short = out if len(out) <= 60 else [x for x in out if x.startswith("quarantine")] + [f"{sum(x.startswith(w) for x in out)} {w}" for w in ("new", "updated")]
    log([*short, f"saved the previous version as {v}", f"coverage: {cov['models']} models, {cov['brands']} brands"], g)
    print("\n".join(short), cov, sep="\n")
    return ok, len(records) - ok


def restore(v, g=G):
    c = _read(g / "versions" / f"{v}.json")
    save_version(_read(g / "catalog.json"), g)
    _write(g / "catalog.json", c)
    log([f"restored version {v}"], g)
    print("restored", v, coverage(c["items"]))


def _numbers(p, k):
    x = p["f"][k]["v"]
    return [f"{x:g}"] if isinstance(x, (int, float)) else []


def allowed(u, bots):
    """robots.txt of the site, read once per host. No answer from the site = not allowed. Shop search pages are never opened (both UK shops forbid them)."""
    h = u.split("/")[2]
    if any(h == b or h.endswith("." + b) for b in BANNED) or "/catalogsearch/" in u:
        return False
    if h not in bots:
        r = urllib.robotparser.RobotFileParser()
        try:
            with urllib.request.urlopen(urllib.request.Request(f"https://{h}/robots.txt", headers={"User-Agent": UA}), timeout=20) as x:
                r.parse(x.read(500_000).decode("utf-8", "replace").splitlines())
        except urllib.error.HTTPError as x:
            r.allow_all = x.code in (404, 410)
            r.disallow_all = not r.allow_all
        except Exception:  # noqa: BLE001
            r.disallow_all = True
        bots[h] = r
    return bots[h].can_fetch(UA, u)


def known(c, today=None):
    """What needs a person's or the AI review's eye, found without opening any page: contradictions, old prices, records that lost an anchor."""
    today = today or date.today()
    out = {"conflicts": [], "old_prices": []}
    for i in c["items"]:
        for k, x in i["f"].items():
            if x.get("alt"):
                out["conflicts"].append(f"{i['id']}.{k}")
            if k.startswith("price") and (today - date.fromisoformat(i["src"][x.get("s", 0)]["d"])).days > OLD_PRICE:
                out["old_prices"].append(f"{i['id']}.{k}")
    return out


def check():
    c, pages, bots, rep = _read(G / "catalog.json"), {}, {}, {"day": str(date.today()), "gone": [], "changed": [], "blocked": [], "not_allowed": 0, "review_links_gone": [], "ok": 0}
    for i in c["items"]:
        for n, s in enumerate(i["src"]):
            pages.setdefault(s["u"], []).append((i, n))
    links = {x["u"] for v in _read(G / "reviews.json").values() for x in v}
    for u in links:                                         # review pages: only "is it still there", nothing is read from them
        pages.setdefault(u, [])
    host = {}
    for u, users in pages.items():
        h = u.split("/")[2]
        if host.get(h, 0) >= 3:                             # three refusals: leave the site alone
            rep["blocked"].append(u)
            continue
        if not allowed(u, bots):
            rep["not_allowed"] += 1
            continue
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=40) as r:
                t = re.sub(r"<[^>]+>", " ", r.read(4_000_000).decode("utf-8", "replace")) if users else ""
        except urllib.error.HTTPError as e:
            (rep["review_links_gone"] if u in links and e.code in (404, 410) else rep["gone"] if e.code in (404, 410) else rep["blocked"]).append(u)
            host[h] = host.get(h, 0) + (e.code not in (404, 410))
            continue
        except Exception:  # noqa: BLE001
            rep["blocked"].append(u)
            host[h] = host.get(h, 0) + 1
            continue
        for i, n in users:
            miss = [k for k, x in i["f"].items() if x.get("s", 0) == n and not k.startswith("price") and _numbers(i, k) and not any(z in t or z.replace(".", ",") in t for z in _numbers(i, k))]
            if miss:
                rep["changed"].append({"id": i["id"], "fields": miss, "url": u})
            else:
                rep["ok"] += 1
        time.sleep(1.5)
    rep.update(known(c))
    _write(G / "update_report.json", rep)
    log([f"source check: {rep['ok']} ok, {len(rep['changed'])} to read again (numbers not found in the plain page), {len(rep['gone'])} gone, {len(rep['blocked'])} not reachable, {rep['not_allowed']} not opened (robots.txt or terms), {len(rep['review_links_gone'])} review links gone, {len(rep['conflicts'])} contradictions on file, {len(rep['old_prices'])} prices older than {OLD_PRICE} days. No value was changed."])
    print({k: v if isinstance(v, (int, str)) else len(v) for k, v in rep.items()})


def todo():
    from gear.validate import brands, plan, priced, ready
    items = [i for i in _read(G / "catalog.json")["items"] if i.get("status") != "quarantine"]
    st, why = brands(items), plan()["why"]
    print("no record:", ", ".join(f"{b} ({why.get(b, 'try')})" for b, x in st.items() if not x["n"]))
    for name, f in (("facts missing (current models)", ready), ("price missing (current models with facts)", priced)):
        n = {}
        for i in items:
            if not f(i) and not i.get("old") and (f is ready or ready(i)):
                n.setdefault(i["brand"], []).append(i["id"])
        print(f"\n{name}:")
        for b, v in sorted(n.items(), key=lambda z: -len(z[1])):
            print(f"  {b} {len(v)}: {' '.join(v[:12])}{' ...' if len(v) > 12 else ''}")


def test():
    with tempfile.TemporaryDirectory() as d:
        g = Path(d)
        c = _read(G / "catalog.json")
        _write(g / "catalog.json", c)
        good = json.loads(json.dumps(next(i for i in c["items"] if i["type"] == "speaker" and "sens" in i["f"])))
        new, jump, bad = ({**json.loads(json.dumps(good)), "id": n} for n in ("test-new", good["id"], "test-bad"))
        jump["f"]["sens"]["v"] = good["f"]["sens"]["v"] * 1.4 if good["f"]["sens"]["v"] < 70 else good["f"]["sens"]["v"] * .7
        bad["src"] = []
        ok, q = apply([new, jump, bad], g)
        ids = {i["id"]: i for i in _read(g / "catalog.json")["items"]}
        assert (ok, q) == (1, 2) and "test-new" in ids and "test-bad" not in ids and ids[good["id"]]["f"]["sens"]["v"] == good["f"]["sens"]["v"]
        restore(sorted(p.stem for p in (g / "versions").glob("*.json"))[0], g)
        assert [i["id"] for i in _read(g / "catalog.json")["items"]] == [i["id"] for i in c["items"]]
    r = urllib.robotparser.RobotFileParser()
    r.parse(["User-agent: *", "Disallow: /private/"])
    b = {"shop.example": r}
    assert allowed("https://shop.example/a", b) and not allowed("https://shop.example/private/a", b) and not allowed("https://shop.example/catalogsearch/result/?q=x", b) and not allowed("https://www.rel.net/a", b)
    k = known({"items": [{"id": "x", "src": [{"d": "2026-01-01"}], "f": {"price": {"v": 1}, "sens": {"v": 86, "alt": [{"v": 88}]}}}]}, date(2026, 12, 29))
    assert k == {"conflicts": ["x.sens"], "old_prices": ["x.price"]}
    print("OK update test: one bad and one suspicious record isolated, a good one added, previous version restored")


if __name__ == "__main__":
    a = sys.argv[1:] or ["test"]
    {"check": check, "test": test, "todo": todo, "apply": lambda: apply(_read(Path(a[1]))), "restore": lambda: restore(a[1])}[a[0]]()
