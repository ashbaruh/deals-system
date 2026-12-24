"""Guide (24.12.2026): 'Attack Shark R5 Ultra: merece la pena?', Spanish only.

Topic chosen from Search Console (3 months): query 'attack shark r5 ultra', pos 37, 1 impression, from Spain, landing on an old
/es/deal/ page that no longer exists (it now redirects here, see REDIRECTS). Products are hand-picked (settings "mouse_guide_picks") and
follow the COMMISSION RULE: an item is shown only while its id is in settings "manual_checks" (the scheduled SiteStripe check keeps
the date there and removes failing ids). Specs come from SRC; nothing here was tested by us.
"""
import html
import urllib.parse
from datetime import date

SLUG = "attack-shark-r5-ultra-merece-la-pena-alternativas"
SUBID = "es_guide_mouse"
OLD_DEAL = "attack-shark-r5-ultra-wireless-gaming-mouse-39g-carbon-fiber-2704249549"   # the page Google shows for the query (404 until now)
REDIRECTS = f"/es/deal/{OLD_DEAL} /es/guide/{SLUG} 301\n/es/deal/{OLD_DEAL}.html /es/guide/{SLUG} 301\n"

SRC = {
    "maker": ("Ficha del fabricante", "https://attackshark.com/es/products/attack-shark-r5-ultra-carbon-fibre-wireless-8k-paw3950max-gaming-mouse"),
    "techx": ("Reseña de TechXReviews (mayo de 2026)", "https://techxreviews.com/attack-shark-r5-ultra-review/"),
    "blog": ("Reseña publicada por la propia marca", "https://attackshark.com/es/blogs/noticias/attack-shark-r5-ultra-review"),
    "turbo": ("Profesional Review, 20 de octubre de 2026", "https://www.profesionalreview.com/2026/10/20/nuevo-attack-shark-r5-turbo/"),
    "l7": ("EloShapes", "https://www.eloshapes.com/mouse/compare?p=mchose-l7-ultra"),
    "l7b": ("LDLC", "https://www.ldlc.com/en/product/PB00701796.html"),
    "x3": ("EloShapes", "https://www.eloshapes.com/mouse/compare?p=attack-shark-x3"),
    "toms": ("Tom's Hardware", "https://www.tomshardware.com/peripherals/gaming-mice/do-you-need-a-mouse-with-an-8k-polling-rate"),
    "keychron": ("Keychron", "https://www.keychron.com/blogs/news/does-8k-polling-rate-drain-mouse-battery-faster"),
}

# key -> (weight, size, sensor, polling, good for, skip if, note, source keys)
SPECS = {
    "r5": ("39 g anunciados; 42–43 g medidos", "119,5 × 61 × 36,3 mm", "PAW3950MAX", "8000 Hz (1000 Hz por cable)",
           "Quien juega a shooters y quiere el ratón más ligero posible con carcasa rígida de fibra de carbono.",
           "Te molestan los agujeros laterales, usas mucho el botón lateral trasero o juegas siempre con cable.", "", ("maker", "techx")),
    "l7": ("39 g", "115,6 × 60,6 × 36,0 mm", "PAW3950", "8000 Hz",
           "Quien quiere el mismo peso anunciado que el R5 Ultra pero con carcasa cerrada, sin agujeros.",
           "Tienes la mano grande: EloShapes lo clasifica como pequeño.",
           "Hay varias versiones (Pro, Ultra, Ultra+). LDLC vende una con batería de 500 mAh y en su ficha aparecen 46 g y 39 g: confirma el peso de la opción que elijas.",
           ("l7", "l7b")),
    "kysona": ("61 g (según el anuncio)", "No indicado", "PAW3950 (según el anuncio)", "8000 Hz (según el anuncio)",
               "Quien quiere fibra de carbono compuesta y 8000 Hz gastando menos, con una forma ergonómica.",
               "Buscas el mínimo peso: pesa unos 20 g más que el R5 Ultra.",
               "Todos los datos salen del anuncio; no hemos encontrado una ficha técnica completa.", ()),
    "x3": ("49 g", "118,5 × 61 × 39,7 mm", "PAW3395", "1000 Hz",
           "Quien juega a 60 o 144 Hz y quiere un ratón ligero por la mitad de precio.",
           "Quieres 8000 Hz inalámbricos.",
           "El mismo anuncio vende X3 y X3 Pro: los datos de la tabla son del X3. Mira qué versión y qué color eliges, porque el precio cambia.", ("x3",)),
}


def items(settings: dict) -> list:
    ok, dead = settings.get("manual_checks", {}), {p.split(":")[-1] for p in settings.get("dead_pids", {}).get("es", [])}
    return [x for x in settings.get("mouse_guide_picks", []) if ok.get(x["id"]) and x["id"] not in dead and x["key"] in SPECS]


def ready(settings: dict) -> bool:
    return len(items(settings)) >= 3


def titles(settings: dict) -> tuple:
    """(h1, <title>, meta). The price promise is dropped if no R5 Ultra listing passes the check any more."""
    its = items(settings)
    n = len({x["key"] for x in its} - {"r5"})
    if any(x["key"] == "r5" for x in its):
        return (f"Attack Shark R5 Ultra: ¿merece la pena? Precio en AliExpress y {n} alternativas",
                f"Attack Shark R5 Ultra: ¿merece la pena? Precio y {n} alternativas",
                f"Attack Shark R5 Ultra: peso real, batería, 8000 Hz, puntos débiles y precio en AliExpress, frente a {n} ratones ligeros. "
                "Con una tabla para saber cuál te conviene.")
    return ("Attack Shark R5 Ultra: qué dicen las reseñas y qué alternativas comprar", "Attack Shark R5 Ultra: puntos débiles y alternativas",
            "Attack Shark R5 Ultra: peso real, batería, 8000 Hz y puntos débiles según las reseñas, y alternativas ligeras en AliExpress.")


def _url(x: dict, settings: dict) -> str:
    base = settings.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
    return base + "?ulp=" + urllib.parse.quote("https://www.aliexpress.com/item/" + x["id"] + ".html", safe="") + "&subid=" + SUBID


def body(settings: dict, money) -> str:
    esc = html.escape
    its = items(settings)
    h1 = titles(settings)[0]
    eur = lambda x: money(x["price_usd"], "es")
    src = lambda k: f'<a href="{SRC[k][1]}" rel="nofollow noopener" target="_blank">{esc(SRC[k][0])}</a>'
    cell = 'style="padding:7px 4px;border-bottom:1px solid #dfe7e5;text-align:start;vertical-align:top"'
    best = {}   # cheapest listing per model
    for x in its:
        if x["key"] not in best or x["price_usd"] < best[x["key"]]["price_usd"]:
            best[x["key"]] = x
    link = lambda x, t: f'<a rel="sponsored nofollow" target="_blank" style="text-decoration:underline" href="{esc(_url(x, settings))}">{t}</a>'

    def table(head, rows):
        return ('<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr>'
                + "".join(f"<th {cell}>{h}</th>" for h in head) + "</tr></thead><tbody>"
                + "".join("<tr>" + "".join(f"<td {cell}>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")

    out = (f'<section class="hero" style="background:linear-gradient(135deg,#111827,#b45309);color:#fff"><h1>🖱️ {esc(h1)}</h1>'
           '<p style="color:inherit;opacity:.95">Respuesta corta: sí, si juegas a shooters en un monitor de 240 Hz o más y te importa cada gramo. '
           'Si juegas a 60 o 144 Hz, un ratón de 1000 Hz cuesta la mitad y la diferencia es difícil de notar. '
           'No hemos probado estos ratones: comparamos fichas, reseñas publicadas y precios vistos en AliExpress.</p></section>')
    # decision tool
    need = [("Quiero lo más ligero y tengo un monitor de 240 Hz o más", "r5", "Attack Shark R5 Ultra"),
            ("Quiero unos 39 g, pero sin agujeros en la carcasa", "l7", "MCHOSE L7 Ultra"),
            ("Quiero 8000 Hz y fibra de carbono gastando menos", "kysona", "KYSONA Jupiter X Ultra"),
            ("Juego a 60 o 144 Hz, o uso el ratón también para trabajar", "x3", "Attack Shark X3")]
    rows = [(esc(n), f"<b>{esc(m)}</b>", eur(best[k]), link(best[k], "Ver precio")) for n, k, m in need if k in best]
    rows.append(("Juego siempre con cable", "<b>Ninguno por los 8000 Hz</b>", "–", "Por cable, el R5 Ultra baja a 1000 Hz"))
    out += '<h2 id="elegir">🧭 ¿Cuál te conviene?</h2>' + table(("Tu caso", "Mira", "Desde", ""), rows)
    # facts
    out += ('<h2>🔎 Attack Shark R5 Ultra: lo que promete y lo que miden las reseñas</h2>'
            + table(("", "El fabricante", "Las reseñas"), [
                ("Peso", "39 g (±3 g)", "42–43 g en la reseña de TechXReviews; 42,2 g en la de la propia marca, con otros patines"),
                ("Frecuencia", "Hasta 8000 Hz inalámbricos", "8000 Hz con el receptor incluido; por cable, máximo 1000 Hz"),
                ("Interruptores", "Omron, 100 millones de clics", "Son mecánicos: TechXReviews critica que el anuncio que compró los presentara como ópticos"),
                ("Batería", "200 horas, sin indicar los mAh ni a qué frecuencia", "Ninguna de las dos reseñas da una medición"),
                ("Conexión", "2,4 GHz, Bluetooth y cable USB-C", "Confirmada"),
                ("Medidas", "119,5 × 61 × 36,3 mm", "Perfil simétrico mediano")])
            + f'<p class="note">Fuentes: {src("maker")}, {src("techx")} y {src("blog")}.</p>'
            '<h3>Puntos débiles que conviene conocer</h3><ul>'
            '<li>Los huecos laterales pueden molestar en el anular y el meñique (TechXReviews).</li>'
            '<li>La superficie resbala sin cinta de agarre y los patines de serie son mejorables. Lo reconoce la reseña de la propia marca.</li>'
            '<li>El botón lateral trasero tiene algo más de holgura (reseña de la marca).</li>'
            '<li>La rueda queda baja (TechXReviews).</li></ul>'
            '<h3>R5 Ultra o R5 Turbo</h3>'
            f'<p>Desde el 23 de octubre de 2026 existe un modelo más nuevo, el R5 Turbo: 43 g, 8000 Hz también por cable y batería de 290 mAh con hasta 300 horas '
            f'a 1000 Hz, según {src("turbo")}. Si juegas con cable, es el dato que cambia la elección. Fíjate en el nombre exacto del anuncio: son dos ratones distintos.</p>')
    # comparison
    out += '<h2>📊 Comparativa</h2>' + table(("Modelo", "Peso", "Medidas", "Sensor", "Frecuencia", "Desde"), [
        (link(x, esc(x["name"])), *(esc(v) for v in SPECS[k][:4]), eur(x)) for k, x in best.items()])
    # cards
    out += '<h2>🛒 Dónde comprarlos</h2>'
    for x in its:
        _w, _s, _se, _p, good, skip, note, srcs = SPECS[x["key"]]
        u = esc(_url(x, settings))
        out += (f'<article class="deal-row"><a class="pic" rel="sponsored nofollow" target="_blank" href="{u}">'
                f'<img src="{esc(x["img"])}" alt="{esc(x["name"])}" loading="lazy" referrerpolicy="no-referrer" width="150" height="150"></a>'
                f'<div style="min-width:0"><a class="t" rel="sponsored nofollow" target="_blank" href="{u}">{esc(x["name"])}</a>'
                + (f'<p style="margin:6px 0">{esc(x["note_es"])}</p>' if x.get("note_es") else "")
                + ("" if x.get("second") else f'<p style="margin:6px 0"><strong>Para quién:</strong> {esc(good)}<br><strong>No te conviene si:</strong> {esc(skip)}</p>')
                + (f'<p class="note">{esc(note)}</p>' if note else "")
                + (f'<p class="note">Fuente: {", ".join(src(k) for k in srcs)}</p>' if srcs and not x.get("second") else "")
                + f'<div class="row-foot" style="flex-wrap:wrap;gap:8px"><span class="meta">{esc(x.get("store", ""))}</span><span class="price">{eur(x)}</span>'
                f'<a class="go-btn" rel="sponsored nofollow" target="_blank" href="{u}">Ver precio actual</a></div></div></article>')
    out += ('<h2>⚡ ¿De verdad necesitas 8000 Hz?</h2>'
            f'<p>Probablemente no: es la conclusión de {src("toms")}. La mejora frente a 1000 Hz es de fracciones de milisegundo, y a cambio el procesador trabaja más '
            'y la batería dura mucho menos. Entre sus ejemplos, un Razer Basilisk V3 Pro 35K pasa de 150 horas a 1000 Hz a 28 horas a 8000 Hz. '
            'Por eso las 200 horas que anuncia el R5 Ultra no deberías esperarlas a 8000 Hz.</p>'
            f'<p>{src("keychron")}, que también vende ratones de 8000 Hz, lo recomienda solo para juego competitivo con pantalla de 240 Hz o más, y aconseja saltárselo a 60 o 144 Hz.</p>'
            '<h2>✅ Qué comprobar antes de pagar</h2><ul>'
            '<li><strong>El nombre completo.</strong> R5 Ultra, R5 Turbo, X3 y X3 Pro son modelos distintos, y a veces comparten anuncio.</li>'
            '<li><strong>El receptor.</strong> Los 8000 Hz son por 2,4 GHz: confirma que el receptor está incluido en la opción elegida.</li>'
            '<li><strong>El vendedor.</strong> Mira sus valoraciones y las opiniones con fotos de esa variante.</li>'
            '<li><strong>El total con envío a España.</strong> En algunos anuncios AliExpress avisa de que el IVA se añade al final. Mira el importe en el último paso.</li>'
            '<li><strong>La devolución.</strong> La forma de un ratón es muy personal: comprueba que admite devolución gratuita.</li></ul>')
    qa = [("¿Cuánto pesa de verdad el Attack Shark R5 Ultra?", "El fabricante dice 39 g con un margen de ±3 g. La reseña de TechXReviews midió entre 42 y 43 g."),
          ("¿El R5 Ultra funciona a 8000 Hz con cable?", "No, según TechXReviews: por cable se queda en 1000 Hz. Los 8000 Hz son con el receptor de 2,4 GHz."),
          ("¿Hay que instalar un programa?", "No. Según la ficha y las reseñas, los DPI, la frecuencia, la altura de despegue y los botones se configuran desde el navegador."),
          ("¿Habéis probado estos ratones?", "No. Esta guía compara fichas, reseñas publicadas y los anuncios de AliExpress.")]
    out += '<h2>❓ Preguntas frecuentes</h2>' + "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in qa)
    ck = min((x["checked"] for x in its), default="")
    d = f"{ck[8:10]}.{ck[5:7]}.{ck[:4]}" if ck else ""
    out += (f'<p style="opacity:.75;font-size:.9rem">Precios vistos el {d} en dólares y convertidos a euros de forma aproximada, sin contar posibles impuestos; pueden cambiar. '
            'Los enlaces a AliExpress son de afiliado: si compras, recibimos una pequeña comisión sin coste para ti.</p>'
            '<p style="text-align:center;font-weight:700"><a href="/es/niche/brands.html?slot=guide_mouse">Más ofertas de marcas →</a></p>')
    return out


def schema(settings: dict) -> dict:
    h1, _, meta = titles(settings)
    return {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": meta, "datePublished": "2026-12-24",
            "dateModified": date.today().isoformat(), "inLanguage": "es", "image": items(settings)[0]["img"],
            "author": {"@type": "Organization", "name": "dealim.net"}}


def banner(settings: dict) -> str:
    """Link from the Spanish brands category."""
    return "" if not ready(settings) else (
        f'<a href="/es/guide/{SLUG}.html?slot=mouse_niche" style="display:block;margin:16px 0;padding:14px 18px;border-radius:14px;'
        'background:linear-gradient(90deg,#111827,#b45309);color:#fff;font-weight:700;text-decoration:none">🖱️ Attack Shark R5 Ultra: ¿merece la pena? Comparativa de ratones ligeros →</a>')


def link_block(d: dict, settings: dict) -> str:
    """Block for the Spanish deal pages of gaming mice."""
    t = (d.get("title") or "").lower()
    if not ready(settings) or "mouse" not in t or "pad" in t or not any(b in t for b in ("attack shark", "ajazz", "redragon")):
        return ""
    return (f'<p style="margin:18px 0;padding:14px 18px;border-radius:14px;background:#fff4e5"><a href="/es/guide/{SLUG}.html?slot=deal_mouse" '
            'style="font-weight:700">🖱️ Attack Shark R5 Ultra y ratones ligeros: guía para elegir →</a></p>')
