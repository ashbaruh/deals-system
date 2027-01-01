"""Deal engine core: feed loading, price history, filtering and heat score.

Standard library only, so it runs on a bare GitHub Actions runner.
"""
from __future__ import annotations

import csv
import io
import itertools
import json
import math
import sqlite3
import statistics
import urllib.request
from dataclasses import dataclass, field, asdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"
DATA = ROOT / "data"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


SETTINGS = load_json(CONFIG / "settings.json")


def site_floor() -> int:
    """Live deals per category. "site_per_niche_from" = [date, n]: from that date the target is n (3.1.2027: the space
    Christmas items free up after the holiday goes to the regular categories)."""
    start, n = SETTINGS.get("site_per_niche_from", ["9999", 0])
    return n if date.today().isoformat() >= start else SETTINGS.get("site_per_niche", 12)

def out_of_season(niche: str) -> bool:
    """settings "season_end": {"christmas": "2027-01-02"}. After that date nothing new is picked or posted from the category, its
    deals sink to the bottom and are the first to make room. (24.12: 55% of the site was Christmas and nothing ended it.)"""
    end = SETTINGS.get("season_end", {}).get(niche)
    return bool(end) and date.today().isoformat() > end


import os as _os
if _os.environ.get("SEED") == "1":
    # One-time manual fill: allow the shop's old price as reference (strict heat
    # threshold still applies) and post more per run.
    SETTINGS.update(bootstrap_post=True, max_posts_per_run=20, per_niche_max=3)
if _os.environ.get("FEED_DELTA_HOURS", "").isdigit() and int(_os.environ["FEED_DELTA_HOURS"]) > 0:
    SETTINGS["feed_delta_hours"] = int(_os.environ["FEED_DELTA_HOURS"])
if _os.environ.get("PREVIEW") == "1":
    SETTINGS["preview_only"] = True
LANGS = load_json(CONFIG / "languages.json")
try:                                   # daily shekel rate saved by engine/fx.py; languages.json holds the fallback
    LANGS["he"]["currency_rate_from_usd"] = float(load_json(DATA / "fx.json")["ILS"])
    LANGS["es"]["currency_rate_from_usd"] = float(load_json(DATA / "fx.json")["EUR"])
except (OSError, KeyError, ValueError):
    pass


@dataclass
class Product:
    pid: str
    store: str
    title: str
    price_usd: float
    old_price_usd: float | None
    url: str               # affiliate link (from the feed / deeplink API)
    image: str
    rating: float | None = None
    orders: int | None = None
    category: str = ""
    niche: str = ""
    ships_to: list[str] = field(default_factory=list)
    title_local: str = ""
    commission: float | None = None
    why: str = ""


@dataclass
class Deal:
    product: Product
    lang: str
    median_30d: float
    discount: float
    heat: float
    history: list[tuple[str, float]]

    def to_dict(self) -> dict:
        d = asdict(self.product)
        d.update(lang=self.lang, median_30d=round(self.median_30d, 2),
                 discount=round(self.discount, 4), heat=round(self.heat, 1),
                 history=self.history)
        return d


# ---------------------------------------------------------------- feeds ----
# Admitad CSV feeds use these column names; aliases cover other networks.
COLS = {
    "pid": ["id", "product_id", "offer_id"],
    "title": ["name", "title", "product_title"],
    "price": ["price", "sale_price", "target_sale_price"],
    "old_price": ["oldprice", "old_price", "original_price", "target_original_price"],
    "url": ["url", "promotion_link", "link", "affiliate_link"],
    "image": ["picture", "image", "product_main_image_url", "image_link"],
    "rating": ["rating", "evaluate_rate", "product_rating"],
    "orders": ["orders", "lastest_volume", "sales", "volume"],
    "category": ["category", "categoryId", "first_level_category_name"],
    "ships_to": ["ships_to", "ship_to_countries"],
}


def _pick(row: dict, key: str):
    for name in COLS[key]:
        if name in row and str(row[name]).strip() != "":
            return str(row[name]).strip()
    return None


def _num(v):
    if v is None:
        return None
    v = v.replace("%", "").replace(",", "").strip()
    try:
        return float(v)
    except ValueError:
        return None


def read_feed_text(source: str, deadline_s: int = 1800) -> str:
    """source = local path or http(s) URL. Streams in chunks with an overall deadline.
    The Admitad feed server sends no length and closes the connection abruptly at the end,
    so an error after a complete last line is a normal end. It does not support resuming,
    so a short or mid-line cut is retried from scratch by the caller."""
    import time
    if not source.startswith("http"):
        return Path(source).read_text(encoding="utf-8")
    start, buf, last = time.monotonic(), bytearray(), 0
    try:
        with urllib.request.urlopen(urllib.request.Request(source, headers={"User-Agent": "deals-bot/1.0"}),
                                    timeout=90) as r:
            print(f"[feed] length={r.headers.get('Content-Length')} type={r.headers.get('Content-Type')}", flush=True)
            while True:
                if time.monotonic() - start > deadline_s:
                    raise TimeoutError(f"feed download exceeded {deadline_s}s")
                block = r.read(1 << 20)
                if not block:
                    break
                buf += block
                if len(buf) // (100 << 20) != last // (100 << 20):
                    print(f"[feed] {len(buf) / 1e6:.0f} MB after {time.monotonic() - start:.0f}s", flush=True)
                last = len(buf)
    except TimeoutError:
        raise
    except Exception as e:                      # abrupt close: fine if we ended on a full line
        print(f"[feed] stream ended with {e.__class__.__name__} at {len(buf) / 1e6:.0f} MB", flush=True)
    if not buf.endswith(b"\n"):
        cut = buf.rfind(b"\n")                 # drop a partial last line
        buf = buf[:cut + 1] if cut > 0 else bytearray()
        print("[feed] last line was partial; trimmed", flush=True)
    if len(buf) < 200_000_000:
        raise IOError(f"feed too small: {len(buf) / 1e6:.0f} MB")
    print(f"[feed] downloaded {len(buf) / 1e6:.1f} MB in {time.monotonic() - start:.0f}s", flush=True)
    return bytes(buf).decode("utf-8", errors="replace")


def _merge_param(row: dict) -> None:
    """Admitad puts extra attributes in 'param' (e.g. 'rating:4.8|orders:1200').
    Copy any rating/orders values found there into the row."""
    raw = row.get("param") or ""
    pairs = []
    for seg in raw.split(";"):                 # Admitad format: key|value|;key|value|;
        bits = seg.split("|")
        if len(bits) >= 2 and ":" not in bits[0] and "=" not in bits[0]:
            pairs.append((bits[0], "|", bits[1]))
        else:
            for part in bits:
                k, sep, v = part.partition(":")
                if not sep:
                    k, sep, v = part.partition("=")
                pairs.append((k, sep, v))
    for k, sep, v in pairs:
        k = k.strip().lower()
        if not sep or not v.strip():
            continue
        if any(x in k for x in ("rating", "evaluat", "score")) and "rating" not in row:
            row["rating"] = v.strip()
        elif k == "commissionrate" or "commission" in k:
            row["_commission"] = v.strip().strip("|")
        elif any(x in k for x in ("order", "sold", "sales", "volume")) and "orders" not in row:
            row["orders"] = v.strip()


def _row_to_product(row: dict, store: str) -> Product | None:
    _merge_param(row)
    pid, title, price = _pick(row, "pid"), _pick(row, "title"), _num(_pick(row, "price"))
    url, image = _pick(row, "url"), _pick(row, "image")
    if not (pid and title and price and url):
        return None
    rating = _num(_pick(row, "rating"))
    if rating is not None and rating > 5:      # some feeds give 0-100 %
        rating = round(rating / 20, 2)
    orders = _num(_pick(row, "orders"))
    ships = _pick(row, "ships_to")
    if store == "joom":                       # Joom ES feed: prices in EUR, Spain only
        rate = LANGS["es"]["currency_rate_from_usd"]
        price = round(price / rate, 2)
        return Product(pid=f"joom:{pid}", store="joom", title=title, price_usd=price,
                       old_price_usd=None, url=url, image=image or "",
                       category=_pick(row, "category") or "", ships_to=["ES"])
    if store == "chicme":                     # ChicMe feed: prices in EUR; checkout has no Israel (checked 1.12)
        rate = LANGS["es"]["currency_rate_from_usd"]
        price = round(price / rate, 2)
        return Product(pid=f"chicme:{pid}", store="chicme", title=title, price_usd=price,
                       old_price_usd=None, url=url, image=image or "",
                       category=_pick(row, "category") or "", ships_to=["ES", "US"])
    return Product(
        pid=f"{store}:{pid}", store=store, title=title, price_usd=price,
        old_price_usd=_num(_pick(row, "old_price")), url=url, image=image or "",
        rating=rating, orders=int(orders) if orders is not None else None,
        category=_pick(row, "category") or "",
        commission=None if _num(row.get("_commission")) is None else _num(row.get("_commission")) / 100,
        ships_to=[c.strip().upper() for c in ships.split("|")] if ships else [],
    )


def parse_feed(text: str, store: str) -> list[Product]:
    return stream_products(io.StringIO(text), store, lambda p: True)


def _lines(source, deadline_s: int = 3300):
    """Yield the feed line by line straight from the network (the feed is ~2 GB, far
    too big to hold in memory). The server ends with an abrupt close: that is the end."""
    import time
    if hasattr(source, "read"):
        yield from source
        return
    if not source.startswith("http"):
        with open(source, encoding="utf-8", errors="replace", newline="") as f:
            yield from f
        return
    start, n, mb = time.monotonic(), 0, 0
    r = urllib.request.urlopen(urllib.request.Request(
        source, headers={"User-Agent": "deals-bot/1.0", "Accept-Encoding": "gzip"}), timeout=90)
    raw = r
    enc = (r.headers.get("Content-Encoding") or "").lower()
    print(f"[feed] content-encoding={enc or 'none'} type={r.headers.get('Content-Type')}", flush=True)
    if "gzip" in enc or source.endswith(".gz"):
        import gzip
        raw = gzip.GzipFile(fileobj=r)          # ~5-10x less to transfer
    text = io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline="")
    try:
        for line in text:
            n += len(line)
            if n // 100_000_000 != mb:
                mb = n // 100_000_000
                print(f"[feed] {n / 1e6:.0f} MB after {time.monotonic() - start:.0f}s", flush=True)
                if time.monotonic() - start > deadline_s:
                    print("[feed] time limit reached; using what arrived", flush=True)
                    break
            yield line
    except Exception as e:
        print(f"[feed] stream ended with {e.__class__.__name__} at {n / 1e6:.0f} MB", flush=True)
    finally:
        r.close()
    print(f"[feed] streamed {n / 1e6:.0f} MB in {time.monotonic() - start:.0f}s", flush=True)


def stream_products(source, store: str, keep, stats: dict | None = None) -> list[Product]:
    """Parse the CSV feed row by row and keep only products for which keep(p) is true."""
    it = _lines(source)
    first = next(it, "")
    delim = ";" if first.count(";") > first.count(",") else ","
    reader = csv.DictReader(itertools.chain([first], it), delimiter=delim)
    print(f"[feed:{store}] columns: {reader.fieldnames}", flush=True)
    out, total, shown = [], 0, 0
    try:
        for row in reader:
            if shown < 2 and row.get("param"):
                print(f"[feed:{store}] param sample: {row['param'][:200]}", flush=True)
                shown += 1
            p = _row_to_product(row, store)
            if not p:
                continue
            total += 1
            if stats is not None:
                stats.setdefault("categories", {})
                stats["categories"][p.category] = stats["categories"].get(p.category, 0) + 1
            if keep(p):
                out.append(p)
    except csv.Error as e:                      # a cut last line
        print(f"[feed:{store}] csv stopped: {e}", flush=True)
    print(f"[feed:{store}] {total} products read, {len(out)} kept", flush=True)
    if total < (1_000 if "last_import" in str(source) else 100_000) and not hasattr(source, "read") and str(source).startswith("http"):
        raise IOError(f"feed too short: only {total} products")
    if stats is not None:
        stats["total"], stats["kept"] = total, len(out)
    return out


_NICHE_RE: dict[str, list] = {}
import re as _re
_EXCL_RE = _re.compile(r"\b(" + "|".join(_re.escape(k) for k in SETTINGS.get("exclude_keywords", ["~none~"])) + r")\b", _re.I)


# Seller test / top-up listings, never a product (seen 22.12: "test link, please don't place the orders" at -74%), counterfeits, and devices sold on medical claims
_BAD_LISTING_RE = _re.compile(r"\btest\s*link\b|don.?t\s+(?:place|buy|order)|do\s+not\s+(?:place|buy|order)|(?:price|postage|freight|shipping)\s+(?:difference|make.?up)|dedicated\s+link|extra\s+(?:fee|shipping)"
                              r"|replica\s+with\s+logo|650\s?nm|semiconductor\s+laser|weight\s+loss|heart\s+health"
                              # 23.12: more medical devices, a reversed brand name, no-name "990 EVO" SSDs, titles that never say what the item is
                              r"|red\s+light\s+therapy|(?:infrared|led)\s+light\s+scalp|ultrasound\s+massage|\bPRF\s+extraction|\barmour\s+under\b"
                              r"|^(?!.*samsung).*\b9[6-9]0\s+(?:evo|pro)\b|\bhot\s+selling\s+product\b|\btop\s+selling\s+for\s+men\b"
                              # 24.12: smartwatches sold as medical monitors, prescription lenses, muscle stimulators; power-tool brands from no-name shops
                              r"|blood\s+(?:pressure|lipid|glucose|sugar)|uric\s+acid|\bECG\b|nursing.?grade|\bmyopi[ac]\b|myodisc|presbyopi|muscle\s+stimulat|electro.?stimul|electric\s+pulse\s+massag|\bTENS\b|hearing\s+aid"
                              r"|^\W*(?:dewalt|milwaukee|makita)\b"
                              r"|floor\s+mats(?:(?!\bfor\b).)*\bfor\s+20\d\d\s*-\s*20\d\d\s*$|salon\s+sign\s+light"
                              # 25.12: trunk covers and partitions: the feed price was a quarter to a sixth of the shop's (8 of 8 checked), plus ~$118 shipping
                              r"|cargo\s+cover|\btonneau\b|parcel\s+(?:shelf|rack)|trunk\s+(?:cargo|curtain|shade|security)|rear\s+rack\s+partition"
                              # 25.12: urns and ash jewellery went out as a "hot deal" in the channels
                              r"|cremation|\bashes\b|\bfuneral\b|\bcoffin\b|\bcasket\b"
                              # 25.12: fashion brand names from no-name shops, also written backwards ("Dept Gallery")
                              r"|\bdept\.?\s+gallery\b|\bgallery\s+dept\b|\bessentials\s+fear\s+of\s+god\b|\bfear\s+of\s+god\b|\boff.white\s+(?:brand|logo)\b|\bchrome\s+hearts\b|\b(?:sp5der|hellstar|corteiz|trapstar)\b", _re.I)

_BRAND_RE = None
_ACCESSORY_RE = None


def _is_brand(title: str) -> bool:
    """Genuine product of a known Chinese brand (official stores): the brand name leads the
    title. "Case for Xiaomi 14" / "Cable compatible with Anker" are accessories, not the brand."""
    import re
    global _BRAND_RE, _ACCESSORY_RE
    if _BRAND_RE is None:
        ci = "|".join(re.escape(b) for b in SETTINGS.get("brands", []))
        cs = "|".join(re.escape(b) for b in SETTINGS.get("brands_case_sensitive", []))
        _BRAND_RE = re.compile(r"^(?:\W*\S+\s+){0,3}?(?P<b>(?i:" + ci + r")" + (r"|" + cs if cs else "") + r")\b")
        _ACCESSORY_RE = re.compile(r"\b(compatible|fits?|replacement|case|cover|film|protector|"
                                   r"strap|wristband|skin|sticker|shell|housing|spare|parts?)\b", re.I)
    if not SETTINGS.get("brands"):
        return False
    m = _BRAND_RE.search(title)
    if not m or re.search(r"\b(for|suitable|compatible|fits?|new for)\b", title[:m.start("b")], re.I):
        return False
    if re.search(r"\b(sexy|lingerie|wig|crown|tiara|wedding|bridal|jewelry|necklace|earrings?|bracelet|"
                 r"pendant|knife|knives|(?<!fascia )(?<!massage )(?<!glue )(?<!heat )gun|tactical|dildo|vibrator|t-shirt|tee)\b", title, re.I):
        return False
    # Projectors (Ash 11.12): only Global versions — CN units lack official Netflix and Israeli warranty.
    if m.group("b").lower() in {b.lower() for b in SETTINGS.get("global_only_brands", [])}:
        if re.search(r"\b(CN|China|Chinese)\s*(version|ver\.?|rom)\b", title, re.I) or not re.search(r"\bglobal\b", title, re.I):
            return False
    return not _ACCESSORY_RE.search(title[:m.end() + 60])


_FAV_RE = None


def is_fav_brand(p) -> bool:
    import re
    global _FAV_RE
    if p.niche != "brands" or not SETTINGS.get("fav_brands"):
        return False
    if _FAV_RE is None:
        _FAV_RE = re.compile(r"^(?:\W*\S+\s+){0,3}?(?i:" + "|".join(re.escape(b) for b in SETTINGS["fav_brands"]) + r")\b")
    return bool(_FAV_RE.search(p.title))


# Stores whose feed has no reference ("old") price: we build our own price history for them.
HIST_STORES = ("joom", "chicme")

_JOOM_BRAND_RE = None


def _chicme_niche(p: Product) -> str:
    """ChicMe (women's fashion) feed categories are plain names ("Maxi Dresses", "Slippers")."""
    cat = p.category.lower()
    if any(x in cat for x in SETTINGS.get("chicme_exclude_categories", [])):
        return ""
    if _EXCL_RE.search(p.title):
        return ""
    if any(x in cat for x in SETTINGS.get("chicme_shoe_categories", [])):
        return "shoes"
    return "fashion"


def _joom_niche(p: Product) -> str:
    """Joom categories are Spanish paths ("Joom/Moda femenina/Ropa/..."): map by path fragment."""
    cat = p.category
    if any(x in cat for x in SETTINGS.get("joom_exclude_paths", [])):
        return ""
    if _EXCL_RE.search(p.title):
        return ""
    global _JOOM_BRAND_RE
    if _JOOM_BRAND_RE is None:
        import re
        _JOOM_BRAND_RE = re.compile(r"\b(" + "|".join(re.escape(w) for w in
                                    SETTINGS.get("joom_exclude_title_words", ["~none~"])) + r")\b", re.I)
    if _JOOM_BRAND_RE.search(p.title):        # Western brand names: authenticity can't be verified
        return ""
    for frag, niche in SETTINGS.get("joom_niche_paths", []):
        if frag in cat:
            return niche
    return ""


# Gaming stands/chargers that only mention a headset holder are not audio gear.
_NOT_AUDIO_RE = _re.compile(r"wall mount|charging station|storage bracket|\brf\s+\d+\s*mhz", _re.I)

# The shop's category puts these in the wrong niche: (title, niches it lands in, right niche). Found 23.12.
_REFILE = [
    (_re.compile(r"^(?!.*\b(?:charger|charging|battery\s+for|power\s+bank)\b).*\bsmart\s?watch", _re.I), ("audio", "power"), "watch"),
    (_re.compile(r"\bracing\s+wheel\b|\bsim\s+racing\b", _re.I), ("kids",), "tech"),
    (_re.compile(r"\breptile|\baquarium", _re.I), ("appliances", "home"), "pets"),
    (_re.compile(r"\bkayak|\bcanoe", _re.I), ("car",), "sports"),
    (_re.compile(r"\bsmart\s+glasses|\bAI\b.*\bglasses", _re.I), ("audio",), "tech"),
    (_re.compile(r"\bskin\s+(?:care|beaut)", _re.I), ("appliances",), "nails"),
]


def refile(title: str, niche: str) -> str:
    for rx, wrong, right in _REFILE:
        if niche in wrong and rx.search(title):
            return right
    return niche


def assign_niche(p: Product, lang: str) -> str:
    return refile(p.title, _assign_niche(p, lang))


def _assign_niche(p: Product, lang: str) -> str:
    """A product belongs to a niche when its AliExpress category is one of the niche's
    categories (exact name) and, for niches with keywords, its title also matches one.
    Niches are checked in config order (specific ones like coffee/audio first)."""
    import re
    if lang not in _NICHE_RE:
        rules = []
        for key, n in LANGS[lang]["niches"].items():
            # a niche may list extra rules ("also"): items from other categories that match given keywords
            for r in [n] + n.get("also", []):
                if r.get("categories_exact") or r.get("any_category"):
                    rules.append((key, set(r["categories_exact"]) if r.get("categories_exact") else None,
                                  re.compile(r"\b(" + "|".join(re.escape(k) for k in r["keywords"]) + r")s?\b", re.I)
                                  if r.get("keywords") else None, bool(n.get("take_brands"))))
        _NICHE_RE[lang] = rules
    if _BAD_LISTING_RE.search(p.title):
        return ""
    if p.store == "joom":
        return _joom_niche(p)
    if p.store == "chicme":
        return _chicme_niche(p)
    if _is_brand(p.title):          # genuine brand item: the junk filter below targets no-name listings
        # ...unless a niche asks for brand items too (chargers, dash cams: mostly Ugreen/Baseus/70mai)
        for key, cats, rx, tb in _NICHE_RE[lang]:
            if tb and (cats is None or p.category in cats) and (rx is None or rx.search(p.title)):
                return key
        return "brands"
    if _EXCL_RE.search(p.title):
        return ""
    for key, cats, rx, _tb in _NICHE_RE[lang]:
        if key == "audio" and _NOT_AUDIO_RE.search(p.title):
            continue
        if (cats is None or p.category in cats) and (rx is None or rx.search(p.title)):
            return key
    return ""


# -------------------------------------------------------------- history ----
class History:
    def __init__(self, path: Path = DATA / "history.sqlite"):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS prices(pid TEXT, day TEXT, price REAL,
                PRIMARY KEY(pid, day));
            CREATE TABLE IF NOT EXISTS posted(pid TEXT, lang TEXT, day TEXT,
                PRIMARY KEY(pid, lang, day));
            CREATE TABLE IF NOT EXISTS clicks(niche TEXT, lang TEXT, n INTEGER,
                PRIMARY KEY(niche, lang));
        """)

    def record(self, products: list[Product], day: str):
        for st in HIST_STORES:
            own = [p for p in products if p.store == st]
            if not own:
                continue
            # No "old price" in these feeds: we build our own history. Storing every product every
            # day would bloat the database, so only price changes are stored (change points);
            # series() fills in the days between them.
            last = dict(self.db.execute(
                f"SELECT pid, price FROM prices WHERE pid LIKE '{st}:%' AND (pid, day) IN "
                f"(SELECT pid, MAX(day) FROM prices WHERE pid LIKE '{st}:%' GROUP BY pid)").fetchall())
            self.db.executemany("INSERT OR REPLACE INTO prices VALUES(?,?,?)",
                                [(p.pid, day, p.price_usd) for p in own
                                 if p.pid not in last or abs(last[p.pid] - p.price_usd) > 0.01 * last[p.pid]])
        self.db.executemany(
            "INSERT OR REPLACE INTO prices VALUES(?,?,?)",
            # Only discounted candidates: the full catalogue (millions of rows a day) would
            # bloat the cached database without ever being used.
            [(p.pid, day, p.price_usd) for p in products
             if p.store not in HIST_STORES and p.old_price_usd and p.price_usd <= p.old_price_usd * 0.75])
        self.db.commit()

    def series(self, pid: str, days: int, today: str) -> list[tuple[str, float]]:
        start = (date.fromisoformat(today) - timedelta(days=days)).isoformat()
        if pid.startswith(tuple(f"{x}:" for x in HIST_STORES)):   # change points -> one value per day
            pts = self.db.execute("SELECT day, price FROM prices WHERE pid=? AND day<=? ORDER BY day",
                                  (pid, today)).fetchall()
            if not pts:
                return []
            out, i, price = [], 0, pts[0][1]
            d, end = date.fromisoformat(max(pts[0][0], start)), date.fromisoformat(today)
            while i < len(pts) and pts[i][0] <= d.isoformat():
                price = pts[i][1]; i += 1
            while d <= end:
                ds = d.isoformat()
                while i < len(pts) and pts[i][0] <= ds:
                    price = pts[i][1]; i += 1
                out.append((ds, price))
                d += timedelta(days=1)
            return out
        cur = self.db.execute(
            "SELECT day, price FROM prices WHERE pid=? AND day>=? ORDER BY day",
            (pid, start))
        return [(d, p) for d, p in cur.fetchall()]

    def posted_recently(self, pid: str, lang: str, days: int, today: str) -> bool:
        start = (date.fromisoformat(today) - timedelta(days=days)).isoformat()
        return self.db.execute(
            "SELECT 1 FROM posted WHERE pid=? AND lang=? AND day>=?",
            (pid, lang, start)).fetchone() is not None

    def mark_posted(self, pid: str, lang: str, day: str):
        self.db.execute("INSERT OR IGNORE INTO posted VALUES(?,?,?)", (pid, lang, day))
        self.db.commit()

    def niche_trend(self, lang: str) -> dict[str, float]:
        rows = self.db.execute("SELECT niche, n FROM clicks WHERE lang=?", (lang,)).fetchall()
        if not rows:
            return {}
        top = max(n for _, n in rows) or 1
        return {k: n / top for k, n in rows}

    def prune(self, keep_days: int, today: str):
        cut = (date.fromisoformat(today) - timedelta(days=keep_days)).isoformat()
        self.db.execute("DELETE FROM prices WHERE day<?", (cut,))
        self.db.execute("DELETE FROM posted WHERE day<?", (cut,))
        self.db.commit()


# -------------------------------------------------------------- scoring ----
def _clip(x: float) -> float:
    return max(0.0, min(1.0, x))


def commission_rate(p: Product) -> float:
    if p.commission:
        return p.commission
    s = SETTINGS
    over = s.get("store_commission_override", {}).get(p.store, {})
    return over.get(p.niche, over.get("_default", s["commission_by_category"].get(p.niche, 0.04)))


REJECTS: dict = {}


def _rej(p: Product, why: str):
    """Count why products of a niche fail (printed per run): shows which filter starves a niche."""
    k = p.niche or "-"
    REJECTS.setdefault(k, {}); REJECTS[k][why] = REJECTS[k].get(why, 0) + 1
    return None


def too_low(store: str, price, old) -> bool:
    """A feed price at 32% or less of the shop's own list price. In the check of 1.1.2027 (23 hot deals opened on
    AliExpress) 7 of 9 such prices were wrong: a cheaper option, or about half of what the page asks."""
    return store == "aliexpress" and bool(old) and bool(price) and 1 - price / old >= SETTINGS.get("max_shop_discount", 1)


def evaluate(p: Product, lang: str, hist: History, today: str,
             trend: dict[str, float]) -> Deal | None:
    """Return a Deal if the product passes every hard filter, else None."""
    s = SETTINGS
    country = LANGS[lang]["country"]
    if p.ships_to and country not in p.ships_to:
        return _rej(p, "ships")
    if not p.niche:
        return _rej(p, "noniche")
    if p.price_usd > s.get(f"max_price_usd_{p.niche}", s.get("max_price_usd", 1e9)):
        return _rej(p, "maxprice")
    if p.price_usd < s.get("min_price_usd", 0):
        # Cheap items only as "dollar deals", and only from niches where a $1 item is useful.
        if not (s.get("dollar_min_price_usd", 1e9) <= p.price_usd <= s.get("dollar_max_price_usd", 0)
                and p.niche in s.get("dollar_from_niches", [])):
            return _rej(p, "cheap")
        p.niche = "dollar"
    if p.rating is not None and p.rating < s["min_rating"]:
        return _rej(p, "rating")
    if p.orders is not None and p.orders < s["min_orders"]:
        return _rej(p, "orders")
    if too_low(p.store, p.price_usd, p.old_price_usd):
        return _rej(p, "toolow")
    if hist.posted_recently(p.pid, lang, s["repost_block_days"], today):
        return _rej(p, "reposted")

    series = hist.series(p.pid, s["history_window_days"], today)
    past = [price for d, price in series if d < today]
    bootstrap = len(past) < s["bootstrap_min_history_days"]
    if bootstrap and not s.get("bootstrap_post", False):
        return _rej(p, "bootstrap")                       # first days: only collect real price history
    if bootstrap:
        # Not enough of our own history yet: fall back to the shop's old price,
        # but demand a higher heat score to compensate.
        if not p.old_price_usd or p.old_price_usd <= p.price_usd:
            return _rej(p, "boot_noold")
        ref = p.old_price_usd
        if 1 - p.price_usd / ref > s.get("bootstrap_max_discount", 1):   # shop's "old price" likely inflated
            return _rej(p, "boot_inflated")
    else:
        ref = statistics.median(past)
        # Never claim more than the shop itself: a 12-pack of nail polish went out as "was $472" while its page said $100 (22.12).
        if p.old_price_usd and p.price_usd < p.old_price_usd < ref:
            ref = p.old_price_usd

    discount = 1 - p.price_usd / ref
    fav = is_fav_brand(p)
    if discount < (s.get("min_discount_fav", s["min_discount"]) if fav else s["min_discount"]):
        return _rej(p, "discount")
    if discount >= (s.get("joom_max_discount", 0.6) if p.store in HIST_STORES else s["suspicious_drop"]):   # likely a pricing error
        return _rej(p, "suspicious")

    w = s["weights"]
    D = _clip((discount - 0.30) / 0.40)
    R = _clip(((p.rating or 4.7) - 4.7) / 0.3)
    O = _clip((math.log10(max(p.orders or 500, 1)) - math.log10(500)) / 2)
    C = _clip((commission_rate(p) - 0.023) / (0.09 - 0.023))
    T = trend.get(p.niche, 0.5)
    parts = [(w["discount"], D), (w["commission"], C), (w["trend"], T)]
    if p.niche != "dollar" and w.get("revenue"):
        # Expected commission per sale in $: a $30 home item at 6.9% earns ~4x a $20 earbud at 2.3%
        E = _clip(p.price_usd * commission_rate(p) / s.get("revenue_full_usd", 2.0))
        parts.append((w["revenue"], E))
    if p.rating is not None:
        parts.append((w["rating"], R))
    if p.orders is not None:
        parts.append((w["orders"], O))
    # Re-weight over the signals the feed actually provides, so a missing column
    # neither blocks every deal nor inflates scores.
    heat = 100 * sum(wt * v for wt, v in parts) / sum(wt for wt, _ in parts)

    threshold = s["heat_threshold_bootstrap"] if bootstrap else s["heat_threshold"]
    if p.store in HIST_STORES:
        # Discounts here are measured against our own 30-day history (no inflated "old price"),
        # so a real 35-50% drop scores lower than AliExpress's list-price discounts.
        threshold = s.get("heat_threshold_joom", threshold)
    if fav:
        # Ash's favourite audio/video brands (FiiO, Zidoo, Shanling...): real but smaller drops sell well
        threshold = min(threshold, s.get("heat_threshold_fav", threshold))
        heat = max(heat + 15, 60 + 20 * discount)   # and they get a place in the channels
    if heat < threshold:
        return _rej(p, "heat")
    return Deal(product=p, lang=lang, median_30d=ref, discount=discount,
                heat=heat, history=series)


AFFILIATE = _re.compile(r"^https://[^/]+/g/")


def missing_image(url: str) -> bool:
    """True only for a definite "not there" answer; a timeout or a block proves nothing."""
    import urllib.error
    try:
        urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"}), timeout=12).close()
    except urllib.error.HTTPError as e:
        return e.code in (404, 410)
    except Exception:  # noqa: BLE001
        return False
    return False


_POSTABLE: dict = {}


def postable(p: Product) -> bool:
    """Last look before a deal goes to Telegram, where a mistake stays (24.12.2026). A product that fails is skipped and
    the next one takes its place."""
    if p.pid not in _POSTABLE:
        _POSTABLE[p.pid] = bool(p.title.strip() and p.image.startswith("http") and AFFILIATE.search(p.url)
                                and (p.store != "aliexpress" or p.commission) and not missing_image(p.image))
        if not _POSTABLE[p.pid]:
            print(f"[telegram] skipped before posting: {p.pid} {p.title[:50]}", flush=True)
    return _POSTABLE[p.pid]


def active_keyword_events(today: str) -> list:
    """Events from settings that carry keywords and are running today (regexes compiled once)."""
    import re
    out = []
    for ev in SETTINGS.get("events", []):
        if not ev.get("keywords") or not (ev["start"] <= today <= ev["end"]):
            continue
        if "_rx" not in ev:
            ev["_rx"] = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in ev["keywords"]) + r")\b", re.I)
            ev["_ex"] = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in ev.get("exclude", [])) + r")\b", re.I) if ev.get("exclude") else None
        out.append(ev)
    return out


def spread_run(regular: list, audio: list, event: list, total: int) -> list:
    """One run's share: at most one audio and one event extra, the rest regular deals; unused places go to extras."""
    extras = audio[:1] + event[:1]
    kept = regular[:max(0, total - len(extras))] + extras
    kept += (audio[1:] + event[1:])[:max(0, total - len(kept))]
    return kept[:total]


def select_deals(products: list[Product], lang: str, hist: History, today: str,
                 posted_today: dict | None = None, live_on_site: dict | None = None):
    """Returns (to_post, site_only): Telegram gets a capped selection; the rest of the
    good deals fill the site up to site_per_niche live deals per category."""
    trend = hist.niche_trend(lang)
    deals = []
    for p in products:
        p.niche = assign_niche(p, lang)
        p.title_local = ""          # titles are per language; never carry one over
        p.why = ""
        if out_of_season(p.niche):
            continue
        d = evaluate(p, lang, hist, today, trend)
        if d:
            deals.append(d)
    # Ash's favourite brands (audio/video players, gaming gear) go first, then by heat
    deals.sort(key=lambda d: (is_fav_brand(d.product), d.heat), reverse=True)
    from collections import Counter
    print(f"[{lang}] products per niche: {dict(Counter(p.niche for p in products if p.niche))}", flush=True)
    print(f"[{lang}] passing deals per niche: {dict(Counter(d.product.niche for d in deals))}", flush=True)
    for k in ("pets", "tools", "power", "dashcam"):
        print(f"[{lang}] rejected {k}: {REJECTS.get(k, {})}", flush=True)
    REJECTS.clear()
    jd = [d for d in deals if d.product.store == "joom"]
    if any(p.store == "joom" for p in products):
        jh = hist.db.execute("SELECT COUNT(DISTINCT pid), MIN(day), COUNT(*) FROM prices WHERE pid LIKE 'joom:%'").fetchone()
        print(f"[{lang}] joom: history {jh[0]} products since {jh[1]} ({jh[2]} change points); "
              f"real price drops passing: {len(jd)}; top: "
              + "; ".join(f"{d.product.title[:40]} -{round(d.discount*100)}% {d.product.price_usd:.0f}$" for d in jd[:5]), flush=True)
    # at most 2 per niche per run, so a channel is never all earbuds
    picked, per_niche, seen = [], dict(posted_today or {}), set()   # caps count the whole day
    run_niches, run_cats = set(), set()
    for d in deals:
        if len(picked) >= SETTINGS["max_posts_per_run"]:      # checked first: a limit of 0 posts nothing
            break
        n = d.product.niche
        key = " ".join(d.product.title.lower().split()[:4])   # skip near-duplicates (same product line)
        if key in seen:
            continue
        cap = SETTINGS.get("per_niche_per_day", 3)
        if per_niche.get(n, 0) >= cap:
            continue
        # one per niche and one per leaf category in a run: never three near-identical blouses in a row
        if n in run_niches or d.product.category in run_cats:
            continue
        if not postable(d.product):
            continue
        per_niche[n] = per_niche.get(n, 0) + 1
        run_niches.add(n); run_cats.add(d.product.category)
        seen.add(key)
        picked.append(d)
    n_regular = len(picked)
    # Ash: good deals from his audio brands go to Telegram even past the daily caps
    if SETTINGS.get("_audio_extra_ok"):
        import re
        arx = re.compile(r"\b(?:" + "|".join(re.escape(b) for b in SETTINGS.get("audio_brands", [])) + r")\b", re.I)
        extra = SETTINGS.get("audio_extra_per_run", 3)
        for d in deals:
            if extra <= 0:
                break
            key = " ".join(d.product.title.lower().split()[:4])
            if key in seen or d.discount < SETTINGS.get("audio_extra_min_discount", 0.3) or not arx.search(d.product.title) or not postable(d.product):
                continue
            seen.add(key); picked.append(d); extra -= 1
            print(f"[{lang}] audio-brand extra post: {d.product.title[:60]}", flush=True)
    n_audio = len(picked) - n_regular
    # live keyword events (e.g. GTA 6 launch): a few extra Telegram posts per run + extra site slots
    ev_site = []
    for ev in active_keyword_events(today):
        rx, ex = ev["_rx"], ev["_ex"]
        extra = ev.get("extra_per_run", 0) if SETTINGS.get("_audio_extra_ok") else 0
        site_left = ev.get("site_extra", 40)
        for d in deals:
            t = d.product.title
            if d.discount < ev.get("min_discount", 0.3) or not rx.search(t) or (ex and ex.search(t)):
                continue
            key = " ".join(t.lower().split()[:4])
            if key in seen:
                continue
            if extra > 0 and postable(d.product):
                seen.add(key); picked.append(d); extra -= 1
                print(f"[{lang}] event {ev['key']} extra post: {t[:60]}", flush=True)
            elif site_left > 0:
                seen.add(key); ev_site.append(d); site_left -= 1
    # Spread the day's posts over the runs instead of sending all 10 at once (Ash 24.12): same daily total.
    total = SETTINGS.get("posts_per_run_total", {}).get(lang)
    if total and len(picked) > total:
        kept = spread_run(picked[:n_regular], picked[n_regular:n_regular + n_audio], picked[n_regular + n_audio:], total)
        left = {id(d) for d in kept}
        for d in picked:                      # not posted now: still allowed on the site and in the next run
            if id(d) not in left:
                seen.discard(" ".join(d.product.title.lower().split()[:4]))
        picked = kept
    # hard daily cap per channel (Ash 28.11: 10 a day), extras included
    if "_daily_left" in SETTINGS:
        picked = picked[:max(0, SETTINGS["_daily_left"])]
    chosen = {d.product.pid for d in picked}
    site, on_site = list(ev_site), dict(live_on_site or {})
    fav_extra = SETTINGS.get("site_fav_brands_extra", 60)   # favourites don't compete for the normal per-niche slots
    for d in picked:
        on_site[d.product.niche] = on_site.get(d.product.niche, 0) + 1
    for d in deals:
        n = d.product.niche
        key = " ".join(d.product.title.lower().split()[:4])
        fav = is_fav_brand(d.product)
        if fav and d.product.pid not in chosen and key not in seen and fav_extra > 0:
            fav_extra -= 1
            seen.add(key)
            site.append(d)
            continue
        if d.product.pid in chosen or key in seen or on_site.get(n, 0) >= SETTINGS.get(f"site_per_niche_{n}", site_floor()):
            continue
        seen.add(key)
        on_site[n] = on_site.get(n, 0) + 1
        site.append(d)
    return picked, site


def today_iso() -> str:
    return datetime.now(timezone.utc).date().isoformat()
