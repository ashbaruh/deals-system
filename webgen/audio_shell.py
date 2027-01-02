"""Dealim Audio: the frame of the audio section (en/es) only. Header, footer, look. Addresses, titles, schema, canonical and hreflang are those of build.page().
The deals header, search, coupons and Telegram moved to a plain area in the footer; nothing floats over the tool (Ash, 29.12.2026).
The rest of the site, the Hebrew cable tool included, keeps build.page()."""
import html
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent / "audio_ui"
TOOL = (HERE / "tool.css").read_text(encoding="utf-8")
SHELL = (HERE / "shell.css").read_text(encoding="utf-8")
e = html.escape
# our own mark: a D whose bowl is two sound waves
MARK = '<svg viewBox="0 0 32 32" fill="none" stroke-linecap="round" aria-hidden="true"><path d="M6 5v22" stroke="#fff" stroke-width="4"/><path d="M12.5 9.5a7.2 7.2 0 0 1 0 13" stroke="#3fd0c9" stroke-width="3.4"/><path d="M16 4.6a13 13 0 0 1 0 22.8" stroke="#3fd0c9" stroke-width="3.4"/></svg>'
W = {
    "en": {"nav": [("tool", "Advisor"), ("guides", "Guides"), ("lib", "Example systems"), ("catalog", "Catalogue and sources")], "menu": "Menu", "lang": "Language", "search": "Search deals", "go": "Search",
           "ask": "What do you need from your sound?", "ld": "Pick one. A few taps, no account, and a reason for every answer.",
           "trust": [("Free, no sign-up", "No account, no email, nothing to install."), ("Not for sale", "No shop links in the advisor, and commissions never change a recommendation."), ("Sources shown", "Facts link to where we read them. What we could not verify is marked, not guessed."), ("It can say “don't buy”", "When a free step or what you own is enough, that is the answer.")],
           "about": "Dealim Audio is the independent audio section of Dealim, a deals site. Dealim earns commissions on some of its deal pages and in the separate cable finder. The advisor has no buy links, and commissions do not affect what it recommends. Below a result there is one separate link to our audio deals page, marked as affiliate.",
           "deals": "From Dealim, our deals site", "links": ["Today's deals", "Coupons", "Audio deals", "Telegram channel", "Check a product link", "How it works", "About"], "tag": "Separate tool, with affiliate links"},
    "es": {"nav": [("tool", "Asesor"), ("guides", "Guías"), ("lib", "Equipos de ejemplo"), ("catalog", "Catálogo y fuentes")], "menu": "Menú", "lang": "Idioma", "search": "Buscar ofertas", "go": "Buscar",
           "ask": "¿Qué necesitas de tu sonido?", "ld": "Elige una opción. Unos toques, sin cuenta y con un motivo en cada respuesta.",
           "trust": [("Gratis y sin registro", "Sin cuenta, sin correo y sin instalar nada."), ("No está en venta", "El asesor no lleva enlaces de tienda y ninguna comisión cambia una recomendación."), ("Fuentes a la vista", "Cada dato enlaza a donde lo leímos. Lo que no pudimos verificar se marca, no se adivina."), ("Puede decirte «no compres»", "Si basta con un paso gratis o con lo que tienes, esa es la respuesta.")],
           "about": "Dealim Audio es la sección de audio independiente de Dealim, una web de ofertas. Dealim cobra comisión en algunas de sus páginas de ofertas y en el buscador de cables, que va aparte. El asesor no lleva enlaces de compra y las comisiones no influyen en lo que recomienda. Debajo de un resultado hay un solo enlace aparte a nuestra página de ofertas de audio, marcado como de afiliado.",
           "deals": "De Dealim, nuestra web de ofertas", "links": ["Ofertas de hoy", "Cupones", "Ofertas de audio", "Canal de Telegram", "Comprobar un enlace", "Cómo funciona", "Sobre nosotros"], "tag": "Herramienta aparte, con enlaces de afiliado"},
}


def hero(lang, h1):
    w = W[lang]
    return f'<section class="hero"><h1>{e(h1)}</h1><p class="ask">{e(w["ask"])}</p><p class="ld">{e(w["ld"])}</p></section>'


def trust(lang):
    return '<ul class="tr">' + "".join(f"<li><b>{e(a)}</b>{e(b)}</li>" for a, b in W[lang]["trust"]) + "</ul>"


def make(b):
    """b = the globals of webgen/build.py. Returns page() with the same signature, for audio pages."""
    def page(lang, path, title, desc, body, alt_paths=None, schema=None, active="", top="", og_image="", hreflang_self=False, robots="max-image-preview:large", focus=None, no_he=False):
        from growth import pages as G
        from webgen import gear_pages as GP
        base, langs_, u, w, s = b["BASE"], b["LANGS"], b["UI"][lang], W[lang], b["LANGS"][lang]["strings"]
        alts = alt_paths or {l: path.replace(f"/{lang}/", f"/{l}/", 1) for l in langs_}
        hre = "".join(f'<link rel="alternate" hreflang="{l}" href="{base}{p}">' for l, p in alts.items() if not (no_he and l == "he")) + f'<link rel="alternate" hreflang="x-default" href="{base}{alts.get("en", path)}">'
        home = f"/{lang}/audio-setup"
        to = {"tool": home, "guides": "#guides", "lib": G.url(lang, "lib"), "catalog": GP.url(lang, "catalog")}
        here = path.removesuffix(".html")
        nav = "".join(f'<a href="{to[k]}"{" aria-current=page" if to[k] == here else ""}>{e(n)}</a>' for k, n in w["nav"])
        lg = lambda c: f'<nav class="agl{c}" aria-label="{e(w["lang"])}">' + "".join(f'<a class="{"on" if l == lang else ""}" href="{alts[l]}" hreflang="{l}" lang="{l}">{e(langs_[l]["name"])}</a>' for l in ("en", "es", "he")) + "</nav>"
        logo = f'<a class="al" href="{home}">{MARK}<span><b>Dealim</b> Audio</span></a>'
        tg = b["tg_url"](lang, "site")
        bot = f"https://t.me/{b['SETTINGS'].get('bot_username', 'dilim_deals_bot')}"
        n = w["links"]
        more = [(f"/{lang}/", n[0]), (f"/{lang}/coupons.html", n[1]), (f"/{lang}/niche/audio.html", n[2]), (tg, n[3]), (b["daily_url"](lang, "fab", "audio"), b["DAILY"][lang][3]), (bot, s.get("alert_cta", "Alerts")), (b["CHECKB"].url(lang, "footer"), n[4])] + \
               ([(f"/{lang}/bot.html", b["BOTP"][lang]["nav"])] if lang in b["BOTP"] else []) + [(f"/{lang}/how.html", s["how_title"]), (f"/{lang}/about.html", s.get("about_title", n[6]))]
        li = "".join(f'<li><a href="{e(h)}"{" rel=noopener" if h.startswith("http") else ""}>{e(t)}</a></li>' for h, t in more)
        body = body.replace('<div class="gscr">', '<div class="gscr" tabindex="0">')      # a wide table can be scrolled with the keyboard
        ld = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>' if schema else ""
        return b["clean_urls"](f"""<!doctype html><html lang="{lang}" dir="ltr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="p:domain_verify" content="1e16ad74537698ca877e7bbcb5a11d91"/><title>{e(title)}</title>
<meta name="robots" content="{robots}"><meta name="description" content="{e(desc)}"><link rel="canonical" href="{base}{path}">{hre}
<meta property="og:site_name" content="Dealim Audio"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{e(og_image)}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b1f3a"><link rel="preload" as="font" type="font/woff2" crossorigin href="/audio-ui/hanken-grotesk.woff2">
<style>{b["CSS"]}</style><style>{SHELL}</style>{ld}</head><body class="aud">
<header class="ah"><div class="wrap">{logo}<nav class="an" aria-label="Dealim Audio">{nav}</nav>{lg(" w")}<details class="am"><summary>{e(w["menu"])}</summary><div>{nav}{lg("")}</div></details></div></header>
{top}<main class="wrap">{body}</main>
<footer class="af"><div class="wrap"><div>{logo}<p>{e(w["about"])}</p><p>{e(s.get("not_store", ""))} {e(s["disclosure"])}</p></div>
<div><h2>{e(w["deals"])}</h2><form action="/{lang}/" role="search"><input name="q" type="search" placeholder="{e(w["search"])}" aria-label="{e(w["search"])}"><button type="submit">{e(w["go"])}</button></form><ul>{li}</ul></div></div></footer>
<script>document.querySelectorAll(".am a").forEach(function(a){{a.addEventListener("click",function(){{a.closest("details").open=false}})}})</script>{b["REF_JS"]}<script>try{{localStorage.setItem("lang","{lang}")}}catch(e){{}}</script></body></html>""")
    return page


def assets(out):
    d = out / "audio-ui"
    d.mkdir(exist_ok=True)
    for x in ("hanken-grotesk.woff2", "hanken-grotesk-LICENSE.txt"):
        shutil.copy(HERE / x, d / x)
