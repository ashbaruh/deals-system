"""Promo box for the "paste a link" bot @dilim_check_bot (Ash 22.12.2026). Shown on coupons, bot pages and in the footer."""
import html

BOT = "dilim_check_bot"
T = {
    "he": dict(h="כבר בחרתם מוצר באליאקספרס?", p="הדביקו את הקישור (גם מהאפליקציה) ב-@dilim_check_bot ותקבלו מיד: המחיר שראינו, קופון שמתאים וקישור קנייה. חינם.", b="🔎 לבדיקת קישור בטלגרם", f="בדיקת קישור"),
    "es": dict(h="¿Ya has elegido un producto en AliExpress?", p="Pega su enlace (también los de la app) en @dilim_check_bot y al momento recibes el precio que hemos visto, el cupón que encaja y un enlace de compra. Gratis.", b="🔎 Comprobar un enlace en Telegram", f="Comprobar enlace"),
    "en": dict(h="Already picked a product on AliExpress?", p="Paste its link (app share links too) into @dilim_check_bot and get, instantly, the price we've seen, the coupon that fits and a buy link. Free.", b="🔎 Check a link in Telegram", f="Check a link"),
}


def url(lang: str, place: str) -> str:
    return f"https://t.me/{BOT}?start={lang}_{place}"


def box(lang: str, place: str) -> str:
    t, e = T[lang], html.escape
    return (f'<section class="box" id="check" style="padding:16px 18px"><h2 style="margin-top:0">{e(t["h"])}</h2><p>{e(t["p"])}</p>'
            f'<a class="btn main" rel="noopener" href="{url(lang, place)}">{e(t["b"])}</a></section>')
