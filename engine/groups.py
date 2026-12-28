"""Community bot: posts our deals inside other people's Telegram groups/channels, only where an admin asked for it.

Runs from .github/workflows/bot.yml every ~15 minutes, needs no computer. An admin presses "add to my group" on
/es/bot or /en/bot; the link carries language + topic (startgroup=g_es_audio), so nothing else has to be set up.
Only group admins can turn it on, change it or stop it. 1-2 posts a day, daytime only, never the same product twice in
30 days. Links: subid <lang>_grp_<topic>, subid1 g<hash> (one per community, not reversible).
This module is the only reader of getUpdates (private /alert commands included): two readers would fight over updates.
"""
from __future__ import annotations

import hashlib
import hmac
import html
import json
import os
import sys
import urllib.error
import urllib.parse
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from . import private_store as store
from .bot import BOT_USERNAME, MAX_ALERTS_PER_USER, TEXT, _lang_of, _token
from .core import DATA, LANGS, SETTINGS
from gear.bot import answer as audio_answer
from .telegram import SHARE, _call as _raw_call, fmt_price, notify_owner

TOPICS = ["all", "audio", "coffee", "tech", "home", "tools", "car", "pets", "sports", "fashion", "watch", "kids"]
SLOTS = {1: [12], 2: [11, 18]}          # local hour from which each daily post may go out
LAST_HOUR = 21
NO_REPEAT_DAYS = 30
OWN = {h.lower() for h in SHARE.values()}

T = {'en': {'all': 'all topics',
        'on': "✅ Done. I'll post up to {n} AliExpress deal(s) a day here: {topic}.\n"
              '\n'
              'Admins can change it any time:\n'
              '/deals en coffee 1\n'
              '(language, topic, posts per day)\n'
              '/deals stop\n'
              '\n'
              'Topics: {topics}\n'
              '\n'
              'The links are affiliate links: dealim.net may earn a commission, at no extra cost to buyers.',
        'hello': '👋 Hi! I can post 1–2 AliExpress deals a day here, on one topic. A group admin turns me on with:\n'
                 '/deals en audio\n'
                 '\n'
                 'Topics: {topics}\n'
                 'I stay silent until then. The links are affiliate links.',
        'admin': 'Only group admins can change this.',
        'off': "⏸ Stopped. I won't post here. To turn it back on: /deals en audio",
        'was': 'was',
        'now': 'Now',
        'vs': 'vs store price',
        'go': 'See the deal',
        'more': 'More deals',
        'aff': 'Affiliate link. Price can change.',
        'short': 'Free AliExpress deals for your group: 1-2 a day, one topic, 3 languages.',
        'desc': 'I post hand-filtered AliExpress deals in your Telegram group or channel: 1–2 a day, on one topic (audio, coffee, tech, tools, pets…).\n'
                '\n'
                'Free. Only admins can turn me on or stop me.\n'
                '\n'
                "In a private chat: /alert earbuds and I'll ping you when a match appears.",
        'add': '➕ Add to my group'},
 'es': {'all': 'todos los temas',
        'on': '✅ Listo. Publicaré aquí hasta {n} oferta(s) de AliExpress al día: {topic}.\n'
              '\n'
              'Los administradores pueden cambiarlo cuando quieran:\n'
              '/deals es coffee 1\n'
              '(idioma, tema, ofertas al día)\n'
              '/deals stop\n'
              '\n'
              'Temas: {topics}\n'
              '\n'
              'Los enlaces son de afiliado: dealim.net puede recibir una comisión, sin coste extra para quien compra.',
        'hello': '👋 ¡Hola! Puedo publicar aquí 1–2 ofertas de AliExpress al día, de un solo tema. Un administrador me activa con:\n'
                 '/deals es audio\n'
                 '\n'
                 'Temas: {topics}\n'
                 'Hasta entonces no escribo nada. Los enlaces son de afiliado.',
        'admin': 'Solo los administradores del grupo pueden cambiar esto.',
        'off': '⏸ Parado. No publicaré aquí. Para volver a activarlo: /deals es audio',
        'was': 'antes',
        'now': 'Ahora',
        'vs': 'vs precio de la tienda',
        'go': 'Ver oferta',
        'more': 'Más ofertas',
        'aff': 'Enlace de afiliado. El precio puede cambiar.',
        'short': 'Ofertas de AliExpress gratis para tu grupo: 1-2 al día, un tema, 3 idiomas.',
        'desc': 'Publico ofertas filtradas de AliExpress en tu grupo o canal de Telegram: 1–2 al día, de un solo tema (audio, café, móvil, herramientas, mascotas…).\n'
                '\n'
                'Gratis. Solo los administradores pueden activarme o pararme.\n'
                '\n'
                'En privado: /alert auriculares y te aviso cuando aparezca una oferta.',
        'add': '➕ Añadir a mi grupo'},
 'he': {'all': 'כל הנושאים',
        'on': '✅ הופעל. אפרסם כאן עד {n} דילים ביום מאליאקספרס: {topic}.\n'
              '\n'
              'מנהלים יכולים לשנות בכל רגע:\n'
              '/deals he coffee 1\n'
              '(שפה, נושא, פוסטים ביום)\n'
              '/deals stop\n'
              '\n'
              'נושאים: {topics}\n'
              '\n'
              'הקישורים הם קישורי שותפים: dealim.net עשוי לקבל עמלה, בלי עלות נוספת לקונה.',
        'hello': '👋 היי! אני יכול לפרסם כאן 1–2 דילים ביום מאליאקספרס, בנושא אחד. מנהל מפעיל אותי עם:\n'
                 '/deals he audio\n'
                 '\n'
                 'נושאים: {topics}\n'
                 'עד אז אני שקט. הקישורים הם קישורי שותפים.',
        'admin': 'רק מנהלי הקבוצה יכולים לשנות את זה.',
        'off': '⏸ הופסק. לא אפרסם כאן. להפעלה מחדש: /deals he audio',
        'was': 'במקום',
        'now': 'עכשיו',
        'vs': 'מול מחיר החנות',
        'go': 'לדיל',
        'more': 'עוד דילים',
        'aff': 'קישור שותפים. המחיר עשוי להשתנות.',
        'short': 'דילים מאליאקספרס בחינם לקבוצה שלכם: 1-2 ביום, נושא אחד, 3 שפות.',
        'desc': 'אני מפרסם דילים מסוננים מאליאקספרס בקבוצה או בערוץ שלכם: 1–2 ביום, בנושא אחד.\n'
                '\n'
                'חינם. רק מנהלים יכולים להפעיל או לעצור.\n'
                '\n'
                "בצ'אט פרטי: /alert אוזניות ואשלח התראה כשמופיע דיל.",
        'add': '➕ הוספה לקבוצה שלי'}}


def api(method: str, payload: dict) -> dict:
    """Telegram call that returns an error dict instead of raising. Never prints ids."""
    try:
        return _raw_call(_token(), method, payload) or {}
    except urllib.error.HTTPError as e:
        return {"ok": False, "error_code": e.code}
    except Exception as e:  # noqa: BLE001
        print(f"[groups] {method}: {type(e).__name__}")
        return {"ok": False}


def send(chat, text, **extra) -> dict:
    return api("sendMessage", {"chat_id": chat, "text": text, "disable_web_page_preview": "true", **extra})


def topic_name(lang: str, topic: str) -> str:
    return T[lang]["all"] if topic == "all" else LANGS[lang]["niches"][topic]["title"]


def parse(args: list, cur: dict | None, default_lang: str) -> dict | None:
    """['es','coffee','1'] in any order -> settings. None = nothing recognised."""
    g = {"lang": default_lang, "topic": "all", "n": 2, **{k: cur[k] for k in ("lang", "topic", "n") if cur}}
    hit = False
    for a in (x.lower() for x in args):
        if a in T:
            g["lang"], hit = a, True
        elif a in TOPICS:
            g["topic"], hit = a, True
        elif a in ("1", "2"):
            g["n"], hit = int(a), True
    return g if hit else None


def is_admin(chat: dict, msg: dict) -> bool:
    if chat.get("type") == "channel":                       # only admins can write in a channel
        return True
    if (msg.get("sender_chat") or {}).get("id") == chat["id"]:   # anonymous group admin
        return True
    uid = (msg.get("from") or {}).get("id")
    r = api("getChatAdministrators", {"chat_id": chat["id"]})
    return bool(uid) and any(a["user"]["id"] == uid for a in r.get("result", []))


# ------------------------------------------------------------ private chat ----
def private(st: dict, msg: dict):
    cid, txt = str(msg["chat"]["id"]), (msg.get("text") or "").strip()
    lang = _lang_of(msg.get("from", {}))
    t, c = TEXT[lang], LANGS[lang]
    cmd, _, arg = txt.partition(" ")
    cmd = cmd.split("@")[0].lower()
    mine = [a for a in st["alerts"] if a[0] == cid]
    if cmd == "/start" and arg.strip() in ("audio_es", "audio_en", "audio_he"):      # button on /<lang>/audio-setup
        lang = arg.strip()[-2:]
        t, cmd, arg = TEXT[lang], "/alert", "#audio"
    if cmd == "/audio":                                     # sound advice on request (28.12.2026), nothing is stored
        text, kb = audio_answer(arg, lang)
        send(cid, text, reply_markup=json.dumps(kb))
    elif cmd == "/alert" and arg.strip():
        kw = arg.strip().lower()[:40]
        if len(mine) >= MAX_ALERTS_PER_USER:
            send(cid, t["limit"])
        else:
            if not any(a[2] == kw for a in mine):
                st["alerts"].append([cid, lang, kw])
            send(cid, t["added"].format(kw=kw.lstrip("#")))
    elif cmd == "/alerts":
        send(cid, t["list"].format(kws=", ".join(a[2].lstrip("#") for a in mine)) if mine else t["none"])
    elif cmd == "/stop":
        st["alerts"] = [a for a in st["alerts"] if a[0] != cid]
        send(cid, t["stopped"])
    else:
        kb = {"inline_keyboard": [[{"text": T[lang]["add"], "url": f"https://t.me/{BOT_USERNAME}?startgroup=g_{lang}_all"}]]}
        send(cid, t["start"].format(title=c["site_title"], channel=c["channel_url"]), reply_markup=json.dumps(kb))


# ------------------------------------------------------------- communities ----
def activate(st: dict, chat: dict, g: dict):
    cid = str(chat["id"])
    old = st["groups"].get(cid, {})
    st["groups"][cid] = {"sent": {}, "day": "", "cnt": 0, "since": date.today().isoformat(), **old, **g, "on": True, "asked": True, "fail": 0}
    send(cid, T[g["lang"]]["on"].format(n=g["n"], topic=topic_name(g["lang"], g["topic"]), topics=", ".join(TOPICS)))
    if not old.get("on"):
        members = api("getChatMemberCount", {"chat_id": cid}).get("result", "?")
        notify_owner(f"🤝 קהילה חדשה הפעילה את הבוט: {chat.get('title', '')} ({members} חברים, {g['lang']}, {g['topic']})")


def community(st: dict, chat: dict, msg: dict):
    if (chat.get("username") or "").lower() in OWN:
        return
    cid = str(chat["id"])
    if msg.get("migrate_to_chat_id"):                       # group became a supergroup: new id, same settings
        if cid in st["groups"]:
            st["groups"][str(msg["migrate_to_chat_id"])] = st["groups"].pop(cid)
        return
    words = (msg.get("text") or "").split()
    if not words or not words[0].startswith("/"):
        return
    cmd, _, target = words[0].lower().partition("@")
    if target and target != BOT_USERNAME.lower():
        return
    cur, lang = st["groups"].get(cid), _lang_of(msg.get("from", {}))
    if cmd == "/audio" and cur and cur.get("on"):           # any member may ask, in a group whose admin switched the bot on
        text, kb = audio_answer(" ".join(words[1:]), cur.get("lang", lang))
        send(cid, text, reply_markup=json.dumps(kb))
        return
    if cmd == "/start" and len(words) > 1 and words[1].startswith("g_"):
        args = words[1][2:].split("_")
    elif cmd == "/deals":
        args = words[1:]
    else:
        return
    t = T[(cur or {}).get("lang", lang)]
    if not is_admin(chat, msg):
        send(cid, t["admin"])
        return
    if args and args[0].lower() == "stop":
        if cur:
            cur["on"] = False
        send(cid, t["off"])
        return
    g = parse(args, cur if cur and cur.get("on") else None, lang)
    if g:
        activate(st, chat, g)
    else:
        send(cid, t["hello"].format(topics=", ".join(TOPICS)))


def membership(st: dict, m: dict):
    """Bot added to or removed from a chat."""
    chat, status = m["chat"], m["new_chat_member"]["status"]
    if chat.get("type") == "private" or (chat.get("username") or "").lower() in OWN:
        return
    cid = str(chat["id"])
    if status in ("left", "kicked"):
        st["groups"].pop(cid, None)                         # removed: forget the chat completely
    elif cid not in st["groups"]:
        st["groups"][cid] = {"on": False, "asked": False, "lang": _lang_of(m.get("from", {})), "topic": "all", "n": 2,
                             "sent": {}, "day": "", "cnt": 0, "since": date.today().isoformat()}


def updates(st: dict) -> int:
    n = 0
    for _ in range(20):
        res = api("getUpdates", {"offset": st["offset"], "timeout": 0, "allowed_updates":
                                 json.dumps(["message", "channel_post", "my_chat_member"])}).get("result", [])
        if not res:
            break
        for u in res:
            st["offset"] = max(st["offset"], u["update_id"] + 1)
            try:
                if u.get("my_chat_member"):
                    membership(st, u["my_chat_member"])
                else:
                    msg = u.get("message") or u.get("channel_post") or {}
                    if msg.get("chat", {}).get("type") == "private":
                        private(st, msg)
                    elif msg.get("chat"):
                        community(st, msg["chat"], msg)
            except Exception as e:  # noqa: BLE001  one odd update must not block the queue
                print(f"[groups] update skipped: {type(e).__name__}")
            n += 1
    for cid, g in st["groups"].items():                     # added without a topic link: explain once, then stay silent
        if not g["on"] and not g["asked"]:
            g["asked"] = True
            send(cid, T[g["lang"]]["hello"].format(topics=", ".join(TOPICS)))
    return n


# ----------------------------------------------------------------- posting ----
def candidates(lang: str, topic: str) -> list:
    f = DATA / f"deals_{lang}.json"
    ds = [d for d in (json.loads(f.read_text(encoding="utf-8")) if f.exists() else [])
          if not d.get("expired") and d.get("image") and (d.get("discount") or 0) >= 0.15 and (d.get("commission") or 0) > 0]
    fresh = (date.today() - timedelta(days=10)).isoformat()
    ds = [d for d in ds if max(d.get("day", ""), d.get("mod", ""), d.get("seen", "")) >= fresh]
    ds = [d for d in ds if (d["niche"] not in ("dollar", "christmas") if topic == "all" else d["niche"] == topic)]
    out = [dict(pid=d["pid"], title=d.get("title_local") or d["title"], price=d["price_usd"], was=d["median_30d"], img=d["image"],
                url=d["url"], off=d["discount"], score=d["heat"] + 100 * min(d["price_usd"] * d["commission"], 6) / 6) for d in ds]
    if topic == "audio":                                    # hand-checked picks: official stores, commission verified
        base = SETTINGS.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
        bad = set(SETTINGS.get("audiophile_blocked_ids", []))
        ok = (date.today() - timedelta(days=5)).isoformat()
        for x in SETTINGS.get("audiophile_picks", []):
            if (x.get("comm_ok") or "") >= (date.today() - timedelta(days=10)).isoformat() and x["id"] not in bad and x.get("list_usd") and x.get("price_usd") and x.get("checked", "") >= ok:
                off = 1 - x["price_usd"] / x["list_usd"]
                if off >= 0.1:
                    link = base + "?ulp=" + urllib.parse.quote(f"https://www.aliexpress.com/item/{x['id']}.html", safe="")
                    out.append(dict(pid=f"aliexpress:{x['id']}", title=x["name"], price=x["price_usd"], was=x["list_usd"],
                                    img=x["img"], off=off, url=link, score=150 + 100 * off))
    return sorted(out, key=lambda d: -d["score"])


def tag(cid: str) -> str:
    return "g" + hmac.new(_token().encode(), cid.encode(), hashlib.sha256).hexdigest()[:8]


def message(d: dict, g: dict, cid: str) -> dict:
    lang, topic, t = g["lang"], g["topic"], T[g["lang"]]
    url = d["url"] + ("&" if "?" in d["url"] else "?") + f"subid={lang}_grp_{topic}&subid1={tag(cid)}"
    base = (os.environ.get("SITE_BASE_URL") or SETTINGS["site_base_url"]).rstrip("/")
    site = f"{base}/{lang}/" + ("" if topic == "all" else f"niche/{topic}") + f"?ref={tag(cid)}"
    text = (f"<b>{html.escape(d['title'][:120])}</b>\n\n{t['now']}: <b>{fmt_price(d['price'], lang)}</b> "
            f"({t['was']} <s>{fmt_price(d['was'], lang)}</s>)\n📉 -{round(d['off'] * 100)}% {t['vs']}\n\n<i>{t['aff']}</i>")
    kb = {"inline_keyboard": [[{"text": f"🛒 {t['go']}", "url": url}], [{"text": t["more"], "url": site}]]}
    return {"chat_id": cid, "caption": text, "parse_mode": "HTML", "photo": d["img"], "reply_markup": json.dumps(kb)}


def plan(st: dict, now: datetime | None = None) -> list:
    """Deals due now. Marks them as sent first: a crash may lose a post but never repeats one."""
    now = now or datetime.now(timezone.utc)
    due, pool = [], {}
    old = (now.date() - timedelta(days=NO_REPEAT_DAYS)).isoformat()
    for cid, g in st["groups"].items():
        if not g["on"]:
            continue
        loc = now.astimezone(ZoneInfo(LANGS[g["lang"]]["timezone"]))
        day, slot = loc.date().isoformat(), sum(loc.hour >= h for h in SLOTS[g["n"]])
        if g["day"] != day:
            g["day"], g["cnt"] = day, 0
        if loc.hour > LAST_HOUR or g["cnt"] >= slot:
            continue
        g["cnt"] = slot                                     # a missed morning post is not made up in the evening
        g["sent"] = {p: d for p, d in g["sent"].items() if d >= old}
        key = (g["lang"], g["topic"])
        if key not in pool:
            pool[key] = candidates(*key)
        d = next((x for x in pool[key] if x["pid"] not in g["sent"]), None)
        if d:
            g["sent"][d["pid"]] = day
            due.append((cid, message(d, g, cid)))
    return due


def deliver(st: dict, due: list) -> int:
    ok = 0
    for cid, m in due:
        r = api("sendPhoto", m)
        if not r.get("ok") and r.get("error_code") == 400:  # photo refused: same post as text
            r = api("sendMessage", {**{k: v for k, v in m.items() if k not in ("caption", "photo")}, "text": m["caption"]})
        g = st["groups"][cid]
        if r.get("ok"):
            ok, g["fail"] = ok + 1, 0
        elif r.get("error_code") in (400, 403):             # removed, or not allowed to write here
            g["fail"] = g.get("fail", 0) + 1
            if g["fail"] >= 3 or r["error_code"] == 403:
                g["on"] = False
    return ok


def profile(st: dict):
    """The card people see before adding the bot. Applied once per change."""
    h = hashlib.sha1(json.dumps([T[l][k] for l in T for k in ("short", "desc")] + ["audio1"], ensure_ascii=False).encode()).hexdigest()[:12]
    if st.get("meta") == h:
        return
    good = True
    for lang in T:
        code = {} if lang == "en" else {"language_code": lang}
        good &= bool(api("setMyShortDescription", {"short_description": T[lang]["short"], **code}).get("ok"))
        good &= bool(api("setMyDescription", {"description": T[lang]["desc"], **code}).get("ok"))
    cmds = [{"command": "deals", "description": "Deals in this group: /deals en audio 2 · /deals stop"},
            {"command": "audio", "description": "Sound help: /audio dialogue"}]
    good &= bool(api("setMyCommands", {"commands": json.dumps(cmds), "scope": json.dumps({"type": "all_group_chats"})}).get("ok"))
    good &= bool(api("setMyCommands", {"commands": json.dumps([{"command": "audio", "description": "Sound help: /audio dialogue"}, {"command": "alert", "description": "Deal alert: /alert earbuds"},
                                      {"command": "alerts", "description": "My alerts"}, {"command": "stop", "description": "Stop my alerts"}]),
                                      "scope": json.dumps({"type": "all_private_chats"})}).get("ok"))
    if good:
        st["meta"] = h
    print("[groups] profile updated:", good)


def main() -> int:
    if not store.ready():
        print("[groups] no token: nothing to do")
        return 0
    st, sha = store.load()
    before = json.dumps(st, sort_keys=True)
    profile(st)
    me = api("getMe", {}).get("result", {})
    print(f"[groups] can be added to groups: {me.get('can_join_groups')}, username matches: {me.get('username', '').lower() == BOT_USERNAME.lower()}")
    n = updates(st)
    due = plan(st)
    mid = json.dumps(st, sort_keys=True)
    if mid != before:
        sha = store.save(st, sha)
        mid = json.dumps(st, sort_keys=True)
    sent = deliver(st, due)
    if json.dumps(st, sort_keys=True) != mid:
        store.save(st, sha)
    print(f"[groups] updates {n}, communities on {sum(g['on'] for g in st['groups'].values())}/{len(st['groups'])}, posts {sent}/{len(due)}, alerts {len(st['alerts'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
