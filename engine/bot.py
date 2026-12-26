"""Telegram bot features that run inside the scheduled job (no server needed):

* keyword alerts  – users DM the bot "/alert earbuds"; new matching deals are sent to them
                    (inspired by Slickdeals deal alerts). Commands are read by engine/groups.py
                    (the only getUpdates reader, bot.yml every 15 min); subscribers live in the encrypted store.
* welcome post    – one pinned intro message per channel, posted once.
* weekly summary  – every Sunday morning: top 5 deals of the week in each channel,
                    and a private report to the owner.
"""
from __future__ import annotations

import html
import json
import os
import textwrap
import urllib.parse
from datetime import date, datetime, timedelta, timezone

from .core import DATA, LANGS, SETTINGS, History
from .telegram import _call as _raw_call, notify_owner


def _call(token, method, payload):
    """Bot extras must never break the run: swallow Telegram errors."""
    try:
        return _raw_call(token, method, payload) or {}
    except Exception as e:
        print(f"[bot] {method} failed: {e}")
        return {}


def ensure_owner():
    """If TELEGRAM_OWNER_CHAT_ID isn't set, use the creator of the Hebrew channel
    (works once the owner has pressed Start in the bot)."""
    if os.environ.get("TELEGRAM_OWNER_CHAT_ID") or not _token():
        return
    ch = os.environ.get(LANGS[next(iter(LANGS))]["channel_env"])
    if not ch:
        return
    for m in _call(_token(), "getChatAdministrators", {"chat_id": ch}).get("result", []):
        if m.get("status") == "creator":
            os.environ["TELEGRAM_OWNER_CHAT_ID"] = str(m["user"]["id"])

BOT_USERNAME = SETTINGS.get("bot_username", "dilim_deals_bot")
MAX_ALERTS_PER_USER = 5
MAX_ALERT_MSGS_PER_RUN = 5

TEXT = {
    "he": {
        "start": "שלום! אני הבוט של {title}.\n\nכדי לקבל התראה כשמופיע דיל על משהו ספציפי, שלחו:\n/alert אוזניות\n(עד 5 מילים). /alerts מציג את ההתראות שלכם, /stop מבטל הכול.\n\nהערוץ: {channel}",
        "added": "✅ נוספה התראה: {kw}",
        "limit": "אפשר עד 5 התראות. שלחו /stop כדי להתחיל מחדש.",
        "list": "ההתראות שלכם: {kws}",
        "none": "אין התראות פעילות. שלחו למשל: /alert קפה",
        "stopped": "כל ההתראות בוטלו.",
        "hit": "🔔 דיל שמתאים להתראה \"{kw}\":",
        "welcome": "👋 ברוכים הבאים ל{title}!\n\n🔎 מערכת אוטומטית סורקת אלפי מוצרים כל יום ובוחרת מוצרים בהנחה עם דירוג טוב.\n\n🔔 רוצים התראה על מוצר מסוים? שלחו ל-@{bot} את הפקודה: /alert והמילה\n\nחלק מהקישורים הם קישורי שותפים, בלי עלות נוספת עבורכם.",
        "weekly": "🏆 חמשת הדילים הכי חמים השבוע",
    },
    "es": {
        "start": "¡Hola! Soy el bot de {title}.\n\nPara recibir un aviso cuando haya una oferta de algo concreto, envía:\n/alert auriculares\n(máx. 5). /alerts muestra tus avisos, /stop los borra todos.\n\nCanal: {channel}",
        "added": "✅ Aviso añadido: {kw}",
        "limit": "Máximo 5 avisos. Envía /stop para empezar de nuevo.",
        "list": "Tus avisos: {kws}",
        "none": "No tienes avisos. Ejemplo: /alert café",
        "stopped": "Avisos borrados.",
        "hit": "🔔 Oferta para tu aviso \"{kw}\":",
        "welcome": "👋 ¡Bienvenido a {title}!\n\n🔎 Un sistema automático revisa miles de productos cada día y elige ofertas bien valoradas.\n\n🔔 ¿Quieres un aviso de un producto concreto? Envía a @{bot}: /alert y la palabra\n\nAlgunos enlaces son de afiliado, sin coste extra para ti.",
        "weekly": "🏆 Las 5 ofertas más calientes de la semana",
    },
    "en": {
        "start": "Hi! I'm the {title} bot.\n\nTo get a ping when there's a deal on something specific, send:\n/alert earbuds\n(up to 5). /alerts lists yours, /stop clears all.\n\nChannel: {channel}",
        "added": "✅ Alert added: {kw}",
        "limit": "Up to 5 alerts. Send /stop to start over.",
        "list": "Your alerts: {kws}",
        "none": "No active alerts. Example: /alert coffee",
        "stopped": "All alerts removed.",
        "hit": "🔔 Deal matching your alert \"{kw}\":",
        "welcome": "👋 Welcome to {title}!\n\n🔎 An automated system scans thousands of products every day and picks discounted, well-rated items.\n\n🔔 Want an alert for a specific product? Send @{bot}: /alert and the word\n\nSome links are affiliate links, at no extra cost to you.",
        "weekly": "🏆 This week's 5 hottest deals",
    },
}


def _token():
    return os.environ.get("TELEGRAM_BOT_TOKEN")


def _channel(lang):
    return os.environ.get(LANGS[lang]["channel_env"])


def _setup(hist: History):
    hist.db.executescript("""
        CREATE TABLE IF NOT EXISTS alerts(chat TEXT, lang TEXT, kw TEXT, PRIMARY KEY(chat, kw));
        CREATE TABLE IF NOT EXISTS state(k TEXT PRIMARY KEY, v TEXT);
    """)


def _get(hist, k):
    r = hist.db.execute("SELECT v FROM state WHERE k=?", (k,)).fetchone()
    return r[0] if r else None


def _set(hist, k, v):
    hist.db.execute("INSERT OR REPLACE INTO state VALUES(?,?)", (k, str(v)))
    hist.db.commit()


def _lang_of(user: dict) -> str:
    code = (user.get("language_code") or "en")[:2]
    return code if code in LANGS else ("he" if code == "iw" else "en")


def _send(chat, text, **extra):
    return _call(_token(), "sendMessage", {"chat_id": chat, "text": text,
                                           "disable_web_page_preview": "true", **extra})


# ---------------------------------------------------------------- alerts ----
# Commands (/alert, /stop, /deals ...) are read by engine/groups.py (workflow bot.yml, every ~15 minutes).
def migrate_private(hist: History) -> int:
    """Move alert subscribers out of history.sqlite (its Actions cache is public) into the encrypted store. Once."""
    from . import private_store as store
    if not store.ready():
        return 0
    _setup(hist)
    rows = [list(r) for r in hist.db.execute("SELECT chat, lang, kw FROM alerts").fetchall()]
    if rows or not _get(hist, "private_moved"):
        st, sha = store.load()
        have = {(a[0], a[2]) for a in st["alerts"]}
        st["alerts"] += [r for r in rows if (r[0], r[2]) not in have]
        store.save(st, sha)
        hist.db.execute("DELETE FROM alerts")
        hist.db.commit()
        hist.db.execute("PRAGMA secure_delete=ON")
        hist.db.execute("VACUUM")
        _set(hist, "private_moved", 1)
    return len(rows)


_subs = None


def _subscribers() -> list:
    global _subs
    if _subs is None:
        from . import private_store as store
        try:
            _subs = store.load()[0]["alerts"] if store.ready() else []
        except Exception as e:                          # alerts must never break a deals run
            print(f"[bot] alerts store unavailable: {type(e).__name__}")
            _subs = []
    return _subs


def _alert_match(kw: str, d, hay: str) -> bool:
    """Plain keyword in the title, or a whole topic saved as '#audio' (audio-setup page button)."""
    if kw.startswith("#"):
        return d.product.niche == kw[1:]
    return kw in hay


def send_alerts(hist: History, lang: str, deals: list, links: dict) -> int:
    """links: pid -> click url. Matches keywords against English and local titles."""
    if not _token() or not deals:
        return 0
    sent, per_chat = 0, {}
    for chat, l, kw in _subscribers():
        if l != lang:
            continue
        for d in deals:
            hay = f"{d.product.title} {d.product.title_local}".lower()
            if _alert_match(kw, d, hay) and per_chat.get(chat, 0) < MAX_ALERT_MSGS_PER_RUN:
                title = d.product.title_local or d.product.title
                _send(chat, f"{TEXT[lang]['hit'].format(kw=kw.lstrip('#'))}\n{title}\n{links.get(d.product.pid, '')}")
                per_chat[chat] = per_chat.get(chat, 0) + 1
                sent += 1
    return sent


# ------------------------------------------------------- channel extras ----
def ensure_welcome(hist: History):
    """Post + pin one intro message per channel (once)."""
    if not _token():
        return
    _setup(hist)
    for lang, c in LANGS.items():
        key = f"welcome_{lang}"
        if _get(hist, key) or not _channel(lang):
            continue
        res = _send(_channel(lang), TEXT[lang]["welcome"].format(title=c["site_title"], bot=BOT_USERNAME))
        if res.get("ok"):
            mid = res["result"]["message_id"]
            pin = _call(_token(), "pinChatMessage", {"chat_id": _channel(lang), "message_id": mid,
                                                     "disable_notification": "true"})
            _set(hist, key, mid)
            if not pin.get("ok"):
                notify_owner(f"ℹ️ Welcome message posted in {lang} channel; pin it manually (bot has post-only rights).")


def _summary_top(deals: list, n: int = 5) -> list:
    """Top deals for a summary post: still discounted, in season, commission and picture checked (24.12: ended deals could get in)."""
    from types import SimpleNamespace
    from .core import out_of_season, postable
    out, seen = [], set()
    for d in sorted(deals, key=lambda d: d["heat"], reverse=True):
        key = " ".join(d["title"].lower().split()[:4])
        if key in seen or (d.get("discount") or 0) < 0.15 or out_of_season(d.get("niche", "")):
            continue
        if postable(SimpleNamespace(**{"commission": None, "image": "", "url": "", "store": "", **d})):
            seen.add(key)
            out.append(d)
        if len(out) == n:
            break
    return out


def weekly(hist: History, today: str):
    """Sunday morning: top-5 summary per channel + private owner report."""
    now = datetime.now(timezone.utc)
    if now.weekday() != 6 or now.hour >= 12 or _get(hist, "weekly_done") == today:
        return
    _setup(hist)
    week_ago = (date.fromisoformat(today) - timedelta(days=7)).isoformat()
    report = ["📊 Weekly report"]
    for lang, c in LANGS.items():
        f = DATA / f"deals_{lang}.json"
        archive = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
        week = [d for d in archive if d.get("day", "") >= week_ago]
        top = _summary_top([d for d in week if not d.get("expired")])
        if top and _token() and _channel(lang):
            base = (os.environ.get("SITE_BASE_URL") or SETTINGS["site_base_url"]).rstrip("/")
            lines = [f"<b>{TEXT[lang]['weekly']}</b>", ""]
            for i, d in enumerate(top, 1):
                t = html.escape(textwrap.shorten(d.get("title_local") or d["title"], 70, placeholder="…"))
                lines.append(f"{i}. <a href=\"{base}/{lang}/deal/{d['slug']}.html\">{t}</a> (-{round(d['discount'] * 100)}%)")
            _call(_token(), "sendMessage", {"chat_id": _channel(lang), "text": "\n".join(lines),
                                            "parse_mode": "HTML", "disable_web_page_preview": "true"})
        members = "?"
        if _token() and _channel(lang):
            members = _call(_token(), "getChatMemberCount", {"chat_id": _channel(lang)}).get("result", "?")
        alerts = len({a[0] for a in _subscribers() if a[1] == lang})
        report.append(f"{lang}: {members} subscribers · {len(week)} deals this week · {alerts} alert users")
    notify_owner("\n".join(report))
    _set(hist, "weekly_done", today)


def cleanup(hist: History) -> int:
    """One-time: delete the bot's posts that came after each channel's welcome message
    (Telegram allows bots to delete their own channel posts for 48 hours)."""
    import urllib.parse, urllib.request
    if not _token():
        return 0
    _setup(hist)
    deleted = 0
    for lang in LANGS:
        wid, ch = _get(hist, f"welcome_{lang}"), _channel(lang)
        if not wid or not ch:
            continue
        for mid in range(int(wid) + 1, int(wid) + 90):
            data = urllib.parse.urlencode({"chat_id": ch, "message_id": mid}).encode()
            try:
                with urllib.request.urlopen(urllib.request.Request(
                        f"https://api.telegram.org/bot{_token()}/deleteMessage", data=data), timeout=15) as r:
                    deleted += bool(json.loads(r.read()).get("ok"))
            except Exception:
                pass
    print(f"[bot] cleanup deleted {deleted} messages", flush=True)
    return deleted


EVENT_TEXT = {"he": "🎯 {t}\n\nהדילים הכי חמים היום:",
              "es": "🎯 {t}\n\nLas ofertas más calientes de hoy:",
              "en": "🎯 {t}\n\nToday's hottest deals:"}
EVENT_ALL = {"he": "כל דילי האירוע באתר", "es": "Todas las ofertas del evento", "en": "All event deals"}


def event_posts(hist: History, today: str):
    """On an event's main day (e.g. 11.11), one summary post per channel linking the event page."""
    if not _token():
        return
    _setup(hist)
    base = (os.environ.get("SITE_BASE_URL") or SETTINGS["site_base_url"]).rstrip("/")
    for ev in SETTINGS.get("events", []):
        if ev.get("post_on") != today:
            continue
        for lang in LANGS:
            key = f"event_{ev['key']}_{lang}"
            if _get(hist, key) or not _channel(lang):
                continue
            f = DATA / f"deals_{lang}.json"
            live = [d for d in (json.loads(f.read_text(encoding="utf-8")) if f.exists() else []) if not d.get("expired")]
            top = _summary_top(live)
            if not top:
                continue
            lines = [f"<b>{html.escape(EVENT_TEXT[lang].format(t=ev['title'][lang]))}</b>", ""]
            for i, d in enumerate(top, 1):
                t = html.escape(textwrap.shorten(d.get("title_local") or d["title"], 70, placeholder="…"))
                lines.append(f"{i}. <a href=\"{base}/{lang}/deal/{d['slug']}.html\">{t}</a> (-{round(d['discount'] * 100)}%)")
            lines += ["", f"👉 <a href=\"{base}/{lang}/event/{ev['key']}.html\">{EVENT_ALL[lang]}</a>"]
            res = _call(_token(), "sendMessage", {"chat_id": _channel(lang), "text": "\n".join(lines),
                                                  "parse_mode": "HTML", "disable_web_page_preview": "true"})
            if res.get("ok"):
                _set(hist, key, res["result"]["message_id"])


def channel_meta(hist: History):
    """Keep each channel's title/description (Telegram search ranks on words in the title)
    and a pinned welcome post in line with settings.channel_meta. Applied once per change."""
    import hashlib
    import urllib.request, urllib.error
    from .telegram import SHARE, SHARE_LABEL, SHARE_TEXT, API

    def _call(token, method, payload):           # like telegram._call, but returns the error text
        data = urllib.parse.urlencode(payload).encode()
        try:
            with urllib.request.urlopen(urllib.request.Request(API.format(token=token, method=method), data=data),
                                        timeout=30) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            try:
                return json.loads(e.read() or b"{}")
            except Exception:
                return {"ok": False, "description": f"HTTP {e.code}"}
        except Exception as e:
            return {"ok": False, "description": str(e)}

    me = _call(_token(), "getMe", {}).get("result", {}).get("id")
    meta = SETTINGS.get("channel_meta", {})
    for lang, m in meta.items():
        ch = _channel(lang)
        if not ch:
            continue
        if me:
            cm = _call(_token(), "getChatMember", {"chat_id": ch, "user_id": me}).get("result", {})
            print(f"[bot] rights {lang}: status={cm.get('status')} change_info={cm.get('can_change_info')} "
                  f"post={cm.get('can_post_messages')} edit={cm.get('can_edit_messages')} "
                  f"delete={cm.get('can_delete_messages')} invite={cm.get('can_invite_users')}", flush=True)
        for field, method in (("title", "setChatTitle"), ("description", "setChatDescription")):
            v = m.get(field)
            k = f"meta_{field}_{lang}"
            h = hashlib.sha1((v or "").encode()).hexdigest()[:12]
            if not v or _get(hist, k) == h:
                continue
            r = _call(_token(), method, {"chat_id": ch, field: v})
            print(f"[bot] {method} {lang}: {r.get('ok')} {r.get('description', '')}", flush=True)
            if r.get("ok") or "not modified" in str(r.get("description", "")):
                _set(hist, k, h)
        w = m.get("welcome")
        known = SETTINGS.get("welcome_known_mid", {}).get(lang)
        if w and known and not _get(hist, f"welcome_mid_{lang}"):       # sent by a run that crashed before saving
            _set(hist, f"welcome_{m['welcome_key']}_{lang}", known)
            _set(hist, f"welcome_mid_{lang}", known)
        if w and m.get("welcome_key") and not _get(hist, f"welcome_{m['welcome_key']}_{lang}"):
            share = ("https://t.me/share/url?url=" + urllib.parse.quote(f"https://t.me/{SHARE[lang]}")
                     + "&text=" + urllib.parse.quote(SHARE_TEXT[lang]))
            site = (os.environ.get("SITE_BASE_URL") or SETTINGS["site_base_url"]).rstrip("/") + f"/{lang}/?ref=tg"
            kb = {"inline_keyboard": [[{"text": m.get("site_label", "🌐 dealim.net"), "url": site}],
                                      [{"text": SHARE_LABEL[lang], "url": share}]]}
            r = _call(_token(), "sendMessage", {"chat_id": ch, "text": w, "parse_mode": "HTML",
                                                "disable_web_page_preview": "true",
                                                "reply_markup": json.dumps(kb)})
            print(f"[bot] welcome {lang}: {r.get('ok')} {r.get('description', '')}", flush=True)
            if r.get("ok"):
                mid = r["result"]["message_id"]
                _set(hist, f"welcome_{m['welcome_key']}_{lang}", mid)      # never post it twice
                old = _get(hist, f"welcome_mid_{lang}")
                if old:
                    _call(_token(), "unpinChatMessage", {"chat_id": ch, "message_id": old})
                p = _call(_token(), "pinChatMessage", {"chat_id": ch, "message_id": mid,
                                                       "disable_notification": "true"})
                print(f"[bot] pin {lang}: {p.get('ok')} {p.get('description', '')}", flush=True)
                _set(hist, f"welcome_mid_{lang}", mid)
                if p.get("ok"):
                    _set(hist, f"welcome_pinned_{lang}", 1)
        elif w and _get(hist, f"welcome_mid_{lang}") and not _get(hist, f"welcome_pinned_{lang}"):
            p = _call(_token(), "pinChatMessage", {"chat_id": ch, "message_id": _get(hist, f"welcome_mid_{lang}"),
                                                   "disable_notification": "true"})
            print(f"[bot] pin retry {lang}: {p.get('ok')} {p.get('description', '')}", flush=True)
            if p.get("ok"):
                _set(hist, f"welcome_pinned_{lang}", 1)


def maintenance(hist: History):
    """One-off deletions listed in settings.delete_posts {lang: [message_id,...]} (bots may
    delete their own channel posts for 48h). Deleting a pre/event post re-arms it."""
    if not _token():
        return
    _setup(hist)
    try:
        channel_meta(hist)
    except Exception as e:                     # never let channel cosmetics break a run
        print(f"[bot] channel_meta failed: {e}", flush=True)
    for lang, ids in SETTINGS.get("delete_posts", {}).items():
        ch = _channel(lang)
        for mid in ids:
            k = f"del_{lang}_{mid}"
            if not ch or _get(hist, k):
                continue
            r = _call(_token(), "deleteMessage", {"chat_id": ch, "message_id": mid})
            print(f"[bot] delete {lang}/{mid}: {r.get('ok')} {r.get('description', '')}", flush=True)
            if not (r.get("ok") or "not found" in str(r.get("description", ""))):
                continue                                   # network error: retry next run
            _set(hist, k, 1)
            hist.db.execute("DELETE FROM state WHERE (k LIKE 'pre_%' OR k LIKE 'event_%') AND v=? AND k LIKE ?",
                            (str(mid), f"%_{lang}"))
            hist.db.commit()


PROMO_TEXT = {
    "he": "🔥 <b>11.11 מחר!</b> 6 דילים מאלי אקספרס עד 70% הנחה, המחירים נבדקו.\n\n🛒 כל דילי 11.11: <a href=\"{site}\">dealim.net</a>\n📣 שתפו את הערוץ: {tg}",
    "es": "🔥 <b>¡11.11 es MAÑANA!</b> 6 chollos de AliExpress hasta -70%, precios comprobados.\n\n🛒 Todas las ofertas 11.11: <a href=\"{site}\">dealim.net</a>\n📣 Comparte el canal: {tg}",
    "en": "🔥 <b>11.11 is TOMORROW!</b> 6 AliExpress deals up to 70% off, prices checked.\n\n🛒 All 11.11 deals: <a href=\"{site}\">dealim.net</a>\n📣 Share the channel: {tg}",
}
TG_HANDLE = {"he": "@mivtzaim_kuponim", "es": "@ofertas_descuentos_es", "en": "@discount_deals_promo"}


def promo_video(hist: History):
    """Post settings.promo_video (once per channel): video from the repo's media branch + links."""
    pv = SETTINGS.get("promo_video")
    if not pv or not _token():
        return
    _setup(hist)
    base = (os.environ.get("SITE_BASE_URL") or SETTINGS["site_base_url"]).rstrip("/")
    for lang in LANGS:
        key = f"promo_{pv['key']}_{lang}"
        if _get(hist, key) or not _channel(lang):
            continue
        cap = PROMO_TEXT[lang].format(site=f"{base}/{lang}/{pv['path']}", tg=TG_HANDLE[lang])
        res = _call(_token(), "sendVideo", {"chat_id": _channel(lang), "video": pv["url"].format(lang=lang),
                                            "caption": cap, "parse_mode": "HTML", "supports_streaming": "true",
                                            "width": 1080, "height": 1920})
        print(f"[bot] promo {lang}: {res.get('ok')} {res.get('description', '')}", flush=True)
        if res.get("ok"):
            _set(hist, key, res["result"]["message_id"])


PRE_TEXT = {"he": "⏰ {t} מתחיל מחר!\n\nטיפ: הוסיפו עכשיו לעגלה את מה שאתם מתכננים לקנות, ומחר תקנו במחיר המבצע. כל הדילים שבדקנו מחכים כאן:",
            "es": "⏰ ¡{t} empieza mañana!\n\nConsejo: añade ya al carrito lo que piensas comprar y mañana cómpralo al precio de oferta. Todas las ofertas que comprobamos:",
            "en": "⏰ {t} starts tomorrow!\n\nTip: add what you plan to buy to your cart now and check out tomorrow at the sale price. All the deals we checked:"}


def pre_event_posts(hist: History, today: str):
    """The day before an event: 'add to cart now' post linking the event page."""
    if not _token():
        return
    _setup(hist)
    base = (os.environ.get("SITE_BASE_URL") or SETTINGS["site_base_url"]).rstrip("/")
    for ev in SETTINGS.get("events", []):
        if ev.get("pre_post_on") != today:
            continue
        for lang in LANGS:
            key = f"pre_{ev['key']}_{lang}"
            if _get(hist, key) or not _channel(lang):
                continue
            text = PRE_TEXT[lang].format(t=ev["title"][lang].split(":")[0]) + f"\n👉 {base}/{lang}/event/{ev['key']}.html"
            res = _send(_channel(lang), text)
            if res.get("ok"):
                _set(hist, key, res["result"]["message_id"])
