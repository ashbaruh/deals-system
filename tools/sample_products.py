"""Print live products with what our site says, to compare with the product page on AliExpress (CHECKS.md, check 1).
python3 -m tools.sample_products [count]"""
import json
import random
import sys

n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
pool = {}
for lang in ("he", "es", "en"):
    for d in json.load(open(f"data/deals_{lang}.json", encoding="utf-8")):
        if not d.get("expired") and d["store"] == "aliexpress":
            pool[d["pid"]] = d
rows = [d for d in pool.values() if d.get("discount", 0) >= 0.15]
hot = set()                                             # "hottest right now": the 12 first deals of each language (24.12)
for lang in ("he", "es", "en"):
    ds = [d for d in rows if d["pid"] in {x["pid"] for x in json.load(open(f"data/deals_{lang}.json", encoding="utf-8")) if not x.get("expired")}]
    hot |= {d["pid"] for d in sorted(ds, key=lambda d: -d["heat"])[:12]}
top = random.sample([d for d in rows if d["pid"] in hot], min(n - n // 5, len(hot)))
rest = random.sample([d for d in rows if d["pid"] not in hot], n - len(top))
for d in top + rest:
    i = d["pid"].split(":")[1]
    print(f"https://he.aliexpress.com/item/{i}.html | ${d['price_usd']} | was ${d['median_30d']} | -{round(d['discount'] * 100)}% | {d['niche']} | {d['title'][:50]}")
