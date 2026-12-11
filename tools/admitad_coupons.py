"""Auto-refresh AliExpress promo codes from the Admitad coupons export (Ash 11.12.2026).

Reads the export link (secret ADMITAD_COUPONS_URL, from Admitad > Coupons and promo codes > Export > Get the link, CSV),
keeps AliExpress codes that are active now and valid for our markets (he=IL, es=ES, en=US, or worldwide),
and writes them to config/coupons.json under "admitad". The site page and the daily Telegram post show them.
"""
import csv, io, json, os, re, sys, urllib.request
from datetime import date, datetime
from pathlib import Path

CFG = Path(__file__).resolve().parent.parent / "config" / "coupons.json"
MARKET = {"he": {"il", "israel", "ישראל"}, "es": {"es", "spain", "españa", "espana"}, "en": {"us", "united states", "usa"}}
WORLD = {"all", "worldwide", "ww", "world", "global", "все", ""}
MAX_PER_LANG = 12


def pick(row: dict, *keys):
    for k in row:
        lk = (k or "").strip().lower()
        if any(x in lk for x in keys):
            v = (row[k] or "").strip()
            if v:
                return v
    return ""


def parse_date(s: str):
    s = s.strip()
    for cand in (s[:10], s[:19]):
        for f in ("%Y-%m-%d", "%d.%m.%Y", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
            try:
                return datetime.strptime(cand, f).date()
            except ValueError:
                continue
    return None


MONEY = r"(?:[A-Z]{2,3}\s?)?[$€£₪]\s?(\d+(?:[.,]\d+)?)|(\d+(?:[.,]\d+)?)\s?(?:USD|EUR|€|\$|₪)"


def off_min(text: str):
    nums = [float((a or b).replace(",", ".")) for a, b in re.findall(MONEY, text)]
    if len(nums) >= 2 and re.search(r"(over|above|min|más de|mínimas de|desde|from|on orders)", text, re.I):
        return nums[0], nums[1]
    return None, None


def regions_of(row: dict) -> set:
    r = pick(row, "region", "geo", "countr")
    return {x.strip().lower() for x in re.split(r"[,;|/]", r)} if r else {""}


def main():
    url = os.environ.get("ADMITAD_COUPONS_URL")
    if not url:
        sys.exit("ADMITAD_COUPONS_URL secret is missing")
    raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
    text = raw.decode("utf-8-sig", errors="replace")
    dialect = csv.Sniffer().sniff(text[:5000], delimiters=";,\t")
    rows = list(csv.DictReader(io.StringIO(text), dialect=dialect))
    print("columns:", list(rows[0].keys()) if rows else "none", "| rows:", len(rows))
    today = date.today()
    out = {k: [] for k in MARKET}
    for row in rows:
        blob = " ".join(str(v) for v in row.values())
        if "aliexpress" not in blob.lower():
            continue
        code = pick(row, "promocode", "promo_code", "code")
        if not code or not re.fullmatch(r"[A-Z0-9]{4,20}", code) or not re.search(r"\d", code):
            continue
        start, end = parse_date(pick(row, "date_start", "start", "begin")), parse_date(pick(row, "date_end", "end", "expir"))
        if (start and start > today) or (end and end < today):
            continue
        title = pick(row, "name", "title", "description")
        o, m = off_min(title + " " + pick(row, "discount", "description"))
        regs = regions_of(row)
        for lang, names in MARKET.items():
            tagged = re.match(r"^\s*(" + "|".join(n for n in names if len(n) == 2) + r")\b", title, re.I)
            # The export has no region column: a code counts for a market only if its title starts with that
            # country tag (IL/ES/US) or says worldwide. Untagged codes (e.g. OTCS = other countries) are skipped.
            world = re.search(r"\b(worldwide|global|all countries)\b", title, re.I)
            if (regs & names) or tagged or world:
                out[lang].append({"code": code, "title": title[:140], "off": o, "min": m,
                                  "until": end.isoformat() if end else "", "cur": "€" if "€" in title or "EUR" in title else "$",
                                  "link": pick(row, "goto", "link", "url")})
    for lang in out:
        seen, keep = set(), []
        for x in sorted(out[lang], key=lambda x: (x["until"] or "9999")):
            if x["code"] not in seen:
                seen.add(x["code"]); keep.append(x)
        out[lang] = keep[:MAX_PER_LANG]
        print(lang, len(out[lang]), [x["code"] for x in out[lang]])
    c = json.loads(CFG.read_text(encoding="utf-8"))
    c["admitad"] = {"checked": today.isoformat(), "by_lang": out}
    CFG.write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
