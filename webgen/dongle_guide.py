"""Guide (31.12.2026): 'Mi móvil no tiene jack: ¿qué dongle DAC USB-C compro?', Spanish only.

Topic: Search Console had one query in 28 days, so (rule 2ג) a narrow Spanish buying question was chosen; Spanish media answer it
(Xataka Android). Products are hand-picked from settings "audiophile_picks" and follow the COMMISSION RULE: shown only with comm_ok
(SiteStripe 'direct link' line read in Chrome on 31.12.2026: FC3 9%, FC4 9%, Jr. Macaron 8%, RU3 7%).
Specs come from the makers' spec pages and reviews listed in SRC; nothing here was tested by us.
"""
import html
import urllib.parse
from datetime import date

SLUG = "movil-sin-jack-dongle-dac-usb-c"
SUBID = "es_guide_dongle"
IDS = {"fc3": "1005012324523951", "mac": "1005012129626510", "fc4": "1005009094595686", "ru3": "1005010225390226"}

SRC = {
    "xa1": ("Xataka Android: adaptador USB-C para auriculares con cable", "https://www.xatakandroid.com/gadgets-android/necesitaba-adaptador-para-usar-mis-auriculares-cable-no-sabia-cual-elegir-esto-fue-que-tuve-cuenta"),
    "xa2": ("Xataka Android: cómo elegir un adaptador USB-C", "https://www.xatakandroid.com/gadgets-android/exprime-sonido-tu-android-adaptador-usb-c-que-hay-que-tener-cuenta-para-elegirlo"),
    "fc3": ("ficha de HiBy FC3", "https://store.hiby.com/pages/hiby-fc3-specifications"),
    "fc4": ("ficha de HiBy FC4", "https://store.hiby.com/pages/fc4-specs"),
    "mac": ("Pragmatic Audio: análisis del Jr. Macaron", "https://www.pragmaticaudio.com/reviews/2024/12/ibasso-jr-macaron/"),
    "ru3": ("ficha de Cayin RU3 (Apos Audio)", "https://apos.audio/products/cayin-ru3-portable-usb-dac-amp"),
}

# key -> (outputs, power/level as stated by the source, other facts, good for, skip if, note)
SPECS = {
    "fc3": ("3,5 mm", "El fabricante no publica la potencia en su ficha (el título del anuncio habla de 112 mW)",
            "Chip ES9281PRO, DSD128, botones de volumen, 9,1 g, no admite el mando integrado en el cable",
            "Quien solo quiere recuperar el jack del móvil con unos auriculares intraurales normales.",
            "Tus auriculares tienen conector balanceado de 4,4 mm, o son de alta impedancia.",
            "Fuente: ficha de HiBy. Es el más barato de los cuatro."),
    "mac": ("3,5 mm y 4,4 mm", "3,5 mm: 1,65 Vrms a 32 Ω y 2,0 Vrms a 300 Ω. 4,4 mm: 2,6 Vrms a 32 Ω y 4,0 Vrms a 300 Ω",
            "Doble CS43131, PCM hasta 32 bit/384 kHz, DSD256 nativo, 16 g",
            "Quien quiere salida balanceada y buenas cifras con poco dinero.",
            "Necesitas pantalla o ecualizador integrado.",
            "Fuente: Pragmatic Audio. Esa página no da potencia en mW. En Android, la app UAC de iBasso permite cambiar filtros y ganancia, según el mismo análisis; en iOS y macOS se usan los botones de volumen."),
    "fc4": ("3,5 mm y 4,4 mm", "3,5 mm: 110 mW a 32 Ω. 4,4 mm: 340 mW a 32 Ω",
            "Dos ES9219, PCM hasta 768 kHz/32 bit, DSD256 nativo, botones de volumen, 21,7 g",
            "Quien tiene auriculares con cable balanceado de 4,4 mm o quiere más margen de potencia.",
            "Solo vas a usar unos intraurales sencillos con jack de 3,5 mm: te basta uno más barato.",
            "Fuente: ficha de HiBy. La ficha solo da potencia a 32 Ω."),
    "ru3": ("3,5 mm y 4,4 mm", "3,5 mm: 180 mW + 180 mW a 32 Ω. 4,4 mm: 560 mW + 560 mW a 32 Ω (modo Hyper, THD+N ≤ 1 %)",
            "ES9069Q, PCM hasta 768 kHz/32 bit, DSD512 nativo, pantalla de 0,96 pulgadas, ecualizador paramétrico de 10 bandas, 24 g",
            "Quien quiere más potencia, pantalla y ecualizador, y no le importa pagar más.",
            "Buscas lo más barato o no necesitas ajustes.",
            "Fuente: Apos Audio, que reproduce la ficha del fabricante. La ficha solo da potencia a 32 Ω."),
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


H1 = "Mi móvil no tiene jack: ¿qué dongle DAC USB-C compro? {n} modelos desde {lo} €"
TITLE = "Mi móvil no tiene jack: ¿qué dongle DAC USB-C compro? Guía y {n} modelos"
META = ("Cuándo necesitas un dongle con DAC, cuándo basta el más barato y cuándo importa la potencia. "
        "Cuatro modelos de AliExpress comparados con las cifras de sus fabricantes y una tabla: «tengo esto, necesito esto».")


def titles(settings: dict, money) -> tuple:
    its = items(settings)
    lo = min(x["price_usd"] for x in its)
    lo_txt = money(lo, "es").replace("<bdi>", "").replace("</bdi>", "").replace("€", "").replace("\xa0", "").strip()
    return H1.format(n=len(its), lo=lo_txt), TITLE.format(n=len(its)), META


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

    names = {"fc3": "FC3", "mac": "Jr. Macaron", "fc4": "FC4", "ru3": "RU3"}
    allv = " / ".join(link(by[k], names[k]) for k in ("fc3", "mac", "fc4", "ru3") if k in by)
    bal = " / ".join(link(by[k], names[k]) for k in ("mac", "fc4", "ru3") if k in by)
    pw = " / ".join(link(by[k], names[k]) for k in ("ru3", "fc4", "mac") if k in by)
    out = (f'<section class="hero" style="background:linear-gradient(135deg,#0f172a,#0e7490);color:#fff"><h1>🔌 {esc(h1)}</h1>'
           '<p style="color:inherit;opacity:.95">Respuesta corta: si tus auriculares son con cable y tu móvil no tiene jack, necesitas un adaptador con DAC; '
           'para unos intraurales normales basta el más barato, y la potencia solo importa con auriculares exigentes. '
           'No hemos probado estos aparatos: comparamos las cifras de los fabricantes, análisis de terceros y precios vistos en AliExpress.</p></section>')
    out += ('<h2>🔎 Por qué hace falta</h2>'
            f'<p>Según {src("xa1")}, los móviles recientes de Samsung, Xiaomi, Apple y Google no suelen tener salida analógica, y casi ninguno admite '
            'el modo analógico por USB-C, así que lo recomendable es un adaptador con DAC. '
            f'El mismo artículo resume tres opciones: auriculares USB-C con DAC incorporado, un dongle con DAC (pequeño) o un DAC externo si buscas la máxima calidad. '
            'Esta guía trata la segunda. Si tus auriculares son Bluetooth no necesitas nada de esto, según '
            f'{src("xa2")}.</p>')
    rows = [
        ("Mi móvil <b>tiene jack de 3,5 mm</b>", "<b>Nada.</b> Conecta los auriculares directamente.", "–"),
        ("Sin jack, <b>auriculares intraurales normales</b> con conector de 3,5 mm, uso en el móvil",
         f"Un dongle sencillo. Según {src('xa2')}, hasta unos 50 ohmios los auriculares no suelen pedir mucha potencia.", allv),
        ("Mis auriculares o cable tienen <b>conector balanceado de 4,4 mm</b>", "Un dongle con salida de 4,4 mm.", bal),
        ("Auriculares de <b>150 a 300 ohmios</b> o de baja sensibilidad", f"Un modelo con más potencia y salida balanceada ({src('xa2')}). Los fabricantes dan la potencia a 32 Ω: para 300 Ω solo el Jr. Macaron publica cifras (tensión de salida).", pw),
        ("Quiero <b>pantalla y ecualizador</b> en el propio aparato", "El Cayin RU3 los incluye.", link(by["ru3"], "RU3") if "ru3" in by else "–"),
        ("Mis auriculares son <b>Bluetooth</b>", "Ninguno: no necesitas DAC externo.", "–"),
    ]
    out += '<h2 id="elegir">🧭 Tengo esto, necesito esto</h2>' + table(("Tu caso", "Qué necesitas", "Ver"), rows)
    out += ('<h2>🔋 Qué mirar al elegir</h2><ul>'
            f'<li><strong>Impedancia de tus auriculares.</strong> {src("xa2")} indica que los de 150 o 300 ohmios necesitan un adaptador con potencia suficiente.</li>'
            '<li><strong>Conector.</strong> El 4,4 mm es balanceado: más señal para auriculares exigentes, pero solo sirve si tus auriculares o tu cable lo tienen.</li>'
            '<li><strong>Batería.</strong> Los dongles que se alimentan del móvil gastan su batería, según el mismo artículo.</li>'
            '<li><strong>Volumen.</strong> Los cuatro modelos tienen botones de volumen físicos, según sus fichas y análisis.</li>'
            '<li><strong>Compatibilidad.</strong> Son USB-C; confirma que tu móvil admite audio USB y pregunta al vendedor si dudas.</li></ul>')
    out += '<h2>📊 Comparativa</h2>' + table(("Modelo", "Salidas", "Potencia o nivel (según el fabricante)", "Otros datos", "Desde"), [
        (link(x, esc(x["name"])), esc(SPECS[x["key"]][0]), esc(SPECS[x["key"]][1]), esc(SPECS[x["key"]][2]), eur(x))
        for x in sorted(its, key=lambda v: v["price_usd"])])
    out += (f'<p class="note">Fuentes: {src("fc3")}, {src("fc4")}, {src("mac")}, {src("ru3")}. '
            'Las cifras de potencia de fabricantes distintos no se pueden comparar al milímetro: cada uno mide con sus condiciones.</p>'
            '<h2>🛒 Dónde comprarlos</h2>')
    for x in sorted(its, key=lambda v: v["price_usd"]):
        _o, _p, _d, good, skip, note = SPECS[x["key"]]
        u = esc(_url(x, settings))
        out += (f'<article class="deal-row"><a class="pic" rel="sponsored nofollow" target="_blank" href="{u}">'
                f'<img src="{esc(x["img"])}" alt="{esc(x["name"])}" loading="lazy" referrerpolicy="no-referrer" width="150" height="150"></a>'
                f'<div style="min-width:0"><a class="t" rel="sponsored nofollow" target="_blank" href="{u}">{esc(x["name"])}</a>'
                f'<p style="margin:6px 0"><strong>Para quién:</strong> {esc(good)}<br><strong>No te conviene si:</strong> {esc(skip)}</p>'
                f'<p class="note">{esc(note)}</p>'
                f'<div class="row-foot" style="flex-wrap:wrap;gap:8px"><span class="meta">{esc(x.get("store", ""))}</span><span class="price">{eur(x)}</span>'
                f'<a class="go-btn" rel="sponsored nofollow" target="_blank" href="{u}">Ver precio actual</a></div></div></article>')
    out += ('<h2>✅ Qué comprobar antes de pagar</h2><ul>'
            '<li><strong>La opción elegida.</strong> En AliExpress el precio mostrado depende del color y la variante marcados.</li>'
            '<li><strong>El cable.</strong> Mira qué cables USB-C o USB-A incluye la caja y si tu móvil necesita otro.</li>'
            '<li><strong>Tus auriculares.</strong> Comprueba el conector (3,5 o 4,4 mm) y su impedancia en la ficha.</li>'
            '<li><strong>El vendedor.</strong> Mira sus valoraciones y las opiniones con fotos de esa variante.</li>'
            '<li><strong>El total.</strong> En algunos anuncios AliExpress avisa de que el IVA se añade al final: mira el importe en el último paso.</li>'
            '<li><strong>La devolución.</strong> Comprueba que admite devolución gratuita.</li></ul>')
    qa = [("¿Qué hace un dongle con DAC?", "Convierte el audio digital que sale por el USB-C del móvil en señal analógica y la amplifica para unos auriculares con cable."),
          ("¿Vale cualquier adaptador USB-C a jack?", f"Según {SRC['xa1'][0]}, los móviles recientes suelen necesitar un adaptador con DAC propio; uno sin DAC solo funciona si el móvil tiene salida analógica, algo poco habitual."),
          ("¿Necesito 4,4 mm?", "Solo si tus auriculares o tu cable tienen ese conector. Con un jack normal de 3,5 mm basta la salida de 3,5 mm."),
          ("¿Gastan batería del móvil?", "Los dongles que se alimentan del móvil, sí, según Xataka Android. No hemos medido cuánta."),
          ("¿Habéis probado estos modelos?", "No. Esta guía compara las cifras de los fabricantes, análisis de terceros y los anuncios de AliExpress.")]
    out += '<h2>❓ Preguntas frecuentes</h2>' + "".join(f"<h3>{esc(q)}</h3><p>{a}</p>" for q, a in qa)
    ck = min((x["checked"] for x in its), default="")
    d = f"{ck[8:10]}.{ck[5:7]}.{ck[:4]}" if ck else ""
    out += (f'<p style="opacity:.75;font-size:.9rem">Precios vistos el {d} en dólares y convertidos a euros de forma aproximada, sin contar posibles impuestos; pueden cambiar. '
            'Los enlaces a AliExpress son de afiliado: si compras, recibimos una pequeña comisión sin coste para ti.</p>'
            '<p style="text-align:center;font-weight:700"><a href="/es/niche/audio.html?slot=guide_dongle">Más ofertas de audio →</a> · '
            '<a href="/es/audio-setup?slot=guide_dongle">Herramienta: ¿qué te falta en tu equipo?</a></p>')
    return out


def schema(settings: dict, money) -> dict:
    h1, _, meta = titles(settings, money)
    return {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": meta, "datePublished": "2026-12-31",
            "dateModified": date.today().isoformat(), "inLanguage": "es", "image": items(settings)[0]["img"],
            "author": {"@type": "Organization", "name": "dealim.net"}}


def banner(settings: dict) -> str:
    return "" if not ready(settings) else (
        f'<a href="/es/guide/{SLUG}.html?slot=dongle_niche" style="display:block;margin:16px 0;padding:14px 18px;border-radius:14px;'
        'background:linear-gradient(90deg,#0f172a,#0e7490);color:#fff;font-weight:700;text-decoration:none">🔌 Mi móvil no tiene jack: ¿qué dongle DAC USB-C compro? →</a>')
