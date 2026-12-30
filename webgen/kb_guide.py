"""Guide (22.12.2026): 'Royal Kludge S85 y RK84: que teclado mecanico comprar en AliExpress', Spanish only.

Topic chosen from Search Console (90 days): query 'royal kludge s85' pos 9.5 (2 impressions) and 'royal kludge rk84' pos 30,
both landing on ended deal pages. Products come from the live feed (commission > 0, COMMISSION RULE in CLAUDE.md);
no hand-picked items. Facts about S85/RK84 are quoted from the sources in SOURCES; nothing here was tested by us.
Product facts are limited to what the AliExpress title states.
"""
import html
from datetime import date, datetime

SLUG = "royal-kludge-s85-rk84-teclado-mecanico-aliexpress"
SUBSRC = "guide_kb"
RK_PIDS = ("aliexpress:1005008625896794", "aliexpress:1005007532285533")   # ended S85 / RK84 deal pages

# pid, tipo, para quien (es), no te conviene si (es), conectividad, hot-swap(title)
PICKS = [
    ("aliexpress:1005013767462167", "68 teclas, cable", "Quien quiere un teclado mecánico compacto con el precio más bajo.",
     "Necesitas teclado numérico o conexión inalámbrica.", "Cable"),
    ("aliexpress:1005012043053006", "98 teclas, cable", "Quien quiere teclado numérico en un formato compacto y sin configurar nada (plug and play).",
     "Quieres cambiar los interruptores: el título no indica hot-swap.", "Cable"),
    ("aliexpress:1005013794816542", "75 %, cable, hot-swap", "Quien quiere cambiar interruptores sin soldar y un montaje tipo gasket.",
     "Quieres Bluetooth: esta versión es de cable.", "Cable"),
    ("aliexpress:1005003122019465", "60 %, Bluetooth + cable", "El único de la lista con Bluetooth: un 60 % para escritorio y portátil.",
     "Usas mucho las flechas o las teclas de función: en un 60 % hay que combinarlas con Fn.", "Bluetooth / USB"),
    ("aliexpress:1005013798408963", "Cable, hot-swap, 8 kHz", "Quien juega en línea a nivel competitivo y quiere una baja latencia anunciada.",
     "No juegas: las cifras de latencia y de frecuencia (8000 Hz) son del anuncio y no las hemos medido.", "Cable"),
    # 30.12.2026: four of the five above ended and the page vanished (404) although Google shows it. Live models, facts from their titles only.
    ("aliexpress:1005012873164184", "68 teclas, cable, hot-swap", "Quien quiere un compacto barato y poder cambiar los interruptores sin soldar.",
     "Necesitas teclado numérico o conexión inalámbrica.", "Cable"),
    ("aliexpress:1005009665757290", "60 %, magnético, cable, hot-swap", "Quien juega a nivel competitivo y busca interruptores magnéticos con Rapid Trigger.",
     "Usas mucho las flechas o las teclas de función, o quieres Bluetooth.", "Cable"),
    ("aliexpress:1005010800747238", "Cable, con reposamuñecas", "Quien quiere un teclado para jugar que incluya reposamuñecas.",
     "Quieres Bluetooth: el título lo describe como de cable.", "Cable"),
]

# (fact es, source name, url)
SOURCES = {
    "s85": ("Ficha de la S85 TKL en la tienda oficial de Royal Kludge (copia consultada el 28.11.2026)",
            "https://rkgamingstore.com/collections/rk-keyboard/products/s85-tkl-wireless-gaming-keyboard"),
    "rk84w": ("Ficha del RK84 de cable en la tienda oficial de Royal Kludge (copia consultada el 18.11.2026)",
              "https://www.rkgamingstore.com/collections/rk84/products/rk84-wired-mechanical-keyboard"),
    "rk84t": ("Reseña del RK84 trimodo en Tom's Hardware (junio de 2021)", "https://www.tomshardware.com/reviews/royal-kludge-rk84"),
}


def items(deals: list) -> list:
    by = {d["pid"]: d for d in deals if not d.get("expired") and (d.get("commission") or 0) > 0 and d.get("image")}
    return [(by[p[0]],) + p[1:] for p in PICKS if p[0] in by]


def ready(deals: list) -> bool:
    """The one condition for the page and for every link to it. Two are enough: the page is mostly about the S85 and the RK84."""
    return len(items(deals)) >= 2


def _eur(usd, money):
    return money(usd, "es")


def _hist(d, money):
    h = [x for x in d.get("history", []) if x[1]]
    if len(h) < 5:
        return ""
    lo, hi = min(h, key=lambda x: x[1]), max(h, key=lambda x: x[1])
    f = lambda s: f"{s[8:10]}/{s[5:7]}"
    if lo[1] == hi[1]:
        return f"Precio estable desde el {f(h[0][0])} en nuestros datos."
    return f"En nuestros datos desde el {f(h[0][0])}: mínimo {_eur(lo[1], money)}, máximo {_eur(hi[1], money)}."


def from_price(deals, money, rate):
    its = items(deals)
    return round(min(i[0]["price_usd"] for i in its) * rate) if its else 0


def titles(deals, rate):
    n = from_price(deals, None, rate)
    return (f"Royal Kludge S85 y RK84: qué se sabe y qué alternativas comprar en AliExpress (desde {n} €)",
            f"Royal Kludge S85 y RK84 en AliExpress: qué comprar y {len(items(deals))} alternativas desde {n} € | dealim.net",
            f"Qué se sabe de la Royal Kludge S85 y del RK84 según sus fichas y una reseña, y {len(items(deals))} teclados mecánicos de AliExpress "
            f"desde {n} € con una tabla para elegir según lo que necesitas.")


def body(deals: list, money, click_url, rate: float) -> str:
    esc = html.escape
    its = items(deals)
    h1, _, meta = titles(deals, rate)
    link = lambda d: esc(click_url(d, SUBSRC))
    out = (f'<section class="hero" style="background:linear-gradient(135deg,#1f2937,#6d28d9);color:#fff"><h1>⌨️ {esc(h1)}</h1>'
           f'<p style="color:inherit;opacity:.95">La S85 y el RK84 son dos teclados de Royal Kludge que mucha gente busca en Google. '
           f'Aquí resumimos lo que dicen sus fichas y una reseña, y comparamos {len(its)} teclados mecánicos que hoy están en nuestro catálogo '
           f'de AliExpress con precios en euros. No los hemos probado: la comparación se basa en el título del anuncio.</p></section>')
    out += ('<h2>🔎 Qué sabemos de la S85 y del RK84</h2>'
            '<p>Nuestras ofertas de estos dos modelos ya terminaron, así que no los recomendamos aquí con un precio. '
            'Esto es lo que dicen las fuentes:</p><ul>'
            f'<li><strong>S85 TKL</strong>: 85 teclas, montaje gasket, trimodo (2,4 GHz, Bluetooth y cable), hot-swap, batería de 7200 mAh '
            f'y hasta 41 horas con la retroiluminación al máximo según el fabricante. La ficha habla a la vez de una pantalla LCD y de una OLED, '
            f'así que confirma qué pantalla lleva la versión que compres. Una opinión de cliente en esa tienda cuenta que la conexión USB-C '
            f'se corta al mover el teclado; es un caso aislado, pero conviene mirar las opiniones del anuncio. '
            f'(<a href="{SOURCES["s85"][1]}" rel="nofollow noopener" target="_blank">fuente</a>)</li>'
            f'<li><strong>RK84 de cable</strong>: 84 teclas en formato 75 %, hot-swap, solo cable, teclas ABS de doble inyección. '
            f'(<a href="{SOURCES["rk84w"][1]}" rel="nofollow noopener" target="_blank">fuente</a>)</li>'
            f'<li><strong>RK84 trimodo</strong>: Tom\'s Hardware lo analizó en 2021 y concluyó que la conexión de 2,4 GHz es casi inutilizable '
            f'y que el software es malo; el Bluetooth funcionó bien. Es una reseña antigua de la primera versión: las actuales pueden ser distintas. '
            f'(<a href="{SOURCES["rk84t"][1]}" rel="nofollow noopener" target="_blank">fuente</a>)</li></ul>'
            '<p>Antes de comprar cualquiera de los dos, mira qué variante concreta es: la S85 y el RK84 se venden con y sin batería, con distintos '
            'interruptores y distribuciones.</p>')
    # decision tool
    rows = [("Quiero Bluetooth", "Royal Kludge RK61 (60 %)", "1005003122019465"),
            ("Quiero el precio más bajo", "Ajazz NK68 (68 teclas)", "1005013767462167"),
            ("Quiero teclado numérico", "Ajazz NK98 (98 teclas)", "1005012043053006"),
            ("Quiero cambiar interruptores sin soldar, con cable", "Ajazz AK820", "1005013794816542"),
            ("Juego en línea a nivel competitivo", "Attack Shark X65HE (magnético, cable)", "1005013798408963"),
            ("Quiero cambiar interruptores sin soldar, compacto y barato", "Ajazz NK68 V2", "1005012873164184"),
            ("Quiero interruptores magnéticos en 60 %", "Attack Shark X68 HE", "1005009665757290"),
            ("Quiero reposamuñecas incluido", "Ajazz AK680V2", "1005010800747238")]
    byp = {i[0]["pid"].split(":")[1]: i[0] for i in its}
    cell = 'style="padding:7px 4px;border-bottom:1px solid #dfe7e5;text-align:start;vertical-align:top"'
    trs = ""
    for need, rec, pid in rows:
        d = byp.get(pid)
        if not d:
            continue
        trs += (f'<tr><td {cell}>{esc(need)}</td><td {cell}><b>{esc(rec)}</b></td><td {cell}>{_eur(d["price_usd"], money)}</td>'
                f'<td {cell}><a rel="sponsored nofollow" target="_blank" style="text-decoration:underline" href="{link(d)}">Ver precio actual</a></td></tr>')
    out += ('<h2 id="elegir">🧭 Dime qué necesitas y te digo cuál mirar</h2><div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:.9rem">'
            f'<thead><tr><th {cell}>Necesito</th><th {cell}>Mira</th><th {cell}>Precio</th><th {cell}></th></tr></thead><tbody>{trs}</tbody></table></div>'
            '<p class="note">Los modelos y el tipo de conexión salen del título del anuncio. Comprueba la opción elegida antes de pagar.</p>')
    # compare table
    th = "".join(f"<th {cell}>{c}</th>" for c in ("Modelo", "Tipo", "Conexión", "Precio"))
    trs = "".join(f'<tr><td {cell}>{esc(" ".join((d.get("title_local") or d["title"]).split())[:60])}</td><td {cell}>{esc(t)}</td>'
                  f'<td {cell}>{esc(c)}</td><td {cell}>{_eur(d["price_usd"], money)}</td></tr>' for d, t, _, _, c in its)
    out += (f'<h2>📊 Comparativa rápida</h2><div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:.88rem">'
            f'<thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
    out += '<h2>⌨️ Las alternativas, una a una</h2>'
    for d, t, para, no, _ in its:
        name = " ".join((d.get("title_local") or d["title"]).split())
        hist = _hist(d, money)
        out += (f'<article class="deal-row"><a class="pic" rel="sponsored nofollow" target="_blank" href="{link(d)}">'
                f'<img src="{esc(d["image"])}" alt="{esc(name[:80])}" loading="lazy" referrerpolicy="no-referrer" width="150" height="150"></a>'
                f'<div style="min-width:0"><a class="t" rel="sponsored nofollow" target="_blank" href="{link(d)}">{esc(name)}</a>'
                f'<p style="margin:6px 0"><strong>Para quién:</strong> {esc(para)}<br><strong>No te conviene si:</strong> {esc(no)}</p>'
                f'{f"<p class=note>{esc(hist)}</p>" if hist else ""}'
                f'<div class="row-foot" style="flex-wrap:wrap;gap:8px"><span class="meta">{esc(t)}</span><span class="price">{_eur(d["price_usd"], money)}</span>'
                f'<a class="go-btn" rel="sponsored nofollow" target="_blank" href="{link(d)}">Ver precio actual</a></div></div></article>')
    out += ('<h2>✅ Qué comprobar antes de pagar</h2><ul>'
            '<li><strong>Distribución del teclado.</strong> Muchos anuncios ofrecen varias: ANSI (la de EE. UU.), ISO y versiones con alfabeto ruso. Si quieres la ñ, busca una opción española o ISO; si no existe, tendrás que usar combinaciones de teclas.</li>'
            '<li><strong>Cable o inalámbrico.</strong> Los modelos de cable no llevan batería. Si te importa el Bluetooth, comprueba que la opción lo incluye.</li>'
            '<li><strong>Interruptores.</strong> Lineal, táctil o clicky cambian el tacto y el ruido. Si dudas, elige lineal para oficina silenciosa y clicky solo si vives solo.</li>'
            '<li><strong>Hot-swap.</strong> Permite cambiar los interruptores sin soldar; solo está garantizado si el anuncio lo indica.</li>'
            '<li><strong>Envío, impuestos y devolución.</strong> Mira el total con envío a España en el último paso y las condiciones de devolución del vendedor.</li></ul>')
    qa = [("¿Qué diferencia hay entre la S85 y el RK84?", "Según sus fichas, la S85 es un TKL de 85 teclas con batería de 7200 mAh, trimodo y hot-swap, y el RK84 es un 75 % de 84 teclas; existe en versión de cable y en versión trimodo. Compara la variante concreta del anuncio."),
          ("¿Qué es un teclado magnético?", "Detecta la posición de la tecla con un imán en lugar de un contacto metálico. Permite ajustar a qué altura se activa la tecla y suele usarse en juegos competitivos. Los datos de latencia del anuncio no los hemos medido."),
          ("¿Merece la pena un teclado mecánico de 15 a 60 €?", "Depende de lo que busques: para escribir y jugar de forma casual, un modelo de cable de este rango suele bastar. Si necesitas Bluetooth fiable, revisa las opiniones de la variante exacta."),
          ("¿Por qué no hay precios de la S85 ni del RK84?", "Las ofertas que teníamos terminaron y no queremos mostrar un precio que ya no es válido.")]
    out += '<h2>❓ Preguntas frecuentes</h2>' + "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in qa)
    out += ('<p style="opacity:.75;font-size:.9rem">Los precios son los de nuestro catálogo del ' + date.today().strftime("%d.%m.%Y") +
            ' y pueden cambiar: toca el producto para ver el precio actual. Algunos enlaces son de afiliado: si compras, recibimos una pequeña '
            'comisión sin coste para ti.</p>')
    rk = [d for d in deals if d["pid"] in RK_PIDS]
    if rk:
        out += ('<p style="opacity:.8;font-size:.9rem">Ofertas terminadas: ' + " · ".join(
            f'<a href="/es/deal/{d["slug"]}.html?slot=guide_kb">{esc(" ".join((d.get("title_local") or d["title"]).split())[:40])}</a>' for d in rk) + '</p>')
    out += '<p style="text-align:center;font-weight:700"><a href="/es/niche/brands.html?slot=guide_kb">Más ofertas de marcas →</a></p>'
    return out


def schema(deals: list, rate: float) -> dict:
    its = items(deals)
    return {"@context": "https://schema.org", "@type": "Article", "headline": titles(deals, rate)[0], "description": titles(deals, rate)[2],
            "datePublished": "2026-12-22", "dateModified": date.today().isoformat(), "inLanguage": "es",
            "image": its[0][0]["image"] if its else "", "author": {"@type": "Organization", "name": "dealim.net"}}


def link_block(d: dict, deals: list) -> str:
    """Block for the S85/RK84 deal pages (and other Royal Kludge keyboards): link to the guide."""
    t = (d.get("title") or "").lower()
    if not ready(deals):
        return ""
    if d["pid"] in RK_PIDS or ("royal kludge" in t and "keyboard" in t):
        return (f'<p style="margin:18px 0;padding:14px 18px;border-radius:14px;background:#f3eefe"><a href="/es/guide/{SLUG}.html?slot=deal_kb" '
                f'style="font-weight:700">⌨️ Royal Kludge S85, RK84 y alternativas: guía para elegir teclado mecánico →</a></p>')
    return ""
