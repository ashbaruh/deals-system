"""Guide (28.12.2026): Mirabox N4 Pro vs Ajazz AKP05E and other Stream Deck + alternatives, es + en.

Topic chosen from Search Console (3 months): query 'mirabox n4pro', pos 26, 1 impression, shown with /en/niche/tech, plus 6 impressions
(pos 31-41) of two old /es/deal/ pages of the Ajazz AKP05 that no longer exist (they now redirect here, see REDIRECTS).
Products are hand-picked (settings "deck_guide_picks") and follow the COMMISSION RULE exactly like mouse_guide: shown only while the
id is in settings "manual_checks". Facts come from SRC; nothing here was tested by us.
"""
import html
import urllib.parse
from datetime import date

SLUG = "mirabox-n4-pro-ajazz-akp05-stream-deck-plus"
OLD_DEALS = ("ajazz-akp05-mechanical-macro-keyboard-multi-function-desktop-9629877359",
             "super-sale-ajazz-akp05-mechanical-macro-keyboard-multifuncti-2845697756")
REDIRECTS = "".join(f"/es/deal/{o}{x} /es/guide/{SLUG} 301\n" for o in OLD_DEALS for x in ("", ".html"))

SRC = {
    "mira": ("Mirabox", "https://mirabox.net/products/mirabox-stream-dock-n4-pro"),
    "fix": ("Mirabox", "https://mirabox.net/blogs/tutorial/how-to-fix-stream-dock-connection-issues"),
    "ocuk": ("Overclockers UK", "https://forums.overclockers.co.uk/threads/2025-mirabox-n4-pro-stream-dock.19006967"),
    "sina": ("Sina", "https://zhongce.sina.com.cn/article/view/190370"),
    "linux": ("Linuxano", "https://linuxano.com/best-linux-compatible-stream-deck-alternatives/"),
    "pcg": ("PCGamesN", "https://www.pcgamesn.com/elgato-stream-deck-plus-review"),
    "ula": ("Ulanzi", "https://www.ulanzi.com/en-eu/products/d200x-creative-deck"),
    "fst": ("Fstoppers", "https://fstoppers.com/reviews/ulanzi-d200x-and-dial-review-can-they-improve-your-editing-workflow-900870"),
    "itc": ("ITC.ua", "https://itc.ua/en/articles/fifine-ampligame-d6-review-affordable-stream-deck-with-great-features-and-a-real-competitor-to-elgato/amp"),
}

# key -> LCD keys, knobs, touch strip, hub, sources. "?" = no source states it.
SPECS = {
    "n4pro": ("10", "4", "yes", "2 USB-A + 1 USB-C", ("mira", "ocuk")),
    "akp05e": ("10", "4", "yes", "3 USB", ("linux", "sina")),
    "d200x": ("14", "3", "no", "HDMI 4K/60, SD, microSD, USB-A, USB-C, audio", ("ula", "fst")),
    "d6": ("15", "0", "no", "?", ("itc",)),
    "akp03e": ("6", "3", "no", "?", ("linux",)),
    "d200": ("13", "0", "no", "?", ("linux",)),
}

T = {
    "es": {
        "h1": "Mirabox N4 Pro o Ajazz AKP05E: ¿cuál comprar? Precios en AliExpress y {n} alternativas al Stream Deck +",
        "title": "Mirabox N4 Pro o Ajazz AKP05: ¿cuál comprar? Precio y alternativas",
        "meta": "Mirabox N4 Pro (N4Pro) y Ajazz AKP05E frente al Stream Deck +: teclas, ruedas, software, Linux, puntos débiles y precio en AliExpress. "
                "Con una tabla para elegir.",
        "lead": "Respuesta corta: sobre el papel son casi iguales (10 teclas LCD, 4 ruedas y una barra táctil), así que elige por precio, stock y vendedor. "
                "Si no vas a usar las ruedas, no pagues por ellas: hay consolas de 13 o 15 teclas bastante más baratas. "
                "No hemos probado estos aparatos: comparamos fichas, reseñas publicadas y anuncios de AliExpress.",
        "h_tool": "¿Cuál te conviene?", "tool_head": ("Lo que quieres hacer", "Mira", "Precio visto", ""),
        "need": [("Subir y bajar volúmenes con ruedas y ver los niveles en una barra táctil", ("n4pro", "akp05e")),
                 ("Ruedas y, además, conectar pantalla, tarjetas SD y USB al portátil", ("d200x",)),
                 ("Cambiar de escena en OBS y lanzar sonidos, sin ruedas", ("d6",)),
                 ("Lo más barato para atajos de oficina o de edición", ("d200",)),
                 ("Poco espacio en la mesa, pero con alguna rueda", ("akp03e",))],
        "need_last": ("Uso Linux", "Lee antes el apartado de Linux", "Ninguno tiene soporte oficial"),
        "see": "Ver precio", "now": "Ver precio actual",
        "h_vs": "Mirabox N4 Pro, Ajazz AKP05 y Stream Deck +, cara a cara",
        "vs_head": ("", "Mirabox N4 Pro", "Ajazz AKP05 / AKP05E", "Elgato Stream Deck +"),
        "vs": [("Teclas LCD", "10", "10", "8"), ("Ruedas", "4, con anillo de luz RGB", "4", "4"),
               ("Barra táctil", "Sí, de 110 × 14 mm", "Sí, de 110 × 14 mm", "Sí"),
               ("Puertos USB extra", "2 USB-A y 1 USB-C", "3", "No indicado en las fuentes que leímos"),
               ("Tamaño", "137 × 123 mm de base, 395 g", "137 × 123 mm de base, 392 g", "137 × 140 mm de base"),
               ("Soporte", "Regulable de 0 a 60°", "Regulable, según el anuncio", "No regulable"),
               ("Sistemas", "Windows 7 de 64 bits o posterior, macOS 10.15 o posterior", "Windows y macOS", "Windows y macOS")],
        "vs_src": "Fuentes: ficha de {mira}, reseña de un usuario del AKP05 en {sina} (en chino), {linux} y análisis de {pcg}.",
        "same": "<h3>¿Son el mismo aparato con otra marca?</h3><p>No hemos encontrado ninguna fuente que lo confirme. Lo que sí se ve es que las medidas publicadas casi coinciden "
                "y que el mismo complemento de OpenDeck, un programa libre, controla las dos familias ({linux}). La diferencia visible son los anillos de luz de las ruedas del N4 Pro. "
                "Por eso no pagaríamos mucho más por uno que por otro.</p>",
        "h_weak": "Puntos débiles que conviene conocer",
        "weak": ["<b>El programa tiene que estar abierto.</b> Mirabox indica que, si la pantalla se ve pero no responde, compruebes que su software está en marcha ({fix}). "
                 "En el AKP05, sin el programa del PC solo aparece el fondo por defecto ({sina}).",
                 "<b>Las teclas no hacen clic.</b> Un comprador del N4 Pro cuenta que tienen recorrido, pero no un clic claro ({ocuk}). En cambio, le gustaron la barra táctil y el programa, muy parecido al de Elgato.",
                 "<b>Dudas sobre el instalador.</b> En ese mismo hilo, otro usuario menciona un aviso de «riskware» en un instalador. El comprador lo atribuye a un complemento de monitorización; el hilo no lo aclara. "
                 "Descarga el programa solo de la web oficial y pásale el antivirus.",
                 "<b>Los complementos de Elgato no están garantizados.</b> Algunos funcionan al copiarlos a mano, según la reseña de {sina}. Si dependes de uno concreto, compruébalo antes.",
                 "<b>Iconos propios.</b> Un comprador del AKP05E en AliExpress se queja de tener que editar archivos .json para poner los suyos."],
        "h_plus": "¿Cuándo compensa el Stream Deck + original?",
        "plus": "<p>Cuando el software es lo más importante. {pcg} le dio un 8/10 y destacó su programa como el mejor de su clase, aunque criticó que la barra táctil no vibre, que el soporte no se regule "
                "y que pocos complementos aprovechen las ruedas. Salió por unos 200 dólares.</p>",
        "h_cmp": "Comparativa de los modelos con enlace", "cmp_head": ("Modelo", "Precio visto", "Teclas LCD", "Ruedas", "Barra táctil", "Puertos extra"),
        "yes": "Sí", "no": "No", "?": "No indicado",
        "h_buy": "Dónde comprarlos", "who": "Para quién", "skip": "No te conviene si", "src": "Fuentes",
        "cards": {
            "n4pro": ("Quien mezcla audio, edita o emite en directo y quiere ruedas, teclas y barra táctil en un solo aparato.", "Solo necesitas botones: pagarías por ruedas que no usarás.",
                      "El mismo anuncio vende el N4, más barato, y el N4 Pro: elige «N4Pro White». El 28.12 quedaban 4 unidades y el negro estaba agotado."),
            "akp05e": ("Quien quiere lo mismo que ofrece el N4 Pro y prefiere comprar en la tienda de Ajazz.", "Quieres los anillos de luz en las ruedas o un catálogo grande de complementos.",
                       "Precio de la versión negra, en oferta. El 28.12 quedaban 3 unidades: si se agota, compara con el N4 Pro."),
            "d200x": ("Quien edita con portátil: además de 14 teclas y 3 ruedas, hace de base de conexión con HDMI, lector SD y carga.",
                      "Necesitas cambiar el ángulo de la pantalla: Fstoppers critica que sea fijo y que el texto cueste de leer desde algunos ángulos.",
                      "El anuncio reúne D200, D200H y D200X. Este precio es el del D200X. Pide Windows 10 o macOS 12 como mínimo y el programa Ulanzi Studio abierto."),
            "d6": ("Quien emite en directo y quiere 15 botones con imagen para escenas, sonidos y alertas.", "Quieres ruedas para el volumen: no tiene.",
                   "ITC.ua lo valora bien, pero dice que el programa es sencillo y que su tienda de complementos a veces falla al cargar."),
            "akp03e": ("Quien tiene poco sitio y quiere 6 teclas LCD, 3 botones normales y 3 ruedas.", "Usas muchos atajos: con 6 teclas LCD cambiarás de página a menudo.",
                       "El anuncio también muestra el AKP153E de 15 teclas, agotado el 28.12. Este precio es el del AKP03E."),
            "d200": ("Quien quiere empezar gastando poco: 13 teclas LCD para abrir programas, macros y OBS.", "Quieres ruedas: en este mismo anuncio las tiene el D200X.",
                     "Elige la opción «D200»; las demás cuestan más."),
        },
        "h_linux": "¿Funcionan en Linux?",
        "linux": "<p>Ningún fabricante de esta lista ofrece soporte oficial. Según {linux}, OpenDeck tiene complementos hechos por la comunidad para el N4 Pro, el AKP05E y el AKP03E, "
                 "y para el D200 hay herramientas no oficiales todavía jóvenes. Puede cambiar según el modelo exacto y el firmware.</p>",
        "h_check": "Qué comprobar antes de pagar",
        "check": ["<b>La opción elegida.</b> N4 y N4 Pro, o D200, D200H y D200X, comparten anuncio y cambian de precio.",
                  "<b>El stock y el color.</b> Quedan pocas unidades de los modelos con cuatro ruedas.",
                  "<b>Tu sistema.</b> Mira la versión mínima de Windows o macOS y, en un ordenador de empresa, si te dejan instalar el programa.",
                  "<b>El puerto.</b> Mirabox recomienda conectarlo directamente al ordenador y evitar concentradores USB ({fix}).",
                  "<b>El total con envío a España.</b> AliExpress avisa de que el IVA puede añadirse al final. Mira el importe en el último paso."],
        "h_faq": "Preguntas frecuentes",
        "faq": [("¿Qué diferencia hay entre el Mirabox N4 y el N4 Pro?", "Según la tabla de Mirabox, los dos tienen 10 teclas LCD, 4 ruedas y control táctil. El N4 Pro añade anillos de luz configurables en las ruedas y fondos animados a pantalla completa."),
                ("¿Sirve para algo más que emitir en directo?", "Sí. Se usan para abrir programas, controlar el volumen, lanzar macros o manejar programas de edición. Depende de los complementos de cada marca."),
                ("¿Lleva batería o Bluetooth?", "El N4 Pro se conecta por cable USB-C, de 1,5 m según la ficha."),
                ("¿Habéis probado estos aparatos?", "No. Esta guía compara fichas, reseñas publicadas y los anuncios de AliExpress.")],
        "foot": "Precios vistos el {d} en dólares y convertidos a euros de forma aproximada, sin contar posibles impuestos; varios son ofertas temporales y pueden cambiar. "
                "Los enlaces a AliExpress son de afiliado: si compras, recibimos una pequeña comisión sin coste para ti.",
        "more": "Más ofertas de tecnología →", "strip": "Mirabox N4 Pro o Ajazz AKP05: ¿cuál comprar? Alternativas al Stream Deck +",
    },
    "en": {
        "h1": "Mirabox N4 Pro or Ajazz AKP05E: which to buy? AliExpress prices and {n} Stream Deck + alternatives",
        "title": "Mirabox N4 Pro or Ajazz AKP05: which to buy? Price and alternatives",
        "meta": "Mirabox N4 Pro (N4Pro) and Ajazz AKP05E vs the Stream Deck +: keys, dials, software, Linux, weak points and AliExpress prices, with a table to help you choose.",
        "lead": "Short answer: on paper they are nearly the same (10 LCD keys, 4 dials and a touch bar), so choose by price, stock and seller. "
                "If you will not use the dials, do not pay for them: decks with 13 or 15 keys cost a lot less. "
                "We have not tested these devices: we compare spec sheets, published reviews and AliExpress listings.",
        "h_tool": "Which one suits you?", "tool_head": ("What you want to do", "Look at", "Price seen", ""),
        "need": [("Adjust volumes with dials and see levels on a touch bar", ("n4pro", "akp05e")),
                 ("Dials, plus a screen, SD cards and USB for your laptop", ("d200x",)),
                 ("Switch OBS scenes and play sounds, no dials", ("d6",)),
                 ("The cheapest way to get office or editing shortcuts", ("d200",)),
                 ("Little desk space, but with some dials", ("akp03e",))],
        "need_last": ("I use Linux", "Read the Linux section first", "None has official support"),
        "see": "See price", "now": "See current price",
        "h_vs": "Mirabox N4 Pro, Ajazz AKP05 and Stream Deck + side by side",
        "vs_head": ("", "Mirabox N4 Pro", "Ajazz AKP05 / AKP05E", "Elgato Stream Deck +"),
        "vs": [("LCD keys", "10", "10", "8"), ("Dials", "4, with RGB light rings", "4", "4"),
               ("Touch bar", "Yes, 110 × 14 mm", "Yes, 110 × 14 mm", "Yes"),
               ("Extra USB ports", "2 USB-A and 1 USB-C", "3", "Not stated in the sources we read"),
               ("Size", "137 × 123 mm footprint, 395 g", "137 × 123 mm footprint, 392 g", "137 × 140 mm footprint"),
               ("Stand", "Adjustable, 0–60°", "Adjustable, per the listing", "Not adjustable"),
               ("Systems", "Windows 7 64-bit or later, macOS 10.15 or later", "Windows and macOS", "Windows and macOS")],
        "vs_src": "Sources: {mira} spec sheet, a user review of the AKP05 on {sina} (in Chinese), {linux} and the {pcg} review.",
        "same": "<h3>Are they the same device under another brand?</h3><p>We found no source that confirms it. What we can see is that the published measurements are almost identical "
                "and that one plugin for OpenDeck, a free program, drives both families ({linux}). The visible difference is the light rings around the N4 Pro dials. "
                "So we would not pay much more for one than for the other.</p>",
        "h_weak": "Weak points to know about",
        "weak": ["<b>The program has to be running.</b> If the screen is on but does not respond, Mirabox says to check that its software is running ({fix}). "
                 "On the AKP05, only the default wallpaper shows without the PC program ({sina}).",
                 "<b>The keys do not click.</b> An N4 Pro owner says they have travel but no real click ({ocuk}). He did like the touch bar and the program, which he finds very close to Elgato's.",
                 "<b>Doubts about the installer.</b> In the same thread another user mentions a “riskware” warning for an installer. The owner puts it down to a monitoring plugin; the thread does not settle it. "
                 "Download the program only from the official site and scan it.",
                 "<b>Elgato plugins are not guaranteed.</b> Some work when copied by hand, according to the {sina} review. If you depend on one, check first.",
                 "<b>Custom icons.</b> An AKP05E buyer on AliExpress complains about having to edit .json files to use his own."],
        "h_plus": "When is the original Stream Deck + worth it?",
        "plus": "<p>When software matters most. {pcg} gave it 8/10 and called its software best in class, but criticised the lack of haptics on the touch bar, the fixed stand "
                "and how few plugins make use of the dials. It launched at about $200.</p>",
        "h_cmp": "Comparison of the linked models", "cmp_head": ("Model", "Price seen", "LCD keys", "Dials", "Touch bar", "Extra ports"),
        "yes": "Yes", "no": "No", "?": "Not stated",
        "h_buy": "Where to buy them", "who": "Good for", "skip": "Skip it if", "src": "Sources",
        "cards": {
            "n4pro": ("Anyone who mixes audio, edits or streams and wants dials, keys and a touch bar in one device.", "You only need buttons: you would pay for dials you will not use.",
                      "The same listing sells the cheaper N4 and the N4 Pro: choose “N4Pro White”. On 28 December 4 were left and black was sold out."),
            "akp05e": ("Anyone who wants what the N4 Pro offers and prefers to buy from Ajazz's own store.", "You want light rings on the dials or a large plugin catalogue.",
                       "Price of the black version, on sale. On 28 December 3 were left: if it sells out, compare with the N4 Pro."),
            "d200x": ("Laptop editors: besides 14 keys and 3 dials it is a dock with HDMI, an SD reader and charging.",
                      "You need to change the screen angle: Fstoppers criticises the fixed angle and text that is hard to read from some positions.",
                      "The listing groups the D200, D200H and D200X. This is the D200X price. It needs at least Windows 10 or macOS 12, with Ulanzi Studio running."),
            "d6": ("Streamers who want 15 picture buttons for scenes, sounds and alerts.", "You want dials for volume: it has none.",
                   "ITC.ua rates it well, but says the program is basic and its plugin store sometimes fails to load."),
            "akp03e": ("Small desks: 6 LCD keys, 3 plain buttons and 3 dials.", "You use many shortcuts: with 6 LCD keys you will switch pages often.",
                       "The listing also shows the 15-key AKP153E, sold out on 28 December. This is the AKP03E price."),
            "d200": ("Starting out on a small budget: 13 LCD keys for apps, macros and OBS.", "You want dials: in this same listing, the D200X has them.",
                     "Choose the “D200” option; the others cost more."),
        },
        "h_linux": "Do they work on Linux?",
        "linux": "<p>No maker on this list offers official support. According to {linux}, OpenDeck has community plugins for the N4 Pro, AKP05E and AKP03E, "
                 "and the D200 has unofficial tools that are still young. It can vary with the exact model and firmware.</p>",
        "h_check": "What to check before paying",
        "check": ["<b>The option you picked.</b> N4 and N4 Pro, or D200, D200H and D200X, share a listing and differ in price.",
                  "<b>Stock and colour.</b> Few units are left of the four-dial models.",
                  "<b>Your system.</b> Check the minimum Windows or macOS version and, on a work computer, whether you may install the program.",
                  "<b>The port.</b> Mirabox recommends plugging it straight into the computer and avoiding USB hubs ({fix}).",
                  "<b>The total with delivery.</b> AliExpress warns that tax may be added at the end. Check the amount in the last step."],
        "h_faq": "Frequently asked questions",
        "faq": [("What is the difference between the Mirabox N4 and N4 Pro?", "Per Mirabox's own table, both have 10 LCD keys, 4 dials and touch control. The N4 Pro adds customisable light rings on the dials and full-screen animated backgrounds."),
                ("Is it useful for anything besides streaming?", "Yes. People use them to open apps, control volume, run macros or drive editing software. It depends on each brand's plugins."),
                ("Does it have a battery or Bluetooth?", "The N4 Pro connects with a USB-C cable, 1.5 m long per the spec sheet."),
                ("Have you tested these devices?", "No. This guide compares spec sheets, published reviews and AliExpress listings.")],
        "foot": "Prices seen on {d}, before any taxes; several are temporary offers and can change. "
                "AliExpress links are affiliate links: if you buy, we receive a small commission at no cost to you.",
        "more": "More tech deals →", "strip": "Mirabox N4 Pro or Ajazz AKP05: which to buy? Stream Deck + alternatives",
    },
}


def items(settings: dict) -> list:
    ok, dead = settings.get("manual_checks", {}), {p.split(":")[-1] for v in settings.get("dead_pids", {}).values() for p in v}
    return [x for x in settings.get("deck_guide_picks", []) if ok.get(x["id"]) and x["id"] not in dead and x["key"] in SPECS]


def ready(settings: dict) -> bool:
    """The headline names the four-dial models, so at least one of them must be on sale."""
    its = items(settings)
    return len(its) >= 3 and any(x["key"] in ("n4pro", "akp05e") for x in its)


def h1(lang: str, settings: dict) -> str:
    return T[lang]["h1"].format(n=len([x for x in items(settings) if x["key"] not in ("n4pro", "akp05e")]))


def _url(x: dict, lang: str, settings: dict) -> str:
    base = settings.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
    return base + "?ulp=" + urllib.parse.quote("https://www.aliexpress.com/item/" + x["id"] + ".html", safe="") + f"&subid={lang}_guide_deck"


def body(lang: str, settings: dict, money) -> str:
    esc, t, its = html.escape, T[lang], items(settings)
    by = {x["key"]: x for x in its}
    links = {k: f'<a href="{u}" rel="nofollow noopener" target="_blank">{esc(n)}</a>' for k, (n, u) in SRC.items()}
    price = lambda x: f'<span style="white-space:nowrap">{money(x["price_usd"], lang)}</span>'
    buy = lambda x, txt: f'<a rel="sponsored nofollow" target="_blank" style="text-decoration:underline" href="{esc(_url(x, lang, settings))}">{esc(txt)}</a>'
    cell = 'style="padding:7px 4px;border-bottom:1px solid #dfe7e5;text-align:start;vertical-align:top"'

    def table(head, rows):
        return ('<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr>'
                + "".join(f"<th {cell}>{h}</th>" for h in head) + "</tr></thead><tbody>"
                + "".join("<tr>" + "".join(f"<td {cell}>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")

    out = (f'<section class="hero" style="background:linear-gradient(135deg,#0f172a,#0e7490);color:#fff"><h1>🎛️ {esc(h1(lang, settings))}</h1>'
           f'<p style="color:inherit;opacity:.95">{esc(t["lead"])}</p></section>')
    rows = [(esc(n), f'<b>{esc(by[k]["name"])}</b>', price(by[k]), buy(by[k], t["see"])) for n, ks in t["need"] for k in ks if k in by]
    rows.append((esc(t["need_last"][0]), f'<a href="#linux">{esc(t["need_last"][1])}</a>', "–", esc(t["need_last"][2])))
    out += f'<h2 id="elegir">🧭 {esc(t["h_tool"])}</h2>' + table(t["tool_head"], rows)
    out += (f'<h2>🔎 {esc(t["h_vs"])}</h2>' + table(t["vs_head"], [tuple(esc(c) for c in r) for r in t["vs"]])
            + f'<p class="note">{t["vs_src"].format(**links)}</p>' + t["same"].format(**links))
    out += f'<h2>⚠️ {esc(t["h_weak"])}</h2><ul>' + "".join(f"<li>{w.format(**links)}</li>" for w in t["weak"]) + "</ul>"
    out += f'<h2>{esc(t["h_plus"])}</h2>' + t["plus"].format(**links)
    yn = lambda v: esc(t.get(v, v))
    out += f'<h2>📊 {esc(t["h_cmp"])}</h2>' + table(t["cmp_head"], [
        (buy(x, x["name"]), price(x), SPECS[x["key"]][0], SPECS[x["key"]][1], yn(SPECS[x["key"]][2]), yn(SPECS[x["key"]][3])) for x in its])
    out += f'<h2>🛒 {esc(t["h_buy"])}</h2>'
    for x in its:
        good, skip, note = t["cards"][x["key"]]
        u = esc(_url(x, lang, settings))
        out += (f'<article class="deal-row"><a class="pic" rel="sponsored nofollow" target="_blank" href="{u}">'
                f'<img src="{esc(x["img"])}" alt="{esc(x["name"])}" loading="lazy" referrerpolicy="no-referrer" width="150" height="150"></a>'
                f'<div style="min-width:0"><a class="t" rel="sponsored nofollow" target="_blank" href="{u}">{esc(x["name"])}</a>'
                f'<p style="margin:6px 0"><strong>{t["who"]}:</strong> {esc(good)}<br><strong>{t["skip"]}:</strong> {esc(skip)}</p>'
                f'<p class="note">{esc(note)}</p><p class="note">{t["src"]}: {", ".join(links[k] for k in SPECS[x["key"]][4])}</p>'
                f'<div class="row-foot" style="flex-wrap:wrap;gap:8px"><span class="meta">{esc(x["store"])}</span><span class="price">{money(x["price_usd"], lang)}</span>'
                f'<a class="go-btn" rel="sponsored nofollow" target="_blank" href="{u}">{t["now"]}</a></div></div></article>')
    out += f'<h2 id="linux">🐧 {esc(t["h_linux"])}</h2>' + t["linux"].format(**links)
    out += f'<h2>✅ {esc(t["h_check"])}</h2><ul>' + "".join(f"<li>{w.format(**links)}</li>" for w in t["check"]) + "</ul>"
    out += f'<h2>❓ {esc(t["h_faq"])}</h2>' + "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in t["faq"])
    ck = min(x["checked"] for x in its)
    return out + (f'<p style="opacity:.75;font-size:.9rem">{esc(t["foot"].format(d=f"{ck[8:10]}.{ck[5:7]}.{ck[:4]}"))}</p>'
                  f'<p style="text-align:center;font-weight:700"><a href="/{lang}/niche/tech.html?slot=guide_deck">{esc(t["more"])}</a></p>')


def schema(lang: str, settings: dict) -> dict:
    return {"@context": "https://schema.org", "@type": "Article", "headline": h1(lang, settings), "description": T[lang]["meta"],
            "datePublished": "2026-12-28", "dateModified": date.today().isoformat(), "inLanguage": lang, "image": items(settings)[0]["img"],
            "author": {"@type": "Organization", "name": "dealim.net"}}


def banner(lang: str, slot: str, settings: dict) -> str:
    """Link from the tech and brands categories. /en/niche/tech is the page Google shows for the query."""
    if lang not in T or not ready(settings):
        return ""
    return (f'<a href="/{lang}/guide/{SLUG}.html?slot={slot}" style="display:block;margin:16px 0;padding:14px 18px;border-radius:14px;'
            f'background:linear-gradient(90deg,#0f172a,#0e7490);color:#fff;font-weight:700;text-decoration:none">🎛️ {html.escape(T[lang]["strip"])} →</a>')


def link_block(d: dict, lang: str, settings: dict) -> str:
    """Block for the deal pages of stream controllers."""
    t = (d.get("title") or "").lower()
    if lang not in T or not ready(settings) or not any(k in t for k in ("akp03", "akp05", "akp153", "stream controller", "mirabox")):
        return ""
    return (f'<p style="margin:18px 0;padding:14px 18px;border-radius:14px;background:#e6f6fa"><a href="/{lang}/guide/{SLUG}.html?slot=deal_deck" '
            f'style="font-weight:700">🎛️ {html.escape(T[lang]["strip"])} →</a></p>')
