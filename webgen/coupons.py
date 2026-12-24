"""AliExpress coupon codes page (/<lang>/coupons). Codes live in config/coupons.json (refresh weekly)."""
import json
from datetime import date, datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from html import escape as esc
import urllib.parse

CFG = Path(__file__).resolve().parent.parent / "config" / "coupons.json"

T = {
    "he": dict(tab="קופונים", h1="קופונים לאליאקספרס – קודים שפעילים עכשיו", sub_new="קודי הנחה של אליאקספרס ללקוחות חדשים. מעודכן ל-{d}.", sub="קודי הנחה של אליאקספרס ישראל שפועלים לכל מי שנכנס. מעודכן ל-{d}.",
               meta="קודי קופון לאליאקספרס לפי סכום הזמנה, וקודים למשתמשים חדשים. נבדק ומתעדכן כל שבוע.",
               pub="קודים לכולם (פלטפורמה)", pub_s="תקפים עד {u}. הקוד מוזן בקופה או נבחר בחלון הקופונים בעמוד המוצר.",
               nu="קודים למשתמשים חדשים בלבד", nu_s="חלים רק על לקוחות חדשים באליאקספרס, תקפים עד {u}.",
               off="הנחה של ${o} בהזמנה מ-${m} ומעלה", copy="העתקה", copied="הועתק ✓", new="משתמש חדש בלבד",
               pick="מוצרים שעוברים את הסף:", none="חברו 2–3 מוצרים לסל כדי לעבור את הסף.",
               notes=["הקודים חלים על פריטים נבחרים ולא על כל מוצר. את התוקף על המוצר שלכם רואים בחלון הקופונים בעמוד המוצר באליאקספרס.",
                      "אפשר להשתמש בקופון אחד בלבד בכל הזמנה: או קוד או קופון מהעמוד, לא שניהם.",
                      "הקודים הם של אליאקספרס, לא שלנו. אנחנו מרכזים אותם ומעדכנים כשהם מתחלפים."],
               none_all="הקודים של השבוע הסתיימו. מתעדכנים בקרוב, הצטרפו לטלגרם כדי לקבל אותם ראשונים.", go="לדיל"),
    "es": dict(tab="Cupones", h1="Cupones de AliExpress – códigos activos ahora", sub_new="Códigos de AliExpress para clientes nuevos. Actualizado {d}.", sub="Códigos de descuento de AliExpress España para cualquier cliente. Actualizado {d}.",
               meta="Cupones y códigos promocionales de AliExpress, comprobados y actualizados cada semana. Incluye códigos para nuevos usuarios.",
               pub="Códigos para todos (plataforma)", pub_s="Válidos hasta {u}. Introduce el código al pagar o elígelo en la ventana de cupones del producto.",
               nu="Solo para nuevos usuarios", nu_s="Solo clientes nuevos de AliExpress, válidos hasta {u}.",
               off="{o} $ de descuento en pedidos desde {m} $", copy="Copiar", copied="Copiado ✓", new="Solo nuevos usuarios",
               pick="Productos que superan el mínimo:", none="Combina 2–3 productos en el carrito para llegar al mínimo.",
               notes=["Los códigos se aplican a artículos seleccionados, no a todos los productos. Comprueba el cupón en la ventana de cupones de la página del producto.",
                      "Solo se puede usar un cupón por pedido: código o cupón de la página, no ambos.",
                      "Los códigos son de AliExpress, no nuestros. Los reunimos y los actualizamos cuando cambian."],
               none_all="Los códigos de esta semana han terminado. Se actualizan pronto; únete a Telegram para recibirlos primero.", go="Ver oferta"),
    "en": dict(tab="Coupons", h1="AliExpress coupon codes – active right now", sub_new="AliExpress codes for new customers. Updated {d}.", sub="AliExpress discount codes anyone can use. Updated {d}.",
               meta="AliExpress coupon and promo codes, checked and refreshed weekly. Includes new-user codes.",
               pub="Codes for everyone (platform)", pub_s="Valid until {u}. Enter at checkout or pick it in the product page coupon window.",
               nu="New users only", nu_s="New AliExpress customers only, valid until {u}.",
               off="${o} off orders from ${m}", copy="Copy", copied="Copied ✓", new="New users only",
               pick="Products that clear the minimum:", none="Combine 2–3 products in your cart to reach the minimum.",
               notes=["Codes apply to selected items, not every product. Check the coupon window on the product page.",
                      "Only one coupon per order: a code or a page coupon, not both.",
                      "The codes belong to AliExpress, not us. We collect them and update when they change."],
               none_all="This week's codes have ended. Updating soon; join Telegram to get them first.", go="See deal"),
}


MONTHS = {"he": "ינואר פברואר מרץ אפריל מאי יוני יולי אוגוסט ספטמבר אוקטובר נובמבר דצמבר",
          "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre",
          "en": "January February March April May June July August September October November December"}
TITLE = {"he": "קופונים לאליאקספרס {m} {y} – קודים פעילים", "es": "Cupones AliExpress {m} {y} – códigos activos",
         "en": "AliExpress Coupon Codes {m} {y} – Active Now"}


TITLE_NONE = {"he": "קופונים לאליאקספרס {m} {y} – קודים חדשים בקרוב", "es": "Cupones AliExpress {m} {y} – próximos códigos",
              "en": "AliExpress Coupon Codes {m} {y} – New Codes Soon"}


def any_active(lang: str) -> bool:
    c, t = cfg(), local_today()
    return bool(_active(c["public"], t, lang) or _active(c["new_user"], t, lang) or admitad_codes(lang, c, t))


def title(lang: str) -> str:
    d = date.today()
    return (TITLE if any_active(lang) else TITLE_NONE)[lang].format(m=MONTHS[lang].split()[d.month - 1], y=d.year)


def local_today() -> str:
    return datetime.now(ZoneInfo("Asia/Jerusalem")).date().isoformat()


def cfg() -> dict:
    return json.loads(CFG.read_text(encoding="utf-8"))


def tab_label(lang: str) -> str:
    return T[lang]["tab"]


def _active(block: dict, today: str, lang: str = "") -> list:
    """Codes of a block if still valid and meant for this market (block "langs": ILCS = he only, US new-user = en only)."""
    if lang and lang not in block.get("langs", ["he", "es", "en"]):
        return []
    return block["codes"] if today <= block["valid_until"] else []


AD_T = {"he": ("קודים נוספים מאליאקספרס (מתעדכן אוטומטית)", "תקף עד {u}"),
        "es": ("Más códigos de AliExpress (actualización automática)", "Válido hasta {u}"),
        "en": ("More AliExpress codes (auto-updated)", "Valid until {u}")}


def admitad_codes(lang: str, c: dict, today: str) -> list:
    """Codes pulled from the Admitad export by tools/admitad_coupons.py, minus ones already shown."""
    shown = {x["code"] for b in ("public", "new_user") for x in _active(c[b], today, lang)}
    rows = c.get("admitad", {}).get("by_lang", {}).get(lang, [])
    return [x for x in rows if x["code"] not in shown and (not x.get("until") or x["until"] >= today)]


def _fmt_date(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{d}.{m}.{y}"


def picks(live: list, minimum: float, n: int = 4) -> list:
    ok = [d for d in live if d.get("store") == "aliexpress" and not d.get("expired") and d.get("price_usd", 0) >= minimum]
    ok.sort(key=lambda d: (d["price_usd"] > minimum * 1.8, -d["heat"]))
    return ok[:n]


WHERE = {"es": "🇪🇸 Códigos para España, en euros. En otros países pueden no funcionar.",
         "en": "🇺🇸 New-customer codes for the United States, in dollars. They may not work in other countries."}


# When a code's last day really ends, per market (the page is static: codes hide themselves in the browser, 22.12)
ENDS = {"he": "T22:59:00+02:00", "es": "T23:59:00+01:00", "en": "T23:59:00-08:00"}

CALC = {
    "he": dict(h="🧮 איזה קופון מתאים לסל שלי?", p="מזינים את סכום המוצרים בסל ({c}) ורואים איזה קוד חוסך הכי הרבה, ואם כדאי להוסיף מוצר כדי לעבור לקוד הבא.",
               l="סכום הסל ({c})", best="הקוד הטוב ביותר עכשיו: {code}. במקום {b} משלמים {n}.", nob="הסל עוד לא מגיע לסכום המינימלי של אף קוד.",
               nxt="חסרים {g} לקוד {code}. אם מוסיפים מוצר בדיוק בסכום הזה, הסך הכול יהיה {n}.", up="זול יותר מהסל הנוכחי ב-{d}.", dn="יקר ב-{d} מהסל הנוכחי, אבל מקבלים עוד מוצר.", eq="אותו מחיר כמו עכשיו, עם עוד מוצר.",
               add="מוצרים מהאתר שסוגרים את הפער (קודם אלה שמשאירים את הסך הכול הנמוך ביותר):", ys="סך הכול {n}: חוסכים {d}", yd="סך הכול {n}: עוד {d}, ומקבלים את המוצר", top="זה כבר הקוד הגבוה ביותר.", bad="מזינים סכום גדול מ-0.", note="החישוב לפי סכום המוצרים בלי משלוח. הקודים חלים רק על פריטים שמשתתפים במבצע; לבדוק בקופה לפני תשלום. קישורי המוצרים הם קישורי שותפים."),
    "es": dict(h="🧮 ¿Qué cupón conviene a mi cesta?", p="Escribe el importe de los productos de tu cesta ({c}) y verás qué código ahorra más y si compensa añadir algo para llegar al siguiente.",
               l="Importe de la cesta ({c})", best="Mejor código ahora: {code}. En vez de {b} pagas {n}.", nob="La cesta aún no llega al mínimo de ningún código.",
               nxt="Te faltan {g} para {code}. Si añades un producto por ese importe exacto, el total será {n}.", up="Es {d} más barato que tu cesta actual.", dn="Es {d} más que ahora, pero te llevas otro producto.", eq="Pagas lo mismo que ahora, con un producto más.",
               add="Productos de la web que cubren la diferencia (primero los que dejan el total más bajo):", ys="Total {n}: ahorras {d}", yd="Total {n}: +{d} y te llevas el producto", top="Ya tienes el código más alto.", bad="Escribe un importe mayor que 0.", note="Cálculo sobre los productos, sin envío. Los códigos solo valen para artículos participantes; compruébalo al pagar. Los enlaces de productos son de afiliado."),
}


def calculator(lang: str, live: list, codes: list, click) -> str:
    """Cart calculator: best code now, gap to the next one, site products that close the gap. Works on min spend (>=)."""
    if lang not in CALC or not codes or not click:
        return ""
    from engine.core import LANGS
    rate, t = LANGS[lang]["currency_rate_from_usd"], CALC[lang]
    cur = codes[0].get("cur") or "$"
    k = 1.0 if cur == "$" else rate      # page prices of suggested items, in the codes' currency
    rows = [dict(c=x["code"], o=x["off"], m=x["min"], u=x.get("until", "")) for x in sorted(codes, key=lambda x: x["min"])]
    items = [dict(t=(d.get("title_local") or d["title"])[:60], p=round(d["price_usd"] * k, 2), i=d["image"], h=click(d, "calc"))
             for d in sorted(live, key=lambda d: -d["heat"]) if d.get("store") == "aliexpress" and d.get("price_usd") and d["price_usd"] * k <= 60]
    # keep a spread over prices, not only the hottest ones
    keep, seen = [], {}
    for x in items:
        b = int(x["p"] // 3)
        if seen.get(b, 0) < 4:
            seen[b] = seen.get(b, 0) + 1
            keep.append(x)
    data = json.dumps(dict(k=rows, i=keep, s=cur, t=t, z=ENDS[lang]), ensure_ascii=False).replace("</", "<\\/")
    quick = "".join(f'<button class="btn" type="button" data-v="{v}" style="width:auto;flex:none;padding:8px 18px">{f"{v} €" if cur == "€" else f"{cur}{v}"}</button>' for v in (30, 60, 100))
    return (f'<section class="box" id="calc" style="padding:16px 18px"><h2 style="margin-top:0">{esc(t["h"])}</h2><p>{esc(t["p"].format(c=cur))}</p>'
            f'<label for="cs"><b>{esc(t["l"].format(c=cur))}</b></label><br><input id="cs" inputmode="decimal" type="number" min="0" step="0.01" '
            f'style="font-size:1.2rem;padding:10px;width:10em;max-width:100%;margin:6px 0;border:1px solid var(--line);border-radius:10px">'
            f'<div id="cq" style="display:flex;gap:8px;flex-wrap:wrap;margin:4px 0 8px">{quick}</div>'
            f'<div id="co" aria-live="polite"></div><p class="note">{esc(t["note"])}</p></section>'
            '<script id="cd" type="application/json">' + data + '</script>'
            """<script>(function(){var D=JSON.parse(document.getElementById('cd').textContent),T=D.t,o=document.getElementById('co'),n=document.getElementById('cs');
var K=D.k.filter(function(x){return !x.u||Date.parse(x.u+D.z)>Date.now()});
function m(v){return D.s==='€'?v.toFixed(2).replace('.',',')+'\u00a0€':D.s+v.toFixed(2)}function f(s,d){return s.replace(/\\{(\\w+)\\}/g,function(_,k){return d[k]})}
function el(t,x){var e=document.createElement(t);e.textContent=x;return e}
function best(v){var b=null;K.forEach(function(x){if(v>=x.m&&(!b||x.o>b.o))b=x});return b}
document.querySelectorAll('#cq [data-v]').forEach(function(b){b.addEventListener('click',function(){n.value=b.dataset.v;n.dispatchEvent(new Event('input'))})});
n.addEventListener('input',function(){o.textContent='';var v=parseFloat(n.value);if(!K.length)return;if(!(v>0)){if(n.value!==''||n.validity.badInput)o.appendChild(el('p',T.bad));return}
var b=best(v),pay=v-(b?b.o:0);o.appendChild(el('p',b?f(T.best,{code:b.c,b:m(v),n:m(pay)}):T.nob));
var x=K.filter(function(y){return y.m>v&&y.o>(b?b.o:0)})[0];if(!x){if(b)o.appendChild(el('p',T.top));return}
var g=x.m-v,np=x.m-x.o,d=np-pay;o.appendChild(el('p',f(T.nxt,{g:m(g),code:x.c,n:m(np)})+' '+(Math.abs(d)<.005?T.eq:f(d<0?T.up:T.dn,{d:m(Math.abs(d))}))));
var p=D.i.filter(function(y){return y.p>=g}).map(function(y){var w=v+y.p,q=best(w);return {y:y,a:Math.round((w-(q?q.o:0))*100)/100}}).sort(function(a,c){return a.a-c.a||a.y.p-c.y.p}).slice(0,4);if(!p.length)return;
o.appendChild(el('b',T.add));var r=document.createElement('div');r.style.cssText='display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));margin-top:8px';
p.forEach(function(z){var y=z.y,dd=Math.round((z.a-pay)*100)/100,a=document.createElement('a');a.href=y.h;a.rel='sponsored nofollow';a.target='_blank';var i=new Image();i.src=y.i;i.alt='';i.referrerPolicy='no-referrer';i.style.cssText='width:100%;border-radius:10px';
a.appendChild(i);a.appendChild(el('div',y.t));a.appendChild(el('b',m(y.p)));a.appendChild(el('div',f(dd<0?T.ys:T.yd,{n:m(z.a),d:m(Math.abs(dd))})));r.appendChild(a)});o.appendChild(r)})})()</script>""")


def page_body(lang: str, live: list, card_fn, click=None) -> str:
    t, c = T[lang], cfg()
    today = local_today()
    pub, nu = _active(c["public"], today, lang), _active(c["new_user"], today, lang)

    go = {"he": "לאליאקספרס", "es": "Ir a AliExpress", "en": "Go to AliExpress"}[lang]
    links = {r["code"]: r.get("link") or "" for r in c.get("admitad", {}).get("by_lang", {}).get(lang, [])}

    def golink(x):                      # same Admitad coupon link for a code shown in the public block (22.12)
        u = x.get("link") or links.get(x["code"], "")
        if not u.startswith("https://"):
            return ""
        u += ("&" if "?" in u else "?") + "subid=" + urllib.parse.quote(f"{lang}_coupon_{x['code']}")
        return f' <a class="btn" href="{esc(u)}" rel="sponsored nofollow" target="_blank">{esc(go)}</a>'

    def tile(x, label=""):
        return (f'<div class="box cp"><div class="cpt"><b class="cpc">{esc(x["code"])}</b>{f"<span class=badge>{esc(label)}</span>" if label else ""}</div>'
                f'<p>{esc(t["off"].format(o=x["off"], m=x["min"]))}</p>'
                f'<button class="btn" type="button" data-code="{esc(x["code"])}" data-ok="{esc(t["copied"])}">{esc(t["copy"])}</button>{golink(x)}</div>')

    lead = t["sub_new"] if nu and not pub and not admitad_codes(lang, c, today) else t["sub"]
    ad_codes = {r["code"] for r in c.get("admitad", {}).get("by_lang", {}).get(lang, [])}
    chk = c["checked"] if pub and not {x["code"] for x in pub} <= ad_codes else max(c["checked"], c.get("admitad", {}).get("checked") or "")   # codes come from the Admitad export
    where = f"<p><b>{esc(WHERE[lang])}</b></p>" if lang in WHERE and (pub or nu or admitad_codes(lang, c, today)) else ""
    out = [f'<section class="hero"><h1>🎟️ {esc(title(lang))}</h1><p>{esc(lead.format(d=_fmt_date(chk)))}</p>{where}</section>']
    if not pub and not nu and not admitad_codes(lang, c, today):
        out.append(f'<div class="box"><p>{esc(t["none_all"])}</p></div>')
    else:
        out.append(f'<div class="box" id="allout" hidden><p>{esc(t["none_all"])}</p></div>')
    allc = [dict(x, cur="$", until=c["public"]["valid_until"]) for x in pub] + [
        x for x in admitad_codes(lang, c, today) if x.get("off") and x.get("min") and x.get("cur") == {"he": "$", "es": "€"}.get(lang)]
    out.append(calculator(lang, live, allc, click))
    from webgen import check_box
    out.append(check_box.box(lang, "coupons"))   # paste-a-link bot (22.12)
    if pub:
        out.append(f'<h2>{esc(t["pub"])}</h2><p>{esc(t["pub_s"].format(u=c["public"]["until_label"]))}</p><div class="cpgrid">')
        for x in pub:
            ps = picks(live, x["min"])
            blk = tile(x)
            rail = (f'<p><b>{esc(t["pick"])}</b></p><div class="hotbar"><div class="rail">{"".join(card_fn(d) for d in ps)}</div></div>'
                    if ps else f'<p>{esc(t["none"])}</p>')
            out.append(f'<div class="cpwrap" data-until="{c["public"]["valid_until"]}{ENDS[lang]}">{blk}{rail}</div>')
        out.append("</div>")
    if nu:
        out.append(f'<h2>{esc(t["nu"])}</h2><p>{esc(t["nu_s"].format(u=c["new_user"]["until_label"]))}</p><div class="cpgrid">'
                   + "".join(f'<div class="cpwrap" data-until="{c["new_user"]["valid_until"]}{ENDS[lang]}">{tile(x, t["new"])}</div>' for x in nu) + "</div>")
    ad = admitad_codes(lang, c, today)
    if ad:
        h, until = AD_T[lang]
        def adtile(x):
            sub = t["off"].replace("$", x.get("cur", "$")).format(o=int(x["off"]) if x["off"] == int(x["off"]) else x["off"], m=int(x["min"]) if x["min"] == int(x["min"]) else x["min"]) if x.get("off") and x.get("min") else x["title"]
            exp = f'<p><small>{esc(until.format(u=_fmt_date(x["until"])))}</small></p>' if x.get("until") else ""
            dl = f' data-until="{x["until"]}{ENDS[lang]}"' if x.get("until") else ""
            return (f'<div class="cpwrap"{dl}><div class="box cp"><div class="cpt"><b class="cpc">{esc(x["code"])}</b></div><p>{esc(sub)}</p>{exp}'
                    f'<button class="btn" type="button" data-code="{esc(x["code"])}" data-ok="{esc(t["copied"])}">{esc(t["copy"])}</button>{golink(x)}</div></div>')
        out.append(f'<h2>{esc(h)}</h2><div class="cpgrid">' + "".join(adtile(x) for x in ad) + "</div>")
    out.append("<ul>" + "".join(f"<li>{esc(n)}</li>" for n in t["notes"]) + "</ul>")
    out.append("""<style>.cpgrid{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(260px,1fr))}.cpwrap{min-width:0}
.cp .cpt{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.cpc{font-size:1.4rem;letter-spacing:1px;direction:ltr}.cp p{margin:8px 0}</style>
<script>(function(){var w=[].slice.call(document.querySelectorAll('.cpwrap')),n=0;w.forEach(function(x){if(x.dataset.until&&Date.parse(x.dataset.until)<Date.now())x.hidden=true;else n++});
if(w.length&&!n){var e=document.getElementById('allout'),c=document.getElementById('calc');if(e)e.hidden=false;if(c)c.hidden=true}})();
document.querySelectorAll('[data-code]').forEach(function(b){b.addEventListener('click',function(){var c=b.dataset.code;
function ok(){var o=b.textContent;b.textContent=b.dataset.ok;setTimeout(function(){b.textContent=o},1500)}
if(navigator.clipboard){navigator.clipboard.writeText(c).then(ok,ok)}else{ok()}})})</script>""")
    return "".join(out)
