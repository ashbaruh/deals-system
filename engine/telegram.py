"""Telegram posting. Without TELEGRAM_BOT_TOKEN it runs in dry-run mode."""
from __future__ import annotations

import html
import json
import os
import time
import urllib.parse
import urllib.request

from .core import LANGS, Deal

API = "https://api.telegram.org/bot{token}/{method}"


def fmt_price(usd: float, lang: str) -> str:
    cfg = LANGS[lang]
    v = usd * cfg["currency_rate_from_usd"]
    if lang == "es":      # Spanish format: 1.234,56 €
        return f"{v:,.2f}".translate(str.maketrans(",.", ".,")) + "\u00a0€"
    return f"{cfg['currency']}{v:,.2f}" if lang != "he" else f"{v:,.2f} {cfg['currency']}"


LABELS = {"he": {"verified": "מול היסטוריית המחיר", "store": "מול מחיר החנות"},
          "es": {"verified": "vs historial de precios", "store": "vs precio de la tienda"},
          "en": {"verified": "vs price history", "store": "vs store price"}}


def caption(deal: Deal, site_url: str) -> str:
    s = LANGS[deal.lang]["strings"]
    p = deal.product
    pct = round(deal.discount * 100)
    verified = len([1 for _ in deal.history]) >= 7
    label = LABELS[deal.lang]["verified" if verified else "store"]
    lines = [
        f"🔥🔥 <b>-{pct}% {s['off'].upper()}</b> 🔥🔥",
        "",
        f"<b>{html.escape((p.title_local or p.title)[:120])}</b>",
    ]
    if p.why:
        lines.append(f"💡 {html.escape(p.why[:90])}")
    # Telegram's public post search matches exact words: keep the English brand/model in every language
    import re
    model = " ".join(re.sub(r"^\W*【[^】]*】", "", p.title).split()[:5])
    model = re.sub(r"(?:\s+(?:for|with|and|of|in|the|a|to|\W+))+$", "", re.sub(r"[\W_]+$", "", model), flags=re.I)
    if p.title_local and model.lower() not in p.title_local.lower():
        lines.append(f"🔎 {html.escape(model)}")
    lines += [
        "",
        f"{s['now']}: <b>{fmt_price(p.price_usd, deal.lang)}</b>  "
        f"({s['was']}: <s>{fmt_price(deal.median_30d, deal.lang)}</s>)",
        f"📉 <b>{pct}%</b> {s['off']} ({label})",
    ]
    if p.rating:
        extra = f"⭐ {p.rating:.1f}"
        if p.orders:
            extra += f"  ·  {p.orders:,} {s['orders']}"
        lines.append(extra)
    # keyword events (GTA 6 launch): say why this deal matters now + link to the event page
    from datetime import date as _d
    from .core import active_keyword_events
    for ev in active_keyword_events(_d.today().isoformat()):
        if ev["_rx"].search(p.title) and not (ev["_ex"] and ev["_ex"].search(p.title)):
            lines += ["", f"<b>{html.escape(ev.get('badge', {}).get(deal.lang, ''))}</b> — "
                          f"https://dealim.net/{deal.lang}/event/{ev['key']}.html"]
            break
    lines += ["", f"<i>{html.escape(s['price_note'])}</i>"]
    return "\n".join(lines)


def _call(token: str, method: str, payload: dict) -> dict:
    data = urllib.parse.urlencode(payload).encode()
    for attempt in range(3):
        try:
            req = urllib.request.Request(API.format(token=token, method=method), data=data)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            body = json.loads(e.read() or b"{}")
            retry = body.get("parameters", {}).get("retry_after")
            if e.code == 429 and retry:
                time.sleep(int(retry) + 1)
                continue
            if attempt == 2:
                raise
            time.sleep(3)
    return {}


SHARE = {"he": "mivtzaim_kuponim", "es": "ofertas_descuentos_es", "en": "discount_deals_promo"}
SHARE_LABEL = {"he": "📣 שתפו חבר", "es": "📣 Compartir con un amigo", "en": "📣 Share with a friend"}
SHARE_TEXT = {"he": "ערוץ דילים מאלי אקספרס, כל יום – שווה להצטרף",
              "es": "Canal de chollos de AliExpress cada día – merece la pena",
              "en": "AliExpress deals channel, updated daily – worth joining"}


def post_deal(deal: Deal, click_url: str, site_url: str) -> bool:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = os.environ.get(LANGS[deal.lang]["channel_env"])
    s = LANGS[deal.lang]["strings"]
    from webgen.build import store_label
    rows = [[{"text": f"🛒 {store_label(s['go'], deal.product.store)}", "url": click_url}]]
    handle = SHARE.get(deal.lang)
    if handle:                       # one tap to forward the channel to a friend: free growth
        from urllib.parse import quote
        rows.append([{"text": SHARE_LABEL[deal.lang],
                      "url": f"https://t.me/share/url?url={quote('https://t.me/' + handle)}&text={quote(SHARE_TEXT[deal.lang])}"}])
    markup = json.dumps({"inline_keyboard": rows})
    text = caption(deal, site_url)
    if not token or not chat:
        print(f"[dry-run:{deal.lang}] {deal.product.title[:60]} -> {click_url}")
        return True
    payload = {"chat_id": chat, "caption": text, "parse_mode": "HTML",
               "reply_markup": markup}
    plain = {k: v for k, v in payload.items() if k != "caption"}
    plain["text"] = text
    # one rejected deal must not stop the rest of the language run
    try:
        if deal.product.image:
            try:
                res = _call(token, "sendPhoto", dict(payload, photo=deal.product.image))
            except urllib.error.HTTPError as e:
                if e.code != 400:       # only a definite rejection is safe to resend without the photo
                    raise
                print(f"[telegram:{deal.lang}] photo rejected for {deal.product.pid}, sending text")
                res = _call(token, "sendMessage", plain)
        else:
            res = _call(token, "sendMessage", plain)
    except Exception as e:
        print(f"[telegram:{deal.lang}] post failed for {deal.product.pid}: {type(e).__name__} {e}")
        return False
    return bool(res.get("ok"))


def post_talia(item: dict, lang: str, click_url: str, site_url: str, title: str) -> bool:
    """One 'Talia's Closet' pick (config talia_picks) as a channel post."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = os.environ.get(LANGS[lang]["channel_env"])
    s = LANGS[lang]["strings"]
    name = item.get(f"name_{lang}") or item.get("name", "")
    pct = round((1 - item["price_usd"] / item["list_usd"]) * 100) if item.get("list_usd") else 0
    lines = [f"👗 <b>{html.escape(title)}</b>", "", f"<b>{html.escape(name)}</b>", "",
             f"{s['now']}: <b>{fmt_price(item['price_usd'], lang)}</b>"
             + (f"  ({s['was']}: <s>{fmt_price(item['list_usd'], lang)}</s>)" if pct > 0 else "")]
    if pct > 0:
        lines.append(f"📉 <b>{pct}%</b> {s['off']}")
    lines += ["", f"👉 {site_url}", "", f"<i>{html.escape(s['price_note'])}</i>"]
    rows = [[{"text": f"🛒 {s['go']}", "url": click_url}]]
    handle = SHARE.get(lang)
    if handle:
        from urllib.parse import quote
        rows.append([{"text": SHARE_LABEL[lang],
                      "url": f"https://t.me/share/url?url={quote('https://t.me/' + handle)}&text={quote(SHARE_TEXT[lang])}"}])
    if not token or not chat:
        print(f"[dry-run:{lang}] talia {name[:50]} -> {click_url}")
        return True
    res = _call(token, "sendPhoto", {"chat_id": chat, "photo": item["img"], "caption": "\n".join(lines),
                                     "parse_mode": "HTML", "reply_markup": json.dumps({"inline_keyboard": rows})})
    return bool(res.get("ok"))


COUPON_TXT = {
    "he": ("🎟️ <b>קופונים לאליאקספרס להיום</b>", "קודי הפלטפורמה (לכולם, עד {u}):", "משתמש חדש בלבד:",
           "הנחה ${o} מ-${m}", "לכל הקודים והמוצרים שעוברים את הסף", "חלים על פריטים נבחרים. קופון אחד להזמנה."),
    "es": ("🎟️ <b>Cupones de AliExpress de hoy</b>", "Códigos de la plataforma (para todos, hasta {u}):", "Solo nuevos usuarios:",
           "{o} $ de descuento desde {m} $", "Todos los códigos y productos que superan el mínimo", "Se aplican a artículos seleccionados. Un cupón por pedido."),
    "en": ("🎟️ <b>Today's AliExpress coupons</b>", "Platform codes (for everyone, until {u}):", "New users only:",
           "${o} off from ${m}", "All codes and products that clear the minimum", "Apply to selected items. One coupon per order."),
}


def post_coupons(lang: str, site_url: str) -> bool:
    """Daily coupons post (Ash 10.12): current codes from config/coupons.json + link to the coupons page."""
    from webgen import coupons as C
    c, today = C.cfg(), C.local_today()
    pub, nu = C._active(c["public"], today, lang), C._active(c["new_user"], today, lang)
    ad = C.admitad_codes(lang, c, today)[:5]
    if not pub and not nu and not ad:
        return False
    head, pub_h, nu_h, line, btn, note = COUPON_TXT[lang]
    out = [head, ""]
    if pub:
        out.append(f"<b>{pub_h.format(u=c['public']['until_label'])}</b>")
        out += [f"<code>{x['code']}</code> – {line.format(o=x['off'], m=x['min'])}" for x in pub]
        out.append("")
    if nu:
        out.append(f"<b>{nu_h}</b>")
        out += [f"<code>{x['code']}</code> – {line.format(o=x['off'], m=x['min'])}" for x in nu]
        out.append("")
    if ad:
        out.append(f"<b>{C.AD_T[lang][0]}</b>")
        out += [f"<code>{x['code']}</code> – " + (line.replace("$", x.get("cur", "$")).format(o=f"{x['off']:g}", m=f"{x['min']:g}") if x.get('off') and x.get('min') else html.escape(x['title'])) for x in ad]
        out.append("")
    out += [f"👉 {site_url}", "", f"<i>{html.escape(note)}</i>"]
    rows = [[{"text": f"🎟️ {btn}", "url": site_url}]]
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = os.environ.get(LANGS[lang]["channel_env"])
    if not token or not chat:
        print(f"[dry-run:{lang}] coupons post -> {site_url}")
        return True
    res = _call(token, "sendMessage", {"chat_id": chat, "text": "\n".join(out), "parse_mode": "HTML",
                                      "disable_web_page_preview": "false",
                                      "reply_markup": json.dumps({"inline_keyboard": rows})})
    return bool(res.get("ok"))


def notify_owner(text: str):
    """Private message to the owner (alerts + weekly report)."""
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_OWNER_CHAT_ID")
    if not token or not chat:
        print("[owner-alert] skipped (TELEGRAM_OWNER_CHAT_ID not set)")   # text may name a community: never to the public log
        return
    _call(token, "sendMessage", {"chat_id": chat, "text": text})
