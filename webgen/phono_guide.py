"""Guide (29.12.2026): '¿Necesito un previo de phono para mi tocadiscos?', Spanish only.

Topic: Search Console had almost no data (28 days: 1 query, 3 impressions), so a narrow Spanish buying question was chosen
(Spanish retailer and brand pages answer it: Zococity, AVPasion, Cambridge Audio). Products are hand-picked from
settings "audiophile_picks" and follow the COMMISSION RULE: shown only with comm_ok (SiteStripe line read in Chrome).
Specs come from the listings and SRC; nothing here was tested by us.
"""
import html
import urllib.parse
from datetime import date

SLUG = "necesito-previo-phono-tocadiscos"
SUBID = "es_guide_phono"
IDS = {"x4": "1005003008890205", "t1": "32961686115", "p7": "1005009605153631"}

SRC = {
    "zoco": ("Zococity: previo de phono", "https://zococity.es/blogs/blog/previo-de-phono-haz-que-tu-giradiscos-rinda-al-maximo"),
    "avp": ("AVPasión", "https://www.avpasion.com/accesorio-tocadiscos-suene-como-esperabas/"),
    "cam": ("Cambridge Audio: etapas de fono", "https://www.cambridgeaudio.com/row/es/node/417"),
    "fosi": ("ficha de Fosi Audio", "https://fosiaudio.com/products/phono-preamp-headphone-amplifier-with-jan-5654w-vacuum-tubes-for-mm-turntable-phonograph-preamplifier-for-record-player-with-volume-bass-treble-control-hi-fi-pre-amp-fosi-audio-box-x4"),
}

# key -> (cartridge, connections/features, good for, skip if, note)
SPECS = {
    "x4": ("Solo MM", "Entrada MM + AUX de 3,5 mm; salida RCA y auriculares de 3,5 mm; dos válvulas incluidas; adaptador de 12 V",
           "Quien tiene un tocadiscos con cápsula MM y quiere además escuchar con auriculares o conectar una fuente de 3,5 mm.",
           "Tu cápsula es MC.",
           "Fuente: ficha de Fosi Audio. En el anuncio hay varias opciones: elige la que incluye fuente de alimentación (la opción que vimos se llama «WITH POWER SUPPLY»)."),
    "t1": ("MM y MC (según el anuncio)", "Compacto, con curva RIAA (según el título del anuncio)",
           "Quien tiene una cápsula MC, o no sabe cuál tiene, y quiere gastar poco.",
           "Quieres controles de graves y agudos o salida para auriculares: el anuncio no los menciona.",
           "El anuncio no da ganancia ni impedancia de entrada. Con una cápsula MC de salida muy baja, confirma con el vendedor que es compatible con tu modelo."),
    "p7": ("Solo MM (según el título del anuncio)", "Válvulas, filtro HPF y control de graves y agudos (según el título del anuncio)",
           "Quien quiere ajustar el tono a su sistema y le gusta el aspecto de las válvulas.",
           "Tu cápsula es MC, o buscas lo más barato.",
           "Es el más caro de los tres. El anuncio es una traducción automática: confirma con el vendedor qué incluye la opción que eliges."),
}


def items(settings: dict) -> list:
    bad = set(settings.get("audiophile_blocked_ids", []))
    bad_stores = set(settings.get("audiophile_blocked_stores", []))
    by = {x["id"]: x for x in settings.get("audiophile_picks", [])}
    out = []
    for k, i in IDS.items():
        x = by.get(i)
        if x and x.get("comm_ok") and i not in bad and x.get("store") not in bad_stores and x.get("img") and x.get("price_usd"):
            out.append({**x, "key": k})
    return out


def ready(settings: dict) -> bool:
    return len(items(settings)) >= 3


H1 = "¿Necesito un previo de phono para mi tocadiscos? Cómo saberlo y 3 modelos desde {lo} €"
TITLE = "¿Necesito un previo de phono para mi tocadiscos? Guía y 3 modelos"
META = ("Cuándo hace falta un previo de phono, qué cambia entre cápsula MM y MC y tres modelos de AliExpress comparados. "
        "Con una tabla: «tengo esto, necesito esto».")


def titles(settings: dict, money) -> tuple:
    its = items(settings)
    lo = min(x["price_usd"] for x in its)
    lo_txt = money(lo, "es").replace("€", "").replace("\xa0", "").strip()
    return H1.format(lo=lo_txt), TITLE, META


def _url(x: dict, settings: dict) -> str:
    base = settings.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
    return base + "?ulp=" + urllib.parse.quote("https://www.aliexpress.com/item/" + x["id"] + ".html", safe="") + "&subid=" + SUBID


def body(settings: dict, money) -> str:
    esc = html.escape
    its = items(settings)
    by = {x["key"]: x for x in its}
    h1 = titles(settings, money)[0]
    eur = lambda x: money(x["price_usd"], "es")
    src = lambda k: f'<a href="{SRC[k][1]}" rel="nofollow noopener" target="_blank">{esc(SRC[k][0])}</a>'
    cell = 'style="padding:7px 4px;border-bottom:1px solid #dfe7e5;text-align:start;vertical-align:top"'
    link = lambda x, t: f'<a rel="sponsored nofollow" target="_blank" style="text-decoration:underline" href="{esc(_url(x, settings))}">{t}</a>'

    def table(head, rows):
        return ('<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr>'
                + "".join(f"<th {cell}>{h}</th>" for h in head) + "</tr></thead><tbody>"
                + "".join("<tr>" + "".join(f"<td {cell}>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")

    out = (f'<section class="hero" style="background:linear-gradient(135deg,#1f2937,#7c3aed);color:#fff"><h1>🎚️ {esc(h1)}</h1>'
           '<p style="color:inherit;opacity:.95">Respuesta corta: sí, si ni tu tocadiscos ni tu amplificador incluyen uno. '
           'La señal de un tocadiscos es muy baja y necesita un previo de phono para llegar a nivel de línea. '
           'No hemos probado estos aparatos: comparamos fichas, páginas de especialistas y precios vistos en AliExpress.</p></section>')
    out += ('<h2>🔎 Por qué hace falta</h2>'
            f'<p>Según {src("zoco")}, la señal que sale de la cápsula puede ser 1.000 veces menor que la de un reproductor de CD. '
            'El previo de phono la amplifica hasta nivel de línea y aplica la curva RIAA, para que el sonido se parezca a la grabación original. '
            f'{src("cam")} añade que muchos amplificadores de alta fidelidad no permiten conectar un tocadiscos directamente. '
            f'Y hay tocadiscos con previo integrado, aunque según {src("avp")} suelen ser bastante básicos.</p>')
    rows = [
        ("Mi tocadiscos <b>trae previo integrado</b> (míralo en el manual)", "Normalmente <b>ninguno</b>: ya sale a nivel de línea. Va a una entrada de línea (AUX, CD…) del amplificador o a altavoces activos.", "–"),
        ("Mi tocadiscos <b>no lo trae</b> y mi amplificador <b>tiene entrada PHONO</b>", "<b>Ninguno</b>: conéctalo a esa entrada. Un previo externo solo sería una mejora opcional.", "–"),
        ("Sin previo en el tocadiscos y <b>sin entrada PHONO</b> (o con altavoces activos)", "<b>Un previo de phono externo.</b> Su salida va a una entrada de línea.", ""),
        ("Mi cápsula es <b>MM</b>", "Cualquiera de los tres modelos de abajo.", ""),
        ("Mi cápsula es <b>MC</b>", "Un previo que admita MC: de los tres, solo el Nobsound T1 lo indica en el anuncio.", ""),
        ("No sé qué cápsula tengo", "Mira el manual del tocadiscos o el nombre de la cápsula antes de comprar.", ""),
    ]
    ext = " / ".join(f'{link(by[k], esc(n))}' for k, n in (("t1", "T1"), ("x4", "X4"), ("p7", "P7")) if k in by)
    rows[2] = (rows[2][0], rows[2][1], ext)
    out += '<h2 id="elegir">🧭 Tengo esto, necesito esto</h2>' + table(("Tu caso", "Qué necesitas", "Ver"), rows)
    out += ('<h2>🧲 MM o MC</h2>'
            f'<p>Son los dos tipos de cápsula. Según {src("zoco")}, en la MM la aguja mueve un imán y en la MC actúa directamente sobre la bobina, y la MC tiene menor nivel de salida. '
            f'{src("cam")} explica que por eso la MC necesita más amplificación. Un previo solo para MM no sirve para una MC. '
            'Si dudas, el modelo MM/MC es la opción más segura, pero confirma la compatibilidad con tu cápsula.</p>')
    out += '<h2>📊 Comparativa</h2>' + table(("Modelo", "Cápsula", "Detalles", "Desde"), [
        (link(x, esc(x["name"])), esc(SPECS[x["key"]][0]), esc(SPECS[x["key"]][1]), eur(x))
        for x in sorted(its, key=lambda v: v["price_usd"])])
    out += f'<p class="note">Fuentes: {src("fosi")} y los anuncios de AliExpress.</p><h2>🛒 Dónde comprarlos</h2>'
    for x in sorted(its, key=lambda v: v["price_usd"]):
        _c, _d, good, skip, note = SPECS[x["key"]]
        u = esc(_url(x, settings))
        out += (f'<article class="deal-row"><a class="pic" rel="sponsored nofollow" target="_blank" href="{u}">'
                f'<img src="{esc(x["img"])}" alt="{esc(x["name"])}" loading="lazy" referrerpolicy="no-referrer" width="150" height="150"></a>'
                f'<div style="min-width:0"><a class="t" rel="sponsored nofollow" target="_blank" href="{u}">{esc(x["name"])}</a>'
                f'<p style="margin:6px 0"><strong>Para quién:</strong> {esc(good)}<br><strong>No te conviene si:</strong> {esc(skip)}</p>'
                f'<p class="note">{esc(note)}</p>'
                f'<div class="row-foot" style="flex-wrap:wrap;gap:8px"><span class="meta">{esc(x.get("store", ""))}</span><span class="price">{eur(x)}</span>'
                f'<a class="go-btn" rel="sponsored nofollow" target="_blank" href="{u}">Ver precio actual</a></div></div></article>')
    out += ('<h2>✅ Qué comprobar antes de pagar</h2><ul>'
            '<li><strong>El tipo de cápsula</strong> (MM o MC) y que el previo lo admite.</li>'
            '<li><strong>La opción elegida.</strong> En AliExpress el precio mostrado depende de la opción marcada: mira que incluye la fuente de alimentación y el enchufe correcto para España.</li>'
            '<li><strong>Los cables.</strong> Confirma si lleva cables RCA o si tendrás que comprarlos.</li>'
            '<li><strong>El vendedor.</strong> Mira sus valoraciones y las opiniones con fotos de esa variante.</li>'
            '<li><strong>El total.</strong> En algunos anuncios AliExpress avisa de que el IVA se añade al final: mira el importe en el último paso.</li>'
            '<li><strong>La devolución.</strong> Comprueba que admite devolución gratuita.</li></ul>')
    qa = [("¿Qué hace un previo de phono?", "Amplifica la señal muy baja del tocadiscos hasta nivel de línea y aplica la curva RIAA (Zococity)."),
          ("¿Todos los previos de phono llevan la curva RIAA?", "No necesariamente: Zococity avisa de que no todos cuentan con el estándar RIAA. Los tres modelos de esta guía lo indican en su ficha o en el título del anuncio, salvo el P7, del que no hemos visto la mención."),
          ("¿Puedo conectar el tocadiscos directamente a una entrada AUX?", "Si el tocadiscos no lleva previo, la señal es demasiado baja (Zococity: sin previo el sonido sería demasiado bajo). Necesitas un previo, o una entrada PHONO."),
          ("¿Habéis probado estos modelos?", "No. Esta guía compara fichas, páginas de especialistas y los anuncios de AliExpress.")]
    out += '<h2>❓ Preguntas frecuentes</h2>' + "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in qa)
    ck = min((x["checked"] for x in its), default="")
    d = f"{ck[8:10]}.{ck[5:7]}.{ck[:4]}" if ck else ""
    out += (f'<p style="opacity:.75;font-size:.9rem">Precios vistos el {d} en dólares y convertidos a euros de forma aproximada, sin contar posibles impuestos; pueden cambiar. '
            'Los enlaces a AliExpress son de afiliado: si compras, recibimos una pequeña comisión sin coste para ti.</p>'
            '<p style="text-align:center;font-weight:700"><a href="/es/niche/audio.html?slot=guide_phono">Más ofertas de audio →</a> · '
            '<a href="/es/audio-setup?slot=guide_phono">Herramienta: ¿qué te falta en tu equipo?</a></p>')
    return out


def schema(settings: dict, money) -> dict:
    h1, _, meta = titles(settings, money)
    return {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": meta, "datePublished": "2026-12-29",
            "dateModified": date.today().isoformat(), "inLanguage": "es", "image": items(settings)[0]["img"],
            "author": {"@type": "Organization", "name": "dealim.net"}}


def banner(settings: dict) -> str:
    return "" if not ready(settings) else (
        f'<a href="/es/guide/{SLUG}.html?slot=phono_niche" style="display:block;margin:16px 0;padding:14px 18px;border-radius:14px;'
        'background:linear-gradient(90deg,#1f2937,#7c3aed);color:#fff;font-weight:700;text-decoration:none">🎚️ ¿Necesito un previo de phono para mi tocadiscos? Guía y 3 modelos →</a>')
