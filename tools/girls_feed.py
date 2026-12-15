"""One-off: pick teen-girl / women's clothing from ONE Admitad AliExpress bucket feed (commission > 0 only).

    python -m tools.girls_feed fetch <feed_id>   -> cache/girls_<feed_id>.json
    python -m tools.girls_feed build             -> out/choose-girls-feed.html (merges cache/girls_*.json)
Nothing is committed; the HTML is an Actions artifact for the owner's daughter to pick from.
"""
import html, json, re, sys
from pathlib import Path

from engine.core import stream_products
from engine.run import feed_sources

ROOT = Path(__file__).resolve().parent.parent
WHO = re.compile(r"\b(women|woman|women's|ladies|lady|girls?|teen|teens|y2k|streetwear|unisex)\b", re.I)
WEAR = re.compile(r"\b(dress|skirt|mini skirt|crop|cropped|hoodie|sweatshirt|sweater|cardigan|jeans|baggy|cargo|wide[- ]leg|pants|trousers|leggings|jumpsuit|bodysuit|corset|tracksuit|jacket|bomber|varsity|puffer|coat|trench|blazer|tee|t-?shirt|top|vest|set)\b", re.I)
NOT = re.compile(r"(\b(men|men's|man|boys?|baby|infant|toddler|kids?|children'?s?|doll|plush|toy|phone|case|cable|charger|connector|adapter|pin|wig|bag|handbag|jewelry|necklace|ring|earrings?|glasses|sunglasses|watch|shoes?|sneakers?|boots?|heels?|sandals?|slippers?|socks?|underwear|bra|panties|lingerie|costume|cosplay|hats?|caps?|beanie|gloves?|hair\w*|scarf|cup|mug|tea|figure|statue|anime|pajamas?|pyjamas?|kawaii|cartoon|cute|sweet|elderly|sunscreen|yoga|scale|soldier|sexy|see[- ]through|sheer|maternity|wedding|belly dance|dress up|passport|wallet)\b|1/\d|\bages?\b|\b\d+\s?-\s?\d+\s?(y|years?)\b)", re.I)


def keep(p):
    t = p.title
    return bool(p.commission and p.commission > 0 and p.image and 3 <= p.price_usd <= 80
                and WHO.search(t) and WEAR.search(t) and not NOT.search(t)
                and (p.rating is None or p.rating >= 4.5))


def fetch(feed_id):
    src = [u for s, u in feed_sources("en") if s == "aliexpress" and u.startswith("http")]
    url = re.sub(r"feed_id=\d+", f"feed_id={feed_id}", src[0])
    items = stream_products(url, "aliexpress", keep, None)
    items.sort(key=lambda p: (p.orders or 0), reverse=True)
    (ROOT / "cache").mkdir(exist_ok=True)
    out = [dict(pid=p.pid.split(":")[1], title=p.title, price=p.price_usd, old=p.old_price_usd,
                img=p.image, orders=p.orders, rating=p.rating, comm=round(p.commission * 100, 2)) for p in items[:400]]
    (ROOT / "cache" / f"girls_{feed_id}.json").write_text(json.dumps(out, ensure_ascii=False))
    print("saved", len(out))


def build():
    seen, items = set(), []
    for f in sorted((ROOT / "cache").glob("girls_*.json")):
        for x in json.loads(f.read_text()):
            if x["pid"] not in seen:
                seen.add(x["pid"]); items.append(x)
    items.sort(key=lambda x: (x["orders"] or 0), reverse=True)
    seen_t, ded = {}, []
    for x in items:
        k = " ".join(re.sub(r"[^a-z ]", "", x["title"].lower()).split()[:4])
        if seen_t.get(k, 0) < 2:
            seen_t[k] = seen_t.get(k, 0) + 1; ded.append(x)
    items = ded[:320]
    import base64, io, urllib.request
    from concurrent.futures import ThreadPoolExecutor
    from PIL import Image

    def thumb(x):
        for u in (x["img"],):
            try:
                raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
                im = Image.open(io.BytesIO(raw)).convert("RGB"); im.thumbnail((260, 260))
                b = io.BytesIO(); im.save(b, "JPEG", quality=70)
                return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
            except Exception as e:
                print("img fail", x["pid"], e)
        return None
    with ThreadPoolExecutor(16) as ex:
        for x, d in zip(items, ex.map(thumb, items)):
            x["data"] = d
    items = [x for x in items if x["data"]]
    cards = ""
    for n, x in enumerate(items, 1):
        old = f"<s>${x['old']:.2f}</s> " if x["old"] and x["old"] > x["price"] else ""
        cards += (f'<label class="c"><input type="checkbox" data-id="{x["pid"]}" data-n="{html.escape(x["title"][:70])}">'
                  f'<img loading="lazy" src="{x["data"]}" alt=""><div class="t">{html.escape(x["title"][:70])}</div>'
                  f'<div class="p">{old}<b>${x["price"]:.2f}</b></div><div class="s">#{n} · עמלה {x["comm"]}%</div></label>\n')
    page = f'''<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>בחירת בגדים מהפיד</title>
<style>body{{font-family:system-ui,Arial;margin:0;background:#faf7f5}}h1{{margin:12px;font-size:20px}}.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:10px;padding:10px 10px 90px}}.c{{background:#fff;border-radius:10px;padding:8px;display:block;position:relative;box-shadow:0 1px 4px #0002;cursor:pointer}}.c img{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:8px}}.c input{{position:absolute;top:12px;right:12px;width:24px;height:24px}}.c:has(input:checked){{outline:3px solid #e91e63}}.t{{font-size:12px;margin:6px 0;direction:ltr;text-align:left}}.p{{font-size:14px}}.s{{font-size:11px;color:#888}}.bar{{position:fixed;bottom:0;left:0;right:0;background:#fff;padding:10px;box-shadow:0 -2px 8px #0003;display:flex;gap:10px;align-items:center}}button{{font-size:16px;padding:10px 16px;border:0;border-radius:8px;background:#e91e63;color:#fff}}</style>
<h1>בגדי נערות/נשים מהפיד של אדמיטד ({len(items)} פריטים, עמלה גדולה מ-0) – סמני וי</h1><div class="g">
{cards}</div><div class="bar"><span id="n">0 נבחרו</span><button onclick="cp()">העתק את הבחירה</button></div>
<script>const q=()=>[...document.querySelectorAll('input:checked')];document.addEventListener('change',()=>n.textContent=q().length+' נבחרו');
function cp(){{const t=q().map(i=>i.dataset.id+' | '+i.dataset.n).join('\\n');navigator.clipboard.writeText(t).then(()=>alert('הועתק, שלחי לאבא'),()=>prompt('העתיקי:',t))}}</script></html>'''
    (ROOT / "out").mkdir(exist_ok=True)
    (ROOT / "out" / "choose-girls-feed.html").write_text(page)
    print("built", len(items))


def from_xml():
    d = json.load(open(ROOT / "tools" / "girls_xml_picks.json"))
    for f in (ROOT / "cache").glob("girls_*.json"):
        f.unlink()
    (ROOT / "cache").mkdir(exist_ok=True)
    out = [dict(pid=x["pid"], title=x["t"], price=x["p"], old=x.get("o"), img=x["i"], orders=0, rating=None, comm=x["m"]) for x in d]
    (ROOT / "cache" / "girls_xml.json").write_text(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1] == "xml":
        from_xml(); build()
    elif sys.argv[1] == "fetch":
        fetch(sys.argv[2])
    else:
        build()
