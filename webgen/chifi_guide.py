"""Anchor guide (Ash, 18.12.2026): 'AliExpress DACs & amplifiers by budget' in es/en.

Only products from audiophile_picks with a fresh comm_ok (COMMISSION RULE in CLAUDE.md) are shown; a pick that
loses comm_ok, is blocked or disappears from audiophile_picks drops out of the guide automatically.
Discount is not required (Ash, 18.12): the right product with commission beats a big % on a weak one.
Prices are the last hand-checked price (pick['checked']); the page says so and links to the live price.
"""
import html
import urllib.parse
from datetime import date

SLUG = "aliexpress-dac-amplifier-guide"

# (section, budget band, pick id, why-es, why-en). Claims stay generic: only what the product name / store states.
PICKS = [
    ("dac", 0, "1005004727685206",
     "DAC y amplificador USB de escritorio, con ruedas de volumen y graves. La forma más barata de mejorar el sonido del PC frente a la tarjeta integrada.",
     "Desktop USB DAC and headphone amp with volume and bass knobs. The cheapest step up from a PC's built-in audio."),
    ("dac", 0, "1005005438434497",
     "DAC de SMSL compacto y sin amplificador de auriculares: pensado para conectar al amplificador o a unos altavoces activos.",
     "Compact SMSL DAC without a headphone amp: made to feed an amplifier or powered speakers."),
    ("dac", 1, "1005010225390226",
     "Dongle USB DAC/amplificador de Cayin, tienda oficial. Para usar con el móvil o el portátil sin ocupar espacio en la mesa.",
     "Cayin USB DAC/amp dongle from the official store. For phone or laptop, no desk space needed."),
    ("dac", 1, "1005010652027558",
     "DAC y amplificador de HiBy con Bluetooth y USB, tienda oficial. Una sola caja para auriculares por cable desde el móvil o el PC.",
     "HiBy Bluetooth + USB DAC and headphone amp, official store. One box for wired headphones from phone or PC."),
    ("dac", 1, "1005012303471280",
     "DAC y amplificador de escritorio de Topping, la opción de entrada de la marca para auriculares y salida a altavoces.",
     "Topping's entry desktop DAC and headphone amp, for headphones and a line out to speakers."),
    ("dac", 2, "1005010016597390",
     "DAC y amplificador balanceado de Fosi, tienda oficial. Para auriculares con conexión balanceada.",
     "Fosi balanced DAC and headphone amp, official store. For headphones with a balanced cable."),
    ("dac", 2, "1005010524142461",
     "DAC de sobremesa Topping E50 II con chip AK4497S. Para quien ya tiene amplificador y quiere una fuente seria.",
     "Topping E50 II desktop DAC (AK4497S chip). For anyone who already has an amp and wants a serious source."),
    ("dac", 2, "1005009227635103",
     "DAC y amplificador todo en uno de Topping, tienda oficial: una sola caja para auriculares y altavoces activos.",
     "Topping all-in-one DAC and headphone amp, official store: one box for headphones and powered speakers."),
    ("amp", 0, "32908878529",
     "Mini amplificador estéreo de Nobsound. Para dar vida a unos altavoces pasivos pequeños con muy poco dinero.",
     "Nobsound mini stereo amp. Brings small passive speakers to life for very little money."),
    ("amp", 0, "1005006082895467",
     "Amplificador estéreo AIYIMA A07 MAX, de los más vendidos para altavoces pasivos de estantería.",
     "AIYIMA A07 MAX stereo amp, a best-seller for passive bookshelf speakers."),
    ("amp", 0, "1005005605031795",
     "Fosi V3 con chip TPA3255, tienda oficial. Mucha potencia para su tamaño y precio.",
     "Fosi V3 with the TPA3255 chip, official store. Plenty of power for its size and price."),
    ("amp", 1, "1005006345602998",
     "Amplificador de potencia balanceado Fosi ZA3, tienda oficial. Para usar detrás de un DAC o preamplificador.",
     "Fosi ZA3 balanced power amp, official store. Goes after a DAC or preamp."),
    ("amp", 1, "1005010292424889",
     "Amplificador Topping Mini 300, tienda oficial. Compacto, para altavoces de estantería en el escritorio o el salón.",
     "Topping Mini 300 amp, official store. Compact, for bookshelf speakers on a desk or in the living room."),
    ("amp", 1, "1005012782221350",
     "AIYIMA A20 mono con PFFB: uno por canal. Para quien quiere más control sobre altavoces exigentes.",
     "AIYIMA A20 mono amp with PFFB: one per channel. For more control over demanding speakers."),
]

STRIP = {"es": ("Guía: qué DAC o amplificador comprar en AliExpress según tu presupuesto", "Ver la guía"),
         "en": ("Guide: which DAC or amplifier to buy on AliExpress for your budget", "Read the guide")}

BANDS = {"es": ["Hasta 70 $", "70–150 $", "Más de 150 $"], "en": ["Under $70", "$70–150", "Over $150"]}

T = {
    "es": {"title": "Los mejores DAC y amplificadores de AliExpress por presupuesto (Chi-Fi)",
           "h1": "🎧 DAC y amplificadores de AliExpress: qué comprar según tu presupuesto",
           "meta": "Guía Chi-Fi: los DAC, amplificadores de auriculares y amplificadores para altavoces pasivos de AliExpress que merecen la pena, por presupuesto. Solo tiendas oficiales y autorizadas, precios comprobados a mano.",
           "lead": "En AliExpress hay miles de DAC y amplificadores, y muchos no valen la pena. Aquí solo hay modelos de marcas conocidas (Topping, Fosi, SMSL, HiBy, Cayin, AIYIMA) vendidos en su tienda oficial o autorizada, ordenados por presupuesto y por uso.",
           "dac": "DAC y amplificadores de auriculares", "amp": "Amplificadores para altavoces pasivos",
           "how_h": "💡 Cómo elegir en 30 segundos",
           "how": ["¿Auriculares por cable? Elige un DAC con amplificador de auriculares (primera sección).",
                   "¿Altavoces pasivos (sin enchufe)? Necesitas un amplificador (segunda sección). Si los alimentas desde el PC, añade un DAC.",
                   "¿Altavoces activos (con enchufe)? Basta con un DAC.",
                   "Compra en la tienda oficial o autorizada: es la mejor garantía de que el producto es original."],
           "note": "Precio comprobado el {d}; puede cambiar. Toca el producto para ver el precio actual.",
           "cta": "Ver precio actual", "disc": "Algunos enlaces son de afiliado: si compras, recibimos una pequeña comisión sin coste para ti.",
           "more": "Más ofertas de audio →"},
    "en": {"title": "Best AliExpress DACs & Amplifiers by Budget (Chi-Fi Guide)",
           "h1": "🎧 AliExpress DACs & amplifiers: what to buy for your budget",
           "meta": "Chi-Fi guide: the AliExpress DACs, headphone amps and amplifiers for passive speakers that are worth buying, by budget. Official and authorized stores only, prices checked by hand.",
           "lead": "AliExpress has thousands of DACs and amps, and many aren't worth it. This guide lists only known brands (Topping, Fosi, SMSL, HiBy, Cayin, AIYIMA) sold in their official or authorized store, sorted by budget and use.",
           "dac": "DACs and headphone amps", "amp": "Amplifiers for passive speakers",
           "how_h": "💡 How to choose in 30 seconds",
           "how": ["Wired headphones? Pick a DAC with a headphone amp (first section).",
                   "Passive speakers (no power cord)? You need an amplifier (second section). Playing from a PC? Add a DAC.",
                   "Powered speakers (with a power cord)? A DAC is enough.",
                   "Buy from the official or authorized store: the best guarantee the product is genuine."],
           "note": "Price checked {d}; it can change. Tap a product to see the current price.",
           "cta": "See current price", "disc": "Some links are affiliate links: if you buy, we earn a small commission at no cost to you.",
           "more": "More audio deals →"},
}


def _ok(settings: dict) -> dict:
    """id -> pick, only picks that may be shown (commission-checked, not blocked)."""
    bad = set(settings.get("audiophile_blocked_ids", []))
    bad_stores = set(settings.get("audiophile_blocked_stores", []))
    return {x["id"]: x for x in settings.get("audiophile_picks", [])
            if x.get("comm_ok") and x["id"] not in bad and x.get("store") not in bad_stores and x.get("img")}


def items(settings: dict) -> list:
    ok = _ok(settings)
    return [(sec, band, ok[pid], es, en) for sec, band, pid, es, en in PICKS if pid in ok]


def body(lang: str, settings: dict, money) -> str:
    esc = html.escape
    L = T[lang]
    its = items(settings)
    base = settings.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
    ck = max((x.get("checked", "") for _, _, x, _, _ in its), default="")
    d = f"{ck[8:10]}.{ck[5:7]}.{ck[:4]}" if ck else ""
    out = (f'<section class="hero" style="background:linear-gradient(135deg,#0d1b2a,#1b998b);color:#fff"><h1>{esc(L["h1"])}</h1>'
           f'<p style="color:inherit;opacity:.95">{esc(L["lead"])}</p></section>'
           f'<section style="margin:16px 0;padding:14px 18px;border-radius:14px;background:#eef8f6"><h2 style="margin-top:0">{esc(L["how_h"])}</h2>'
           f'<ul>{"".join(f"<li>{esc(t)}</li>" for t in L["how"])}</ul></section>')
    for sec in ("dac", "amp"):
        out += f'<h2>{esc(L[sec])}</h2>'
        for band in range(3):
            rows = [(x, es, en) for s, b, x, es, en in its if s == sec and b == band]
            if not rows:
                continue
            out += f'<h3>{esc(BANDS[lang][band])}</h3>'
            for x, es, en in rows:
                url = base + "?ulp=" + urllib.parse.quote("https://www.aliexpress.com/item/" + x["id"] + ".html", safe="") \
                    + f"&subid={lang}_guide_chifi"
                why = es if lang == "es" else en
                price = money(x["price_usd"], lang) if x.get("price_usd") else ""
                out += (f'<article class="deal-row"><a class="pic" rel="sponsored nofollow" target="_blank" href="{esc(url)}">'
                        f'<img src="{esc(x["img"])}" alt="{esc(x["name"])}" loading="lazy" referrerpolicy="no-referrer" width="150" height="150"></a>'
                        f'<div><a class="t" rel="sponsored nofollow" target="_blank" href="{esc(url)}">{esc(x["name"])}</a>'
                        f'<p style="margin:6px 0">{esc(why)}</p>'
                        f'<div class="row-foot"><span class="meta">{esc(x.get("store", ""))}</span>'
                        f'<span class="price">{price}</span>'
                        f'<a class="go-btn" rel="sponsored nofollow" target="_blank" href="{esc(url)}">{esc(L["cta"])}</a></div></div></article>')
    out += (f'<p style="opacity:.75;font-size:.9rem">{esc(L["note"].format(d=d))} {esc(L["disc"])}</p>'
            f'<p style="text-align:center;font-weight:700"><a href="/{lang}/niche/audio.html">{esc(L["more"])}</a></p>')
    return out


def schema(lang: str, settings: dict) -> dict:
    its = items(settings)
    return {"@context": "https://schema.org", "@type": "Article", "headline": T[lang]["h1"], "description": T[lang]["meta"],
            "datePublished": "2026-12-18", "dateModified": date.today().isoformat(), "inLanguage": lang,
            "image": its[0][2]["img"] if its else "", "author": {"@type": "Organization", "name": "dealim.net"}}
