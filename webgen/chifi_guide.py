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


# Extra guide content (21.12.2026): comparison table, setups, explainer, FAQ. Specs stay limited to what is generally true
# of the product type or stated in the product name.
# id -> (use es, use en, detail es, detail en). Detail = headphone output for DACs, channels for amps.
COMPARE = {
    "1005004727685206": ("PC y auriculares por cable", "PC and wired headphones", "Sí", "Yes"),
    "1005005438434497": ("Añadir entrada digital a un amplificador o altavoces activos", "Digital input for an amp or powered speakers", "No", "No"),
    "1005010225390226": ("Móvil o portátil", "Phone or laptop", "Sí", "Yes"),
    "1005010652027558": ("Móvil por Bluetooth o PC por USB", "Phone over Bluetooth or PC over USB", "Sí", "Yes"),
    "1005012303471280": ("Escritorio: auriculares y altavoces activos", "Desk: headphones and powered speakers", "Sí", "Yes"),
    "1005010016597390": ("Auriculares con cable balanceado", "Headphones with a balanced cable", "Sí", "Yes"),
    "1005010524142461": ("Fuente para un equipo que ya tiene amplificador", "Source for a system that already has an amp", "No", "No"),
    "1005009227635103": ("Todo en uno de escritorio", "All-in-one desktop unit", "Sí", "Yes"),
    "32908878529": ("Altavoces pequeños", "Small speakers", "Estéreo", "Stereo"),
    "1005006082895467": ("Altavoces de estantería", "Bookshelf speakers", "Estéreo", "Stereo"),
    "1005005605031795": ("Altavoces de estantería", "Bookshelf speakers", "Estéreo", "Stereo"),
    "1005006345602998": ("Detrás de un DAC o previo balanceado", "After a balanced DAC or preamp", "Estéreo", "Stereo"),
    "1005010292424889": ("Escritorio o salón", "Desk or living room", "Estéreo", "Stereo"),
    "1005012782221350": ("Altavoces exigentes", "Demanding speakers", "Mono: hacen falta 2", "Mono: you need 2"),
}
# (title es, title en, text es, text en, ids)
SETUPS = [
    ("PC + auriculares por cable", "PC + wired headphones",
     "Un solo aparato por USB que hace de DAC y de amplificador. No necesitas nada más.",
     "One USB box that is both DAC and amplifier. Nothing else needed.", ["1005004727685206"]),
    ("PC + altavoces pasivos", "PC + passive speakers",
     "El DAC recibe la señal del PC y el amplificador mueve los altavoces. Se unen con un cable RCA.",
     "The DAC takes the signal from the PC and the amplifier drives the speakers. An RCA cable joins them.",
     ["1005005438434497", "1005005605031795"]),
    ("Equipo de salón con más nivel", "A step up for the living room",
     "Un DAC de sobremesa como fuente y una etapa de potencia detrás.",
     "A desktop DAC as the source, with a power amp after it.", ["1005010524142461", "1005006345602998"]),
]
X = {
    "es": {"cmp": "📊 Comparativa rápida", "cols_dac": ["Modelo", "Para qué", "Salida de auriculares", "Precio"],
           "cols_amp": ["Modelo", "Para qué", "Canales", "Precio"],
           "set": "🧩 Tres combinaciones que funcionan", "total": "Total aproximado",
           "exp": [("¿Qué hace un DAC y qué hace un amplificador?",
                    "El DAC convierte el audio digital del PC, el móvil o el streamer en una señal analógica. El amplificador da a esa señal la fuerza necesaria para mover unos auriculares o unos altavoces. Tu móvil y tu portátil ya llevan los dos dentro; un equipo externo tiene sentido cuando oyes ruido, cuando falta volumen o cuando quieres conectar altavoces pasivos."),
                   ("¿Cuánta potencia necesitas para altavoces pasivos?",
                    "Menos de lo que sugieren los anuncios. En una habitación normal y a volumen moderado, la mayoría de los altavoces de estantería usan pocos vatios. Mira dos datos de tus altavoces: la impedancia (4, 6 u 8 ohmios), que debe estar dentro de lo que admite el amplificador, y la sensibilidad, porque unos altavoces poco sensibles piden más potencia. Los vatios máximos del anuncio suelen medirse con la fuente más potente, con 4 ohmios y con más distorsión."),
                   ("Qué comprobar antes de pagar",
                    "Que el vendedor sea la tienda oficial de la marca o un distribuidor autorizado; que la opción elegida incluya la fuente de alimentación (a veces la más barata no la lleva); que el enchufe sea el de tu país; y si se añaden impuestos o envío al final de la compra.")],
           "faq": "❓ Preguntas frecuentes",
           "qa": [("¿Se nota un DAC externo?", "Depende de lo que tengas ahora. Si tu salida actual suena limpia y con volumen suficiente, el cambio será pequeño. Si oyes zumbidos o interferencias, o falta volumen, sí se nota."),
                  ("¿Necesito un DAC si mis altavoces ya tienen USB?", "No. Unos altavoces con entrada USB ya llevan un DAC dentro."),
                  ("¿Puedo conectar altavoces pasivos a un amplificador de auriculares?", "No. No tiene la potencia ni las salidas adecuadas. Hace falta un amplificador para altavoces."),
                  ("¿Qué es una conexión balanceada?", "Una conexión que lleva la señal por conductores separados y reduce el ruido en cables largos. En auriculares suele dar más potencia, pero necesitas un cable compatible, normalmente de 4,4 mm."),
                  ("¿DAC y amplificador juntos o por separado?", "Juntos si usas auriculares en el escritorio: menos cables y menos gasto. Por separado si tienes altavoces pasivos o quieres cambiar las piezas de una en una.")]},
    "en": {"cmp": "📊 Quick comparison", "cols_dac": ["Model", "Best for", "Headphone output", "Price"],
           "cols_amp": ["Model", "Best for", "Channels", "Price"],
           "set": "🧩 Three setups that work", "total": "Approximate total",
           "exp": [("What does a DAC do, and what does an amplifier do?",
                    "A DAC turns the digital audio from your PC, phone or streamer into an analog signal. An amplifier gives that signal the strength to drive headphones or speakers. Your phone and laptop already have both inside; an external box makes sense when you hear noise, when the volume is too low, or when you want to connect passive speakers."),
                   ("How much power do passive speakers need?",
                    "Less than the listings suggest. In a normal room at moderate volume, most bookshelf speakers use only a few watts. Check two numbers on your speakers: impedance (4, 6 or 8 ohms), which must be within what the amplifier supports, and sensitivity, because less sensitive speakers need more power. The maximum watts in a listing are usually measured with the largest power supply, into 4 ohms and with more distortion."),
                   ("What to check before you pay",
                    "That the seller is the brand's official store or an authorized dealer; that the option you picked includes the power supply (the cheapest one sometimes doesn't); that the plug fits your country; and whether tax or shipping is added at checkout.")],
           "faq": "❓ Frequently asked questions",
           "qa": [("Will I hear a difference with an external DAC?", "It depends on what you have now. If your current output is clean and loud enough, the change will be small. If you hear hum or interference, or the volume is too low, you will notice it."),
                  ("Do I need a DAC if my speakers already have USB?", "No. Speakers with a USB input already have a DAC inside."),
                  ("Can I connect passive speakers to a headphone amp?", "No. It doesn't have the power or the right outputs. You need a speaker amplifier."),
                  ("What is a balanced connection?", "One that carries the signal on separate conductors, which cuts noise over long cables. With headphones it often gives more power, but you need a matching cable, usually 4.4 mm."),
                  ("Combined DAC and amp, or separate boxes?", "Combined if you use headphones at a desk: fewer cables and less money. Separate if you have passive speakers or want to upgrade one piece at a time.")]},
}


def _extra(lang: str, its: list, money) -> tuple:
    """(comparison table + setups, explainer + FAQ) html."""
    esc = html.escape
    E, k = X[lang], 0 if lang == "es" else 1
    by = {x["id"]: x for _, _, x, _, _ in its}
    cell = 'style="padding:7px 4px;border-bottom:1px solid #dfe7e5;text-align:start"'
    top = f'<h2>{esc(E["cmp"])}</h2>'
    for sec in ("dac", "amp"):
        rows = [x for s, _, x, _, _ in its if s == sec and x["id"] in COMPARE]
        if not rows:
            continue
        head = "".join(f'<th {cell}>{esc(c)}</th>' for c in E["cols_" + sec])
        trs = "".join("<tr>" + "".join(f"<td {cell}>{v}</td>" for v in
                      (esc(x["name"]), esc(COMPARE[x["id"]][k]), esc(COMPARE[x["id"]][2 + k]), price_txt(x, lang, money))) + "</tr>"
                      for x in rows)
        top += (f'<h3>{esc(T[lang][sec])}</h3><div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:.88rem">'
                f'<thead><tr>{head}</tr></thead><tbody>{trs}</tbody></table></div>')
    cards = ""
    for tes, ten, des, den, ids in SETUPS:
        if not all(i in by and by[i].get("price_usd") for i in ids):
            continue
        tot = money(round(sum(by[i]["price_usd"] for i in ids), 2), lang)
        cards += (f'<li style="margin:10px 0"><strong>{esc(ten if k else tes)}</strong>: {esc(den if k else des)}<br>'
                  f'{esc(" + ".join(by[i]["name"] for i in ids))}. {esc(E["total"])}: {tot}</li>')
    if cards:
        top += f'<h2>{esc(E["set"])}</h2><ul>{cards}</ul>'
    low = "".join(f"<h2>{esc(h)}</h2><p>{esc(t)}</p>" for h, t in E["exp"])
    low += f'<h2>{esc(E["faq"])}</h2>' + "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in E["qa"])
    return top, low


PSU = {"es": "con fuente de {v}", "en": "with {v} power supply"}


def with_psu(x: dict) -> dict:
    """Amps are listed at the price of the option WITHOUT a power supply, which does not work out of the box. Guides and the setup
    tool must show the cheapest option in stock WITH one: psu_usd / psu_list_usd / psu (voltage) on the pick (23.12.2026)."""
    return {**x, "price_usd": x["psu_usd"], "list_usd": x.get("psu_list_usd"), "psu_shown": x["psu"]} if x.get("psu_usd") else x


def price_txt(x: dict, lang: str, money) -> str:
    if not x.get("price_usd"):
        return ""
    return money(x["price_usd"], lang) + (f' <small>({PSU[lang].format(v=x["psu_shown"])})</small>' if x.get("psu_shown") else "")


def _ok(settings: dict) -> dict:
    """id -> pick, only picks that may be shown (commission-checked, not blocked)."""
    bad = set(settings.get("audiophile_blocked_ids", []))
    bad_stores = set(settings.get("audiophile_blocked_stores", []))
    return {x["id"]: with_psu(x) for x in settings.get("audiophile_picks", [])
            if x.get("comm_ok") and x["id"] not in bad and x.get("store") not in bad_stores and x.get("img")}


def items(settings: dict) -> list:
    ok = _ok(settings)
    # The budget band follows the price shown, so a price change cannot leave a product under the wrong heading.
    band = lambda b, p: b if not p else 0 if p <= 70 else 1 if p <= 150 else 2
    return [(sec, band(b, ok[pid].get("price_usd")), ok[pid], es, en) for sec, b, pid, es, en in PICKS if pid in ok]


# Connection chooser (from the GPT plan, 21.12.2026): what is missing between the source and the speakers/headphones.
# (from es, from en, to es, to en, answer es, answer en, example pick ids)
ROUTES = [
    ("PC o móvil por USB", "PC or phone over USB", "Altavoces pasivos", "Passive speakers",
     "DAC USB + amplificador estéreo", "USB DAC + stereo amplifier", ["1005005438434497", "1005005605031795"]),
    ("PC o móvil por USB", "PC or phone over USB", "Altavoces activos o amplificador con RCA", "Powered speakers or an amp with RCA in",
     "Solo un DAC USB", "Just a USB DAC", ["1005005438434497"]),
    ("PC o móvil por USB", "PC or phone over USB", "Auriculares por cable", "Wired headphones",
     "Un DAC con salida de auriculares", "One DAC with a headphone output", ["1005004727685206"]),
    ("Salida analógica (RCA o 3,5 mm)", "Analog output (RCA or 3.5 mm)", "Altavoces pasivos", "Passive speakers",
     "Solo un amplificador; no hace falta DAC", "Just an amplifier; no DAC needed", ["1005006082895467"]),
    ("Salida analógica (RCA o 3,5 mm)", "Analog output (RCA or 3.5 mm)", "Altavoces activos o amplificador con RCA", "Powered speakers or an amp with RCA in",
     "Solo un cable; no compres nada más", "Just a cable; buy nothing else", []),
]
RT = {"es": ("🔌 ¿Qué te falta para conectar tu equipo?", ["Sale de", "Va a", "Necesitas", "Ejemplo"], "Comprueba los conectores de tu equipo antes de comprar."),
      "en": ("🔌 What do you need to connect your gear?", ["From", "To", "You need", "Example"], "Check the connectors on your own gear before buying.")}


def routes(lang: str, settings: dict, money) -> str:
    esc, k, ok = html.escape, 0 if lang == "es" else 1, _ok(settings)
    base = settings.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
    h, cols, note = RT[lang]
    cell = 'style="padding:7px 4px;border-bottom:1px solid #dfe7e5;text-align:start;vertical-align:top"'
    trs = ""
    for r in ROUTES:
        ex = "<br>".join(
            f'<a rel="sponsored nofollow" target="_blank" style="text-decoration:underline" href="{esc(base + "?ulp=" + urllib.parse.quote("https://www.aliexpress.com/item/" + i + ".html", safe="") + f"&subid={lang}_guide_route")}">'
            f'{esc(ok[i]["name"])}</a>{" " + price_txt(ok[i], lang, money)}' for i in r[6] if i in ok)
        trs += "<tr>" + "".join(f"<td {cell}>{v}</td>" for v in (esc(r[k]), esc(r[2 + k]), f"<b>{esc(r[4 + k])}</b>", ex or "–")) + "</tr>"
    return (f'<h2 id="connect">{esc(h)}</h2><div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:.9rem">'
            f'<thead><tr>{"".join(f"<th {cell}>{esc(c)}</th>" for c in cols)}</tr></thead><tbody>{trs}</tbody></table></div><p class="note">{esc(note)}</p>')


def _dongle_link(lang: str, settings: dict) -> str:
    """Spanish link to the USB-C dongle guide (31.12.2026); internal link, so ?slot= and never ?ref=."""
    from webgen import dongle_guide as DGL
    if lang != "es" or not DGL.ready(settings):
        return ""
    return (f'<p style="margin:14px 0;padding:12px 16px;border-radius:12px;background:#e6f4f8"><a href="/es/guide/{DGL.SLUG}.html?slot=guide_dac" '
            'style="font-weight:700">🔌 ¿Tu móvil no tiene jack? Dongles DAC USB-C →</a></p>')


def _phono_link(lang: str, settings: dict) -> str:
    """Spanish link to the phono preamp guide (29.12.2026); internal link, so ?slot= and never ?ref=."""
    from webgen import phono_guide as PG
    if lang != "es" or not PG.ready(settings):
        return ""
    return (f'<p style="margin:14px 0;padding:12px 16px;border-radius:12px;background:#f1ecfb"><a href="/es/guide/{PG.SLUG}.html?slot=guide_dac" '
            'style="font-weight:700">🎚️ ¿Tienes un tocadiscos? ¿Necesitas un previo de phono? →</a></p>')


def body(lang: str, settings: dict, money) -> str:
    esc = html.escape
    L = T[lang]
    its = items(settings)
    base = settings.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
    ck = min((x["checked"] for _, _, x, _, _ in its if x.get("checked")), default="")
    d = f"{ck[8:10]}.{ck[5:7]}.{ck[:4]}" if ck else ""
    out = (f'<section class="hero" style="background:linear-gradient(135deg,#0d1b2a,#1b998b);color:#fff"><h1>{esc(L["h1"])}</h1>'
           f'<p style="color:inherit;opacity:.95">{esc(L["lead"])}</p></section>'
           f'<section style="margin:16px 0;padding:14px 18px;border-radius:14px;background:#eef8f6"><h2 style="margin-top:0">{esc(L["how_h"])}</h2>'
           f'<ul>{"".join(f"<li>{esc(t)}</li>" for t in L["how"])}</ul></section>')
    top, low = _extra(lang, its, money)
    from webgen import audio_setup as AS
    from webgen import gear_pages as GP
    out += routes(lang, settings, money) + (GP.slot_link(lang, "guide_dac") if lang in GP.LANGS2 else "") + (AS.strip(lang, "guide_dac") if AS.ready(settings) else "") + _phono_link(lang, settings) + _dongle_link(lang, settings) + top
    for sec in ("dac", "amp"):
        out += f'<h2>{esc(L[sec])}</h2>'
        for band in range(3):
            rows = [(x, es, en) for s, b, x, es, en in its if s == sec and b == band]
            if not rows:
                continue
            bl = BANDS[lang][band]
            if lang == "es":   # bands are USD; es shows prices in euros, so the band labels follow (approx.)
                bl = ["Hasta ~{a} €", "~{a}–{b} €", "Más de ~{b} €"][band].format(a=round(70 * (__import__("engine.core", fromlist=["LANGS"]).LANGS["es"]["currency_rate_from_usd"])), b=round(150 * (__import__("engine.core", fromlist=["LANGS"]).LANGS["es"]["currency_rate_from_usd"])))
            out += f'<h3>{esc(bl)}</h3>'
            for x, es, en in rows:
                url = base + "?ulp=" + urllib.parse.quote("https://www.aliexpress.com/item/" + x["id"] + ".html", safe="") \
                    + f"&subid={lang}_guide_chifi"
                why = es if lang == "es" else en
                price = price_txt(x, lang, money)
                out += (f'<article class="deal-row"><a class="pic" rel="sponsored nofollow" target="_blank" href="{esc(url)}">'
                        f'<img src="{esc(x["img"])}" alt="{esc(x["name"])}" loading="lazy" referrerpolicy="no-referrer" width="150" height="150"></a>'
                        f'<div style="min-width:0"><a class="t" rel="sponsored nofollow" target="_blank" href="{esc(url)}">{esc(x["name"])}</a>'
                        f'<p style="margin:6px 0">{esc(why)}</p>'
                        f'<div class="row-foot" style="flex-wrap:wrap;gap:8px"><span class="meta">{esc(x.get("store", ""))}</span>'
                        f'<span class="price">{price}</span>'
                        f'<a class="go-btn" rel="sponsored nofollow" target="_blank" href="{esc(url)}">{esc(L["cta"])}</a></div></div></article>')
    out += low
    out += (f'<p style="opacity:.75;font-size:.9rem">{esc(L["note"].format(d=d))} {esc(L["disc"])}</p>'
            f'<p style="text-align:center;font-weight:700"><a href="/{lang}/niche/audio.html">{esc(L["more"])}</a></p>')
    return out


def schema(lang: str, settings: dict) -> dict:
    its = items(settings)
    return {"@context": "https://schema.org", "@type": "Article", "headline": T[lang]["h1"], "description": T[lang]["meta"],
            "datePublished": "2026-12-18", "dateModified": date.today().isoformat(), "inLanguage": lang,
            "image": its[0][2]["img"] if its else "", "author": {"@type": "Organization", "name": "dealim.net"}}
