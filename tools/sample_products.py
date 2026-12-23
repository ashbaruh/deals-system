"""Print random live products with what our site says, to compare with the product page on AliExpress (CHECKS.md, check 1).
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
rows = list(pool.values())
top = random.sample(sorted(rows, key=lambda d: -d["discount"])[:80], min(n // 2, len(rows)))   # half from the biggest discounts
rest = random.sample([d for d in rows if d not in top], n - len(top))
for d in top + rest:
    i = d["pid"].split(":")[1]
    print(f"https://he.aliexpress.com/item/{i}.html | ${d['price_usd']} | was ${d['median_30d']} | -{round(d['discount'] * 100)}% | {d['niche']} | {d['title'][:50]}")
