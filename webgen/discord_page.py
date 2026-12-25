"""/es/discord and /en/discord: the Discord app (cloudflare/scheduler-worker.js). Built only when settings.json has discord_app_id (Ash, 25.12.2026)."""
import html

P = {
    "en": {"title": "AliExpress Price & Coupon Bot for Discord (Free)", "meta": "Free Discord app: paste an AliExpress link and get the price we've seen, a coupon that fits and a buy link. Optional: 1–2 deals a day in your server, on one topic.",
           "h1": "🔎 AliExpress price check inside Discord", "lead": "Paste a product link and get the price we've seen, a coupon that fits when there is one, and a buy link. Works in your server, or everywhere if you add it to your own account.",
           "add": "➕ Add to Discord", "how": "What it does",
           "c": [("/check <link>", "price we've seen, matching coupon and a buy link"), ("/audio", "what you need to connect your audio gear: DAC, amp, cables and total price"), ("Right-click a message → Apps → Check AliExpress price", "checks the link someone posted; only you see the answer"),
                 ("/deals start", "server managers: 1 or 2 deals a day in this channel, on one topic"), ("/deals stop", "stops the daily deals")],
           "langs": "Answers in English, Spanish, Portuguese and Hebrew, by your Discord language.",
           "faq": "Questions", "qa": [("What does it cost?", "Nothing. The links are affiliate links: when someone buys, dealim.net may earn a commission from the store. The buyer pays no extra."),
                                      ("Does it read our messages?", "No. It only receives the commands people run on it, and the one message someone chooses to check."),
                                      ("Can it get spammy?", "It posts nothing until a server manager turns daily deals on, then 2 a day at most, never the same product twice within 30 days. It never sends private messages on its own."),
                                      ("What do you store? (privacy)", "For a channel with daily deals: the channel ID, language, topic, deals per day, and which products were posted. It is deleted when you run /deals stop, or when the bot can no longer post there. Checked links are not stored. Links carry a fixed code that says \"from the Discord bot\", with nothing about you, your server or your messages.")]},
    "es": {"title": "Bot de precios y cupones de AliExpress para Discord (gratis)", "meta": "App gratis para Discord: pega un enlace de AliExpress y recibe el precio visto, un cupón que encaje y un enlace de compra. Opcional: 1–2 ofertas al día en tu servidor.",
           "h1": "🔎 Comprueba precios de AliExpress sin salir de Discord", "lead": "Pega el enlace de un producto y recibe el precio que hemos visto, un cupón que encaje si lo hay y un enlace de compra. Funciona en tu servidor, o en todas partes si la añades a tu cuenta.",
           "add": "➕ Añadir a Discord", "how": "Qué hace",
           "c": [("/check <enlace>", "precio visto, cupón que encaja y enlace de compra"), ("/audio", "qué necesitas para conectar tu equipo de audio: DAC, ampli, cables y total"), ("Clic derecho en un mensaje → Aplicaciones → Check AliExpress price", "comprueba el enlace que ha puesto otra persona; la respuesta solo la ves tú"),
                 ("/deals start", "administradores: 1 o 2 ofertas al día en este canal, de un solo tema"), ("/deals stop", "para las ofertas diarias")],
           "langs": "Responde en español, inglés, portugués y hebreo, según el idioma de tu Discord.",
           "faq": "Preguntas", "qa": [("¿Cuánto cuesta?", "Nada. Los enlaces son de afiliado: si alguien compra, dealim.net puede recibir una comisión de la tienda. Quien compra no paga más."),
                                      ("¿Lee nuestros mensajes?", "No. Solo recibe los comandos que se le envían y el mensaje concreto que alguien decide comprobar."),
                                      ("¿Puede ser demasiado?", "No publica nada hasta que un administrador activa las ofertas diarias. Después, 2 al día como máximo, y ningún producto se repite en 30 días. Nunca envía mensajes privados por su cuenta."),
                                      ("¿Qué guardáis? (privacidad)", "Para un canal con ofertas diarias: el ID del canal, el idioma, el tema, las ofertas al día y qué productos se publicaron. Se borra con /deals stop o cuando el bot ya no puede publicar ahí. Los enlaces comprobados no se guardan. Los enlaces llevan un código fijo que solo dice «desde el bot de Discord», sin nada sobre ti, tu servidor o tus mensajes.")]},
}


def body(lang: str, app_id: str) -> str:
    e, t = html.escape, P[lang]
    code = 'style="direction:ltr;background:#f1f3f8;padding:2px 8px;border-radius:6px"'
    return (f'<section class="hero"><h1>{e(t["h1"])}</h1><p>{e(t["lead"])}</p>'
            f'<p><a class="btn main" rel="noopener" href="https://discord.com/oauth2/authorize?client_id={e(app_id)}">{e(t["add"])}</a></p></section>'
            f'<h2>{e(t["how"])}</h2><ul>{"".join(f"<li><code {code}>{e(a)}</code> – {e(b)}</li>" for a, b in t["c"])}</ul><p>{e(t["langs"])}</p>'
            f'<h2>{e(t["faq"])}</h2>' + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in t["qa"]))


def schema(lang: str) -> dict:
    t = P[lang]
    return {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": t["title"], "description": t["meta"],
            "applicationCategory": "UtilitiesApplication", "operatingSystem": "Discord", "url": f"https://dealim.net/{lang}/discord",
            "inLanguage": lang, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
