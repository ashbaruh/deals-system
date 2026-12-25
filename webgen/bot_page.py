"""/es/bot and /en/bot: 'free deals bot for your Telegram community' (Ash, 21.12.2026). Buttons carry language + topic."""
import html

BOT = "dilim_deals_bot"
ORDER = ["audio", "coffee", "tech", "home", "tools", "car", "pets", "sports", "fashion", "watch", "kids"]

P = {'en': {'title': 'Free AliExpress Deals Bot for Telegram Groups & Channels',
        'nav': 'Deals bot for your group',
        'meta': 'Add a free bot that posts 1–2 AliExpress deals a day in your Telegram group or channel, on one topic: audio, coffee, tech, tools, pets and more. Admins '
                'stay in control.',
        'h1': '🤖 A free deals bot for your Telegram group',
        'lead': '1–2 AliExpress deals a day, on one topic your members care about. You add it once; it does the rest.',
        'pick': 'Pick a topic and add it',
        'all': 'All topics',
        'hint': 'Telegram opens and asks which group to add the bot to. Then it confirms in the group, usually within 20 minutes.',
        'how': 'How it works',
        'steps': ['Press a topic above and choose your group. You need to be an admin.',
                  'The bot confirms the topic. It posts up to 2 deals a day, only in the daytime.',
                  'Change or stop it whenever you like with one command in the group.'],
        'cmds': 'Commands for admins',
        'c': [('/deals en coffee 1', 'language, topic, posts per day (1 or 2)'), ('/deals stop', 'stop posting')],
        'ex': 'What a post looks like',
        'was': 'was',
        'now': 'Now',
        'go': 'See the deal',
        'more': 'More deals',
        'aff': 'Affiliate link. Price can change.',
        'ex_note': 'A current deal, shown as the bot formats it.',
        'chan': 'For a channel',
        'chan_t': 'Add @dilim_deals_bot as an administrator with permission to post, then write this in the channel:',
        'faq': 'Questions',
        'qa': [('What does it cost?',
                'Nothing. The links are affiliate links: when someone buys, dealim.net may earn a commission from the store. The buyer pays no extra.'),
               ('Do I get part of the commission?', 'No. What you get is ready-made content for your community, free of charge.'),
               ('Does the bot read our messages?',
                "In a group it is a regular member with Telegram's privacy mode, so it only receives commands and service messages. If you make it an admin, Telegram "
                'sends it all messages; it ignores everything except its own commands and stores none of it.'),
               ('What do you store?',
                'The chat ID, language, topic, posts per day and which products were already posted, encrypted. Remove the bot and that record is deleted.'),
               ('Can it get spammy?', 'No more than 2 posts a day, and no product twice within 30 days.')]},
 'es': {'title': 'Bot gratis de ofertas de AliExpress para grupos y canales de Telegram',
        'nav': 'Bot de ofertas para tu grupo',
        'meta': 'Añade un bot gratis que publica 1–2 ofertas de AliExpress al día en tu grupo o canal de Telegram, de un solo tema: audio, café, móvil, herramientas, '
                'mascotas y más. Los administradores mandan.',
        'h1': '🤖 Un bot de ofertas gratis para tu grupo de Telegram',
        'lead': '1–2 ofertas de AliExpress al día, del tema que interesa a tu comunidad. Lo añades una vez y él hace el resto.',
        'pick': 'Elige un tema y añádelo',
        'all': 'Todos los temas',
        'hint': 'Se abre Telegram y te pregunta en qué grupo añadirlo. Después el bot lo confirma en el grupo, normalmente en unos 20 minutos.',
        'how': 'Cómo funciona',
        'steps': ['Pulsa un tema y elige tu grupo. Tienes que ser administrador.',
                  'El bot confirma el tema y publica como máximo 2 ofertas al día, solo de día.',
                  'Cámbialo o páralo cuando quieras con un comando en el grupo.'],
        'cmds': 'Comandos para administradores',
        'c': [('/deals es coffee 1', 'idioma, tema y ofertas al día (1 o 2)'), ('/deals stop', 'dejar de publicar')],
        'ex': 'Así se ve una publicación',
        'was': 'antes',
        'now': 'Ahora',
        'go': 'Ver oferta',
        'more': 'Más ofertas',
        'aff': 'Enlace de afiliado. El precio puede cambiar.',
        'ex_note': 'Una oferta actual, con el formato del bot.',
        'chan': 'Para un canal',
        'chan_t': 'Añade @dilim_deals_bot como administrador con permiso para publicar y escribe esto en el canal:',
        'faq': 'Preguntas',
        'qa': [('¿Cuánto cuesta?', 'Nada. Los enlaces son de afiliado: si alguien compra, dealim.net puede recibir una comisión de la tienda. Quien compra no paga más.'),
               ('¿Recibo parte de la comisión?', 'No. Lo que recibes es contenido listo para tu comunidad, gratis.'),
               ('¿El bot lee nuestros mensajes?',
                'En un grupo es un miembro normal con el modo de privacidad de Telegram: solo recibe comandos y mensajes de servicio. Si lo haces administrador, '
                'Telegram le envía todos los mensajes; ignora todo salvo sus comandos y no guarda nada.'),
               ('¿Qué guardáis?',
                'El ID del chat, el idioma, el tema, las ofertas al día y qué productos ya se publicaron, todo cifrado. Si quitas el bot, ese registro se borra.'),
               ('¿Puede ser demasiado?', 'Como máximo 2 publicaciones al día, y ningún producto se repite en 30 días.')]}}


def link(lang: str, topic: str) -> str:
    return f"https://t.me/{BOT}?startgroup=g_{lang}_{topic}"


def body(lang: str, niches: dict, icons: dict, live: list, money) -> str:
    from engine.groups import candidates
    e, t = html.escape, P[lang]
    btn = f'<a class="btn main" rel="noopener" href="{link(lang, "all")}">🔥 {e(t["all"])}</a>' + "".join(
        f'<a class="btn" rel="noopener" href="{link(lang, k)}">{icons.get(k, "")} {e(niches[k]["title"])}</a>'
        for k in ORDER if k in niches and len(candidates(lang, k)) >= 8)   # a topic with too few deals would soon go silent
    code = 'style="direction:ltr;background:#f1f3f8;padding:2px 8px;border-radius:6px"'
    out = (f'<section class="hero"><h1>{e(t["h1"])}</h1><p>{e(t["lead"])}</p></section>'
           f'<section class="box" style="padding:16px 18px"><h2 style="margin-top:0">{e(t["pick"])}</h2>'
           f'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,230px),1fr));gap:8px">{btn}</div><p class="note">{e(t["hint"])}</p></section>'
           + __import__("webgen.check_box", fromlist=["box"]).box(lang, "botpage") +
           f'<h2>{e(t["how"])}</h2><ol>{"".join(f"<li>{e(s)}</li>" for s in t["steps"])}</ol>')
    if __import__("engine.core", fromlist=["SETTINGS"]).SETTINGS.get("discord_app_id"):      # the Discord version (25.12.2026)
        dc = {"en": "On Discord? Add the same thing to your server or account →", "es": "¿Usas Discord? Añádelo a tu servidor o a tu cuenta →"}[lang]
        out += f'<p><a href="/{lang}/discord.html?slot=botpage"><b>{e(dc)}</b></a></p>'
    d = next((x for x in sorted(live, key=lambda x: -x["heat"]) if x["niche"] in ("coffee", "audio", "home", "tools")
              and x.get("image") and x.get("discount", 0) >= .15), None)
    if d:
        name = e((d.get("title_local") or d["title"])[:120])
        out += (f'<h2>{e(t["ex"])}</h2><div class="box" style="max-width:340px;padding:0;overflow:hidden"><img src="{e(d["image"])}" alt="{name}" '
                f'loading="lazy" referrerpolicy="no-referrer" style="width:100%;display:block"><div style="padding:12px 14px"><b>{name}</b>'
                f'<p>{e(t["now"])}: <b>{money(d["price_usd"], lang)}</b> ({e(t["was"])} <s>{money(d["median_30d"], lang)}</s>)<br>📉 -{round(d["discount"] * 100)}%</p>'
                f'<p class="note"><i>{e(t["aff"])}</i></p></div></div><p class="note">{e(t["ex_note"])}</p>')
    out += (f'<h2>{e(t["cmds"])}</h2><ul>{"".join(f"<li><code {code}>{e(a)}</code> – {e(b)}</li>" for a, b in t["c"])}</ul>'
            f'<h2>{e(t["chan"])}</h2><p>{e(t["chan_t"])}</p><p><code {code}>/deals {lang} audio</code></p>'
            f'<h2>{e(t["faq"])}</h2>' + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in t["qa"]))
    return out


def schema(lang: str) -> dict:
    t = P[lang]
    return {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": t["title"], "description": t["meta"],
            "applicationCategory": "UtilitiesApplication", "operatingSystem": "Telegram", "url": f"https://dealim.net/{lang}/bot",
            "inLanguage": lang, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
