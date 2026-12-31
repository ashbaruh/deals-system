"""Static site generator: /he/ /es/ /en/ with hreflang, sitemap, deal pages."""
from __future__ import annotations

import html
import hashlib
import json
import os
import re
import shutil
from datetime import date, timedelta
from pathlib import Path

from engine.core import DATA, LANGS, ROOT, SETTINGS, out_of_season
from webgen import coupons as COUPONS

OUT = ROOT / "public"
BASE = (os.environ.get("SITE_BASE_URL") or SETTINGS["site_base_url"]).rstrip("/")
CLICK_BASE = os.environ.get("CLICK_BASE_URL", "").rstrip("/")   # Cloudflare Worker, optional

UI = {
    "he": {"search": "חיפוש דיל...", "hot": "🔥 הכי חמים עכשיו", "tab_hot": "חמים", "tab_new": "חדשים",
           "tab_off": "ההנחה הגדולה", "today": "היום", "yday": "אתמול", "at": "באלי אקספרס", "cta": "באליאקספרס ↗", "ev_cta": "לכל הדילים",
           "join_box": "כל דיל חדש ישר לטלגרם", "alert_box": "מחכים למוצר מסוים? הבוט ישלח הודעה כשיש עליו דיל",
           "how_box": "איך אנחנו בודקים", "how_short": "ההנחה מחושבת מול מחיר החנות, או מול היסטוריית המחיר כשיש מספיק נתונים.",
           "cats": "קטגוריות", "prev": "הקודם", "next": "הבא", "none_found": "לא נמצאו דילים. נסו מילה אחרת."},
    "es": {"search": "Buscar oferta...", "hot": "🔥 Lo más caliente ahora", "tab_hot": "Calientes", "tab_new": "Nuevos",
           "tab_off": "Mayor descuento", "today": "Hoy", "yday": "Ayer", "at": "en AliExpress", "cta": "Ver en AliExpress", "ev_cta": "Ver ofertas",
           "join_box": "Cada oferta nueva directa a Telegram", "alert_box": "¿Esperas un producto? El bot te avisa cuando baje",
           "how_box": "Cómo lo comprobamos", "how_short": "El descuento se calcula sobre el precio de la tienda, o sobre el historial cuando hay datos suficientes.",
           "cats": "Categorías", "prev": "Anterior", "next": "Siguiente", "none_found": "No hay ofertas. Prueba otra palabra."},
    "en": {"search": "Search deals...", "hot": "🔥 Hottest right now", "tab_hot": "Hottest", "tab_new": "Newest",
           "tab_off": "Biggest discount", "today": "Today", "yday": "Yesterday", "at": "at AliExpress", "cta": "On AliExpress ↗", "ev_cta": "See deals",
           "join_box": "Every new deal straight to Telegram", "alert_box": "Waiting for something? The bot pings you when it drops",
           "how_box": "How we check", "how_short": "Discounts are measured against the store price, or price history when we have enough data.",
           "cats": "Categories", "prev": "Previous", "next": "Next", "none_found": "No deals found. Try another word."},
}
ICONS = {"nails": "💅", "coffee": "☕", "fashion": "👗", "audio": "🎧", "home": "🏠", "tech": "📱", "tools": "🔧",
         "car": "🚗", "dashcam": "📹", "watch": "⌚", "power": "⚡", "pets": "🐾", "sports": "⛺", "kids": "🧸", "shoes": "👟", "appliances": "🔌", "dollar": "💲", "christmas": "🎄", "brands": "🏷️"}

CSS = """.tgfab{position:fixed;bottom:14px;inset-inline:12px;margin:auto;max-width:560px;z-index:50;display:flex;align-items:center;gap:6px;background:#177aa9;color:#fff;border-radius:999px;box-shadow:0 8px 24px rgba(0,0,0,.25);padding:4px 6px 4px 4px}.tgfab[hidden]{display:none}.tgfab-go{flex:1;color:#fff;text-decoration:none;padding:10px 14px;font-size:15px;display:flex;gap:8px;align-items:center;justify-content:center;flex-wrap:wrap}.tgfab-go b{background:#fff;color:#177aa9;border-radius:999px;padding:4px 12px}.tgfab button{background:transparent;border:0;color:#fff;font-size:22px;cursor:pointer;padding:0 10px}

:root{--page:#eef0f4;--card:#fff;--ink:#1b1f26;--muted:#69707d;--line:#dfe3ea;--hot:#ff3b30;--hot2:#ff8a00;
--price:#e8590c;--save:#12804a;--save-bg:#e2f5ea;--btn:#cf4a00;--chip:#f4f5f8}
@media (prefers-color-scheme:dark){:root{--page:#16181d;--card:#1f232a;--ink:#eef0f4;--muted:#9aa1ad;--line:#2e333c;--chip:#272c34;--save-bg:#173326}}
[hidden]{display:none!important}*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--page);color:var(--ink);font:15px/1.5 Rubik,system-ui,-apple-system,"Segoe UI",Arial,sans-serif}
a{color:inherit;text-decoration:none}img{display:block}
.wrap{max-width:1200px;margin:0 auto;padding:0 16px}
:focus-visible{outline:3px solid var(--btn);outline-offset:2px}
header{background:var(--card);border-bottom:1px solid var(--line);position:sticky;top:0;z-index:20}
@media(max-width:760px){header{position:static}}
.ended{margin:18px 0 0;padding:14px 18px;border-radius:14px;background:var(--card);border:2px solid #d92d20}.ended b{font-size:1.1rem}.ended a{text-decoration:underline;font-weight:700}.price.old{color:var(--muted)}
.top{display:flex;align-items:center;gap:14px;padding:10px 0}
.brand{display:flex;align-items:center;gap:6px;font-weight:800;font-size:1.25rem;white-space:nowrap}
.brand b{background:linear-gradient(90deg,var(--hot),var(--hot2));-webkit-background-clip:text;background-clip:text;color:transparent}
.search{flex:1;min-width:0;position:relative}
.search input{width:100%;font:inherit;padding:10px 16px;border:1px solid var(--line);border-radius:999px;background:var(--chip);color:var(--ink)}
.acts{display:flex;gap:8px;align-items:center}
.btn{display:inline-flex;align-items:center;gap:6px;padding:9px 16px;border-radius:999px;font-weight:600;white-space:nowrap;border:1px solid var(--line);background:var(--card)}
.btn.main{background:var(--btn);border-color:var(--btn);color:#fff}
.langs{display:flex;gap:14px;font-size:.85rem;color:var(--muted)}.langbar{justify-content:flex-end;padding-top:8px}.langbar a{padding:2px 0}.langs a.on{color:var(--ink);font-weight:700}
.cats{display:flex;flex-wrap:wrap;gap:8px;padding:8px 0 10px}
@media(max-width:760px){.cats{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}}.cats::-webkit-scrollbar{display:none}
.cats a{flex:none;padding:6px 14px;border-radius:999px;background:var(--chip);font-size:.9rem}
.cats a.on{background:var(--ink);color:var(--card)}
.catsf{display:flex;flex-wrap:wrap;align-items:center;gap:0 8px}.catsf details[open]{flex-basis:100%}.catsf details .cats{flex-wrap:wrap;overflow:visible}
.catsf summary{list-style:none;cursor:pointer;display:inline-block;padding:6px 14px;border-radius:999px;border:1px solid var(--line);font-size:.9rem}.catsf summary::-webkit-details-marker{display:none}
.event{background:linear-gradient(100deg,#e5174f,#ff5a36);color:#fff}
.event .wrap{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:14px 16px;font-weight:700;font-size:1.1rem}
.event a{border:1.5px solid #fff;border-radius:999px;padding:6px 14px;font-size:.9rem;white-space:nowrap}
h2{font-size:1.3rem;margin:22px 0 12px}
.hotbar{position:relative}
.rail{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;padding:2px 2px 12px;scrollbar-width:thin}
.hcard{flex:0 0 200px;scroll-snap-align:start;background:var(--card);border-radius:14px;overflow:hidden;border:1px solid var(--line);position:relative}
.hcard img{width:100%;aspect-ratio:1;object-fit:cover;background:var(--chip)}
.hcard .in{padding:10px}.hcard .t{font-size:.88rem}
.arrow{position:absolute;top:40%;width:40px;height:40px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--ink);font-size:1.2rem;cursor:pointer;box-shadow:0 2px 8px rgba(20,24,32,.15)}
.arrow.prev{inset-inline-start:-14px}.arrow.next{inset-inline-end:-14px}
@media(max-width:760px){.arrow{display:none}}
.deg{position:absolute;top:8px;inset-inline-start:8px;background:var(--card);color:var(--hot);font-weight:800;font-size:.85rem;padding:3px 9px;border-radius:999px;box-shadow:0 1px 4px rgba(20,24,32,.2)}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:20px;align-items:start;padding-bottom:30px}
@media(max-width:900px){.layout{grid-template-columns:1fr}.side{display:none}}
.tabs{display:flex;gap:4px;border-bottom:1px solid var(--line);margin-bottom:12px}
.tabs button{font:inherit;font-weight:600;background:none;border:0;border-bottom:3px solid transparent;padding:10px 12px;color:var(--muted);cursor:pointer}
.tabs button.on{color:var(--ink);border-color:var(--btn)}
.list{display:flex;flex-direction:column;gap:10px}
.deal-row{display:grid;grid-template-columns:150px minmax(0,1fr);gap:14px;background:var(--card);border-radius:14px;padding:12px;border:1px solid var(--line)}
.deal-row .pic{position:relative}.deal-row img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:10px;background:var(--chip)}
.meta{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:.82rem;color:var(--muted)}
.temp{color:var(--hot);font-weight:800;font-size:.95rem;border:1px solid var(--line);border-radius:999px;padding:1px 10px}
.t{font-weight:600;line-height:1.35;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin:6px 0}
.deal-row .t{font-size:1.05rem}
.prices{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}
.price{color:var(--price);font-weight:800;font-size:1.35rem}.hcard .price{font-size:1.1rem}
.was{color:var(--muted);text-decoration:line-through;font-size:.9rem}
.pct.joom{background:#7B3FE4}.pct{background:#d92d20;color:#fff;font-weight:800;font-size:1.15rem;line-height:1.3;padding:2px 10px;border-radius:8px;letter-spacing:.01em}
.row-foot{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:10px}
.go-btn{background:var(--btn);color:#fff;font-weight:700;padding:8px 18px;border-radius:999px;white-space:nowrap}
.expired{opacity:.5}.expired .go-btn{display:none}
@media(max-width:600px){.row-foot{flex-wrap:wrap}.deal-row{grid-template-columns:96px minmax(0,1fr);gap:10px;padding:10px}.deal-row .t{font-size:.95rem}.price{font-size:1.15rem}
.top{flex-wrap:wrap}.brand{flex:1;font-size:1.05rem}.search{order:3;flex-basis:100%}.hcard{flex-basis:160px}.acts .btn:not(.main) .lbl{display:none}}
.box{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin-bottom:14px}
.box h3{margin:0 0 6px;font-size:1rem}.box p{margin:0 0 10px;color:var(--muted);font-size:.9rem}
.box .btn{width:100%;justify-content:center}
.side .cl{display:flex;flex-direction:column}.side .cl a{padding:7px 0;border-bottom:1px solid var(--line)}
.deal{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px;padding:24px 0}
@media(max-width:760px){.deal{grid-template-columns:1fr}}
.deal img{width:100%;border-radius:14px;border:1px solid var(--line);background:var(--card)}
.deal h1{font-size:1.4rem;line-height:1.3}
.badges{display:flex;gap:6px;flex-wrap:wrap}.badge{font-size:.8rem;padding:2px 9px;border-radius:999px;background:var(--chip)}
.badge.off{background:var(--hot);color:#fff;font-weight:800;font-size:1.6rem;padding:4px 14px;border-radius:10px}.badge.heat{color:var(--hot);font-weight:700}
.go{display:block;text-align:center;background:var(--btn);color:#fff;padding:14px;border-radius:999px;font-weight:800;font-size:1.1rem;margin:16px 0}
.note,.foot{color:var(--muted);font-size:.85rem}
.chart{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px}
.hero{padding:22px 0 6px}.hero[style*="gradient"]{padding:22px 18px 18px;border-radius:14px;margin-top:14px}.hero h1{margin:0 0 6px;font-size:1.6rem}.hero p{margin:0;color:var(--muted)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px;padding:6px 0 30px}
.empty{padding:40px 0;color:var(--muted)}
footer{background:var(--card);border-top:1px solid var(--line);padding:20px 0 40px}
footer a{text-decoration:underline}
@media (prefers-reduced-motion:reduce){.rail{scroll-behavior:auto}}
"""

SOURCES = ["tt", "yt", "ig", "pin", "tg", "fb", "wa", "rd", "qa"]   # tiktok youtube instagram pinterest telegram facebook whatsapp reddit
# Visit source for Admitad subid1. External ?ref= wins; without it a known search/AI/social referrer is used.
# Internal banners use ?slot= so they never overwrite where the visitor came from. A source expires after 7 days.
from webgen.bot_page import P as BOTP  # noqa: E402
from webgen import check_box as CHECKB  # noqa: E402
REF_JS = """<script>(function(){var K="src2",now=Date.now(),ref=null;
try{ref=new URLSearchParams(location.search).get("ref")}catch(e){}
if(!ref){try{var h=document.referrer?new URL(document.referrer).hostname:"";
if(h&&!/(^|\\.)dealim\\.net$/.test(h)){var m=[[/(^|\\.)google\\./,"s_google"],[/(^|\\.)bing\\.com$/,"s_bing"],[/duckduckgo/,"s_ddg"],[/chatgpt\\.com$|openai\\.com$/,"ai_gpt"],[/perplexity\\.ai$/,"ai_pplx"],[/gemini\\.google/,"ai_gemini"],[/facebook\\.com$/,"r_fb"],[/quora\\.com$/,"r_quora"],[/youtube\\.com$/,"r_yt"],[/tiktok\\.com$/,"r_tt"],[/htmag\\.co\\.il$/,"r_htmag"],[/dtown\\.co\\.il$/,"r_dtown"]];
if(/gemini\\.google/.test(h))ref="ai_gemini";else for(var i=0;i<m.length;i++)if(m[i][0].test(h)){ref=m[i][1];break}}}catch(e){}}
try{if(ref)localStorage.setItem(K,JSON.stringify({r:ref.replace(/[^\\w-]/g,"").slice(0,24),t:now}))}catch(e){}
document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href]");if(!a)return;var h=a.getAttribute("href");if(!/admitad|\\/g\\/|rzekl|aliexpress/.test(h)||/subid1=/.test(h))return;var r=null;try{var o=JSON.parse(localStorage.getItem(K)||"null");if(o&&now-o.t<6048e5)r=o.r}catch(x){}if(r)a.setAttribute("href",h+(h.indexOf("?")>-1?"&":"?")+"subid1="+encodeURIComponent(r))},true)})()</script>"""
JS = """<script>
(function(){
var q=document.getElementById('q'),f=document.querySelector('.search'),list=document.getElementById('list'),none=document.getElementById('none');
var L=document.documentElement.lang,idx=null,busy=false,res=null,tabs=document.querySelector('.tabs');
function filt(){if(!list)return;var v=(q.value||'').trim().toLowerCase();
 if(!v){list.hidden=false;if(tabs)tabs.hidden=false;if(res)res.hidden=true;if(none)none.hidden=true;return}
 if(!idx){if(!busy){busy=true;fetch('/'+L+'/search.json').then(function(r){return r.json()}).then(function(j){idx=j;busy=false;filt()}).catch(function(){busy=false})}return}
 var w=v.split(/\\s+/),hit=idx.filter(function(x){var s=(x[0]+' '+x[5]).toLowerCase();return w.every(function(k){return s.indexOf(k)>-1})}).slice(0,60);
 if(!res){res=document.createElement('div');res.className='grid';res.id='found';list.parentNode.insertBefore(res,list)}
 res.textContent='';hit.forEach(function(x){var a=document.createElement('a');a.className='hcard';a.href=x[1].charAt(0)=='/'?x[1]:'/'+L+'/deal/'+x[1];
  var i=document.createElement('img');i.src=x[3];i.alt=x[0].slice(0,80);i.loading='lazy';i.referrerPolicy='no-referrer';a.appendChild(i);
  var d=document.createElement('div');d.className='in';var t=document.createElement('div');t.className='t';t.textContent=x[0];d.appendChild(t);
  var p=document.createElement('div');p.className='prices';var s=document.createElement('span');s.className='price';var b=document.createElement('bdi');b.textContent=x[2];s.appendChild(b);p.appendChild(s);
  if(x[4]){var c=document.createElement('span');c.className='pct';var e=document.createElement('bdi');e.textContent='-'+x[4]+'%';c.appendChild(e);p.appendChild(c)}
  d.appendChild(p);a.appendChild(d);res.appendChild(a)});
 res.hidden=!hit.length;list.hidden=true;if(tabs)tabs.hidden=true;if(none){none.textContent=hit.length?"":none.dataset.t;none.hidden=hit.length>0}}
if(f&&document.getElementById('list'))f.addEventListener('submit',function(e){e.preventDefault()});
if(q){q.addEventListener('input',filt);var p=new URLSearchParams(location.search).get('q');if(p&&list){q.value=p;filt();}}
document.querySelectorAll('.tabs button').forEach(function(b){b.addEventListener('click',function(){
 document.querySelectorAll('.tabs button').forEach(function(x){x.classList.toggle('on',x===b);x.setAttribute('aria-selected',x===b)});
 var k=b.dataset.k,mid=list.querySelector('.midcta'),rows=[].slice.call(list.querySelectorAll('.deal-row'));
 rows.sort(function(a,c){return parseFloat(c.dataset[k])-parseFloat(a.dataset[k])});
 rows.forEach(function(r){list.appendChild(r)});if(mid&&rows[8])list.insertBefore(mid,rows[8]);});});
var rail=document.getElementById('rail'),rtl=document.dir==='rtl';
document.querySelectorAll('.arrow').forEach(function(a){a.addEventListener('click',function(){
 var d=(a.classList.contains('next')?1:-1)*(rtl?-1:1)*rail.clientWidth*0.8;
 rail.scrollBy({left:d,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});});});
})();
</script>"""


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def slug(title: str, pid: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:60] or "deal"
    return f"{base}-{re.sub(r'[^a-z0-9]', '', pid.split(':')[-1].lower())[-10:]}"


def money(usd: float, lang: str) -> str:
    c = LANGS[lang]
    v = usd * c["currency_rate_from_usd"]
    return f"<bdi>{_fmt(v, lang) if lang != 'he' else f'{v:,.2f} ' + c['currency']}</bdi>"


def _fmt(v: float, lang: str) -> str:
    """€: Spanish format, 1.234,56 €."""
    if lang == "es":
        return f"{v:,.2f}".translate(str.maketrans(",.", ".,")) + "\u00a0€"
    return f"{LANGS[lang]['currency']}{v:,.2f}"


def plain(usd: float, lang: str) -> str:
    c = LANGS[lang]
    return _fmt(usd * c["currency_rate_from_usd"], lang)


SEO_WORDS = {'he': ('דילים ומבצעים באלי אקספרס', 'מחיר באלי אקספרס'), 'es': ('ofertas y chollos de AliExpress', 'precio en AliExpress'), 'en': ('AliExpress deals & discounts', 'AliExpress price')}  # search words in <title>: what people type into Google


def click_url(d: dict, src: str = "site") -> str:
    """Affiliate link tagged with where the click came from (Admitad subid): lang_source_niche."""
    url = d["url"]
    if "admitad" in url or "/g/" in url:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}subid={d['lang']}_{src}_{d.get('niche') or 'x'}"
    if CLICK_BASE:
        return f"{CLICK_BASE}/go/{d['lang']}/{d['niche']}?u={html.escape(url)}"
    return url


_HTML_LINK = __import__("re").compile(r'((?:href|content)="(?:https://dealim\.net)?/(?:he|es|en)/[^"]*?)\.html"')


def clean_urls(html_: str) -> str:
    """Cloudflare Pages answers /x.html with a 308 to /x: link, canonical and sitemap to /x directly
    so Google never meets a redirect ("Page with redirect" = not indexed)."""
    return _HTML_LINK.sub(r'\1"', html_)


FOOT_AUDIO = {"he": "מה מחבר את ציוד האודיו", "es": "Asesor de audio gratis", "en": "Free audio advisor"}   # one plain link from every page (30.12.2026)
ALL_CATS = {"he": "כל הקטגוריות", "es": "Todas las categorías", "en": "All categories"}


def page(lang: str, path: str, title: str, desc: str, body: str, alt_paths: dict | None = None,
         schema: dict | None = None, active: str = "", top: str = "", og_image: str = "",
         hreflang_self: bool = False, robots: str = "max-image-preview:large", focus: tuple | None = None, no_he: bool = False) -> str:
    """focus: tool/guide pages. Only the tabs named here stay visible; all other categories fold into one button (Ash 22.12.2026)."""
    c = LANGS[lang]
    u = UI[lang]
    og_image = og_image or f"{BASE}/og/site-{lang}.png"      # every page has a share preview (22.12)
    alts = alt_paths or {l: path.replace(f"/{lang}/", f"/{l}/", 1) for l in LANGS}
    if hreflang_self:     # page exists in one language only (deal pages): no false equivalents
        hreflang = f'<link rel="alternate" hreflang="{lang}" href="{BASE}{path}">'
    else:
        hreflang = "".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{p}">' for l, p in alts.items() if not (no_he and l == "he"))   # no_he: the Hebrew switch goes to a related page, not a translation
        hreflang += f'<link rel="alternate" hreflang="x-default" href="{BASE}{alts.get("en", path)}">'
    langs = "".join(
        f'<a class="{"on" if l == lang else ""}" href="{alts[l]}" hreflang="{l}">{esc(LANGS[l]["name"])}</a>'
        for l in (sorted(LANGS, key=lambda x: x != lang) if focus is not None else LANGS))
    s = c["strings"]
    tg = tg_url(lang, "coupons" if active == "coupons" else "site")
    bot = f"https://t.me/{SETTINGS.get('bot_username', 'dilim_deals_bot')}"
    fab = f'<a href="{tg}" class="tgfab-go">✈ <span>{esc(u["join_box"])}</span> <b>{esc(s["join_channel"])}</b></a>'
    if lang in DAILY:
        fab = (f'<a href="{daily_url(lang, "fab", active or "")}" rel="noopener" class="tgfab-go" style="padding-inline:8px 0"><b style="white-space:nowrap;padding:5px 10px">🔔 {esc(DAILY[lang][3])}</b></a>'
               f'<a href="{tg}" style="color:#fff;padding:10px 6px;font-size:14px;white-space:nowrap">✈ {esc(DAILY[lang][2])}</a>')
    cats = f'<a class="{"on" if active == "all" else ""}" href="/{lang}/">🔥 {esc(u["tab_hot"])}</a>'
    if len(SETTINGS.get("talia_picks", [])) >= 4:
        cats += f'<a class="{"on" if active == "talia" else ""}" href="/{lang}/talia.html">👗 {esc(TALIA[lang]["t"])}</a>'
    cats += f'<a class="{"on" if active == "coupons" else ""}" href="/{lang}/coupons.html">🎟️ {esc(COUPONS.tab_label(lang))}</a>'
    cats += "".join(
        f'<a class="{"on" if active == k else ""}" href="/{lang}/niche/{k}.html">{ICONS.get(k, "")} {esc(n["title"])}</a>'
        for k, n in c["niches"].items() if k != "brands" or k in ACTIVE.get(lang, ()))   # brands: shown once filled
    catnav = f'<nav class="cats" aria-label="{esc(u["cats"])}">{cats}</nav>'
    if focus is not None:
        links = re.findall(r"<a class=.*?</a>", cats, re.S)
        keep = [a for a in links if any(f'href="/{lang}/{x}"' in a for x in ("", "coupons.html", *(f"niche/{k}.html" for k in focus)))]
        rest = [a for a in links if a not in keep]
        catnav = (f'<div class="catsf"><nav class="cats" aria-label="{esc(u["cats"])}">{"".join(keep)}</nav>'
                  f'<details><summary>☰ {esc(ALL_CATS[lang])}</summary><nav class="cats">{"".join(rest)}</nav></details></div>')
    ld = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>' if schema else ""
    return clean_urls(f"""<!doctype html><html lang="{lang}" dir="{c['dir']}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="p:domain_verify" content="1e16ad74537698ca877e7bbcb5a11d91"/><title>{esc(title)}</title>
<meta name="robots" content="{robots}"><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{BASE}{path}">{hreflang}
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">{f'<meta property="og:image" content="{esc(og_image)}"><meta name="twitter:card" content="summary_large_image">' if og_image else ''}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;600;800&display=swap" rel="stylesheet">
<style>{CSS}</style>{ld}</head><body>
<header><div class="wrap"><nav class="langs langbar" aria-label="Language">{langs}</nav><div class="top"><a class="brand" href="/{lang}/">🔥 <b>{esc(c['site_title'].split('|')[0].strip())}</b></a>
<form class="search" action="/{lang}/" role="search"><input id="q" name="q" type="search" placeholder="{esc(u['search'])}" aria-label="{esc(u['search'])}"></form>
<div class="acts"><a class="btn main" href="{tg}">✈ Telegram</a></div></div>
{catnav}</div></header>
{top}<main class="wrap">{body}</main>
<div class="tgfab" id="tgfab" hidden>{fab}<button type="button" aria-label="close" onclick="this.parentNode.hidden=true;try{{localStorage.setItem('tgfab','x')}}catch(e){{}}">×</button></div>
<script>(function(){{var f=document.getElementById("tgfab");var x=null;try{{x=localStorage.getItem("tgfab")}}catch(e){{}}if(x)return;var shown=false;function on(){{if(!shown&&scrollY>500){{f.hidden=false;shown=true}}}}addEventListener("scroll",on,{{passive:true}});setTimeout(function(){{if(!shown){{f.hidden=false;shown=true}}}},12000)}})()</script>
<footer><div class="wrap foot"><p><b>{esc(s.get('not_store', ''))}</b></p><p>{esc(s['disclosure'])}</p>
<p><a href="/{lang}/about.html">{esc(s.get('about_title', 'About'))}</a> &nbsp; <a href="/{lang}/how.html">{esc(s['how_title'])}</a> &nbsp; <a href="/{lang}/audio-setup.html">🎧 {esc(FOOT_AUDIO[lang])}</a> &nbsp; <a href="{tg}">{esc(s['join_channel'])}</a> &nbsp; <a href="{bot}">🔔 {esc(s.get('alert_cta', 'Alerts'))}</a>{f' &nbsp; <a href="/{lang}/bot.html">🤖 {esc(BOTP[lang]["nav"])}</a>' if lang in BOTP else ''} &nbsp; <a href="{CHECKB.url(lang, 'footer')}" rel="noopener">🔎 {esc(CHECKB.T[lang]['f'])}</a></p></div></footer>
{JS}{REF_JS}<script>try{{localStorage.setItem("lang","{lang}")}}catch(e){{}}</script></body></html>""")


def when(d: dict, lang: str) -> str:
    day = d.get("day", "")
    if not day:
        return ""
    delta = (date.today() - date.fromisoformat(day)).days
    return UI[lang]["today"] if delta <= 0 else UI[lang]["yday"] if delta == 1 else day[8:10] + "/" + day[5:7]


def title_of(d: dict) -> str:
    return d.get("title_local") or d["title"]


def _off(d: dict) -> bool:
    """Joom showcase items have no reference price: show the price only, never a fake %.
    Joom/ChicMe drops above 60% come from odd earlier feed prices (a €174 baby powder): price only too (22.12)."""
    if d.get("discount", 0) > SETTINGS.get("max_shown_discount", 0.75):
        return False      # the shop's own "original price" is not believable: show the price alone (22.12)
    return 0.05 <= d.get("discount", 0) and not (d.get("store") in STORE_NAMES and d["discount"] > SETTINGS.get("joom_max_discount", 0.6))


STORE_NAMES = {"joom": "Joom", "chicme": "ChicMe"}
STORE_HE = {"joom": "ג׳ום", "chicme": "ChicMe"}


def store_label(txt: str, store: str) -> str:
    """Button/label text written for AliExpress, with the item's real store."""
    if store not in STORE_NAMES:
        return txt
    return txt.replace("AliExpress", STORE_NAMES[store]).replace("אלי אקספרס", STORE_HE[store]).replace("אליאקספרס", STORE_HE[store])


def store_name(d: dict) -> str:
    return "AliExpress" if d.get("store") == "aliexpress" else STORE_NAMES.get(d.get("store", ""), "Joom")


def _pct_html(d: dict) -> str:
    if not _off(d) and d.get("store") == "aliexpress":
        return ""   # no was-price: show the price alone
    return f'<span class="pct"><bdi>-{round(d["discount"] * 100)}%</bdi></span>' if _off(d) else f'<span class="pct joom">{store_name(d)}</span>'


def card(d: dict) -> str:
    """Compact vertical card (carousel, category and event grids)."""
    lang = d["lang"]
    cls = "hcard expired" if d.get("expired") else "hcard"
    deg = f'<span class="deg"><bdi>{round(d["heat"])}°</bdi></span>' if _off(d) else ""
    return f"""<a class="{cls}" href="/{lang}/deal/{d['slug']}.html">{deg}
<img src="{esc(d['image'])}" alt="{esc(title_of(d)[:80])}" loading="lazy" referrerpolicy="no-referrer" width="200" height="200">
<div class="in"><div class="t">{esc(title_of(d))}</div>
<div class="prices"><span class="price">{money(d['price_usd'], lang)}</span>{_pct_html(d)}</div></div></a>"""


def _pick_price(x: dict, lang: str, cta: str) -> str:
    if not x.get("price_usd"):
        return f'<span class="pct joom">{esc(cta)}</span>'
    out = f'<span class="price">{money(x["price_usd"], lang)}</span>'
    if x.get("psu_usd"):   # the shop's preselected option has no power supply: say so and give the price with one
        t = {"he": "בלי ספק כוח. עם ספק: {p}", "es": "sin fuente. Con fuente: {p}", "en": "no power supply. With one: {p}"}[lang]
        out += f'<small style="flex-basis:100%">{t.format(p='<span style="white-space:nowrap">' + money(x["psu_usd"], lang) + "</span>")}</small>'
    lst = x.get("list_usd")
    if lst and lst > x["price_usd"] * 1.05:
        out += f'<span class="pct"><bdi>-{round((1 - x["price_usd"] / lst) * 100)}%</bdi></span>'
    return out


def audio_og_image() -> str:
    """Link preview for niche/audio: a hand-checked amp/DAC photo, not whatever feed item happens to be first
    (the Joom feed put a K-pop album cover there)."""
    bad = set(SETTINGS.get("audiophile_blocked_ids", []))
    ps = [x for x in SETTINGS.get("audiophile_picks", []) if x["id"] not in bad and x.get("img")]
    main = [x for x in ps if any(b in x.get("name", "") for b in ("Fosi", "AIYIMA", "SMSL", "Topping"))]
    return (main or ps)[0]["img"] if ps else ""


def chifi_banner(lang: str) -> str:
    """Link from the audio category to the Chi-Fi anchor guide (es/en only, Ash 18.12)."""
    from webgen import chifi_guide as CG
    if lang == "he":
        from webgen import audio_setup as AS
        return AS.strip(lang, "niche_audio") if AS.ready(SETTINGS) else ""
    if not CG.items(SETTINGS):
        return ""
    t, c = CG.STRIP[lang]
    from webgen import audio_setup as AS
    from webgen import gear_pages as GP
    from webgen import phono_guide as PG
    from webgen import dongle_guide as DGL
    return GP.slot_link(lang, "niche_audio") + (AS.strip(lang, "niche_audio") if AS.ready(SETTINGS) else "") + (PG.banner(SETTINGS) if lang == "es" else "") + (DGL.banner(SETTINGS) if lang == "es" else "") + (f'<a href="/{lang}/guide/{CG.SLUG}.html?slot=niche_audio" style="display:block;margin:16px 0;padding:14px 18px;border-radius:14px;'
            f'background:linear-gradient(90deg,#0d1b2a,#1b998b);color:#fff;font-weight:700;text-decoration:none">🎧 {esc(t)} → {esc(c)}</a>')


def kb_banner(lang: str, deals: list) -> str:
    """Link from the brands category to the Royal Kludge keyboard guide (es only, 22.12.2026)."""
    from webgen import kb_guide as KG
    if lang != "es" or not KG.ready(deals):
        return ""
    return (f'<a href="/es/guide/{KG.SLUG}.html?slot=niche_brands" style="display:block;margin:16px 0;padding:14px 18px;border-radius:14px;'
            f'background:linear-gradient(90deg,#1f2937,#6d28d9);color:#fff;font-weight:700;text-decoration:none">⌨️ Royal Kludge S85, RK84 y alternativas: guía de teclados mecánicos →</a>')


def mouse_banner(lang: str) -> str:
    from webgen import mouse_guide as MG
    return MG.banner(SETTINGS) if lang == "es" else ""


def deck_banner(lang: str, slot: str) -> str:
    from webgen import deck_guide as DG
    return DG.banner(lang, slot, SETTINGS)


def iem_banner(lang: str) -> str:
    from webgen import iem_guide as IG
    return IG.banner() if lang == "en" and len(IG.items(SETTINGS)) >= 3 else ""


def picks_rail(lang: str) -> str:
    """Ash's audiophile picks (Zidoo, Aiyima, Fosi, Hidizs, Shanling...): official-store items that are not in
    the Admitad feed, so we have no price history -> no price or % is shown, only a link to the live price."""
    import urllib.parse
    # No commission = not shown (Ash). Manual picks skip the feed's commission check, so block here:
    # listings/stores the AliExpress affiliate bar marked ineligible, or removed listings.
    bad_ids = set(SETTINGS.get("audiophile_blocked_ids", []))
    bad_stores = set(SETTINGS.get("audiophile_blocked_stores", []))
    ps = sorted((x for x in SETTINGS.get("audiophile_picks", [])
                 if x["id"] not in bad_ids and x.get("store") not in bad_stores),
                key=lambda x: -(1 - x["price_usd"] / x["list_usd"]) if x.get("list_usd") and x.get("price_usd") else 0)
    if not ps:
        return ""
    base = SETTINGS.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
    h = {"es": "🎧 Selección audiófila", "en": "🎧 Audiophile picks", "he": "🎧 בחירות לאודיופילים"}[lang]
    ck = min((x["checked"] for x in ps if x.get("checked")), default="")
    ckd = f"{ck[8:10]}.{ck[5:7]}" if ck else ""
    note = {"es": f"Tiendas oficiales. Precio comprobado el {ckd}; el descuento es frente al precio de lista de la tienda. Puede cambiar.",
            "en": f"Official stores. Price checked {ckd}; discount is vs the store's list price. Prices can change.",
            "he": f"חנויות רשמיות. המחיר נבדק ב-{ckd}; ההנחה ביחס למחיר המחירון של החנות. המחיר עשוי להשתנות."}[lang]
    cta = {"es": "Ver precio actual", "en": "See current price", "he": "לצפייה במחיר"}[lang]
    cards = "".join(
        f'<a class="hcard" rel="sponsored nofollow" target="_blank" href="{esc(base + "?ulp=" + urllib.parse.quote("https://www.aliexpress.com/item/" + x["id"] + ".html", safe="") + "&subid=" + lang + "_site_picks")}">'
        f'<img src="{esc(x["img"])}" alt="{esc(x["name"])}" loading="lazy" referrerpolicy="no-referrer" width="200" height="200">'
        f'<div class="in"><div class="t">{esc(x["name"])}</div><div class="prices">{_pick_price(x, lang, cta)}</div></div></a>'
        for x in ps)
    return f'<h2>{h}</h2><p style="margin:0 0 6px;opacity:.75;font-size:.9rem">{esc(note)}</p><div class="hotbar"><div class="rail">{cards}</div></div>'


TALIA = {   # "Talia's Closet": teen fashion hand-picked by Ash's daughter (first name only, no photo - Ash's decision 27.11)
    "he": {"t": "הארון של טליה", "sub": "בגדי נערות טרנדיים מאליאקספרס – פריטים שטליה בחרה בעצמה",
           "meta": "הארון של טליה: בגדי נערות ואופנת נוער טרנדית מאליאקספרס, שנבחרו ביד. מחירים מתעדכנים, קישור ישיר למוצר.",
           "note": "המחיר נבדק ב-{d}; עשוי להשתנות.", "cta": "לצפייה במחיר"},
    "es": {"t": "El armario de Talia", "sub": "Ropa juvenil de moda en AliExpress – elegida por Talia",
           "meta": "El armario de Talia: ropa juvenil de moda y outfits para chicas en AliExpress, elegidos a mano. Precios actualizados.",
           "note": "Precio comprobado el {d}; puede cambiar.", "cta": "Ver precio actual"},
    "en": {"t": "Talia's Closet", "sub": "Trendy teen fashion from AliExpress – hand-picked by Talia",
           "meta": "Talia's Closet: trendy teen fashion and girls' outfits from AliExpress, hand-picked. Updated prices, direct product links.",
           "note": "Price checked {d}; prices can change.", "cta": "See current price"},
}


def _visible(x: dict, lang: str) -> bool:
    """COMMISSION RULE: only picks verified as commission-eligible are shown. hide_langs: Ash 21.12, shipping to Israel costs more than the item."""
    return bool(x.get("comm_ok")) and lang not in x.get("hide_langs", [])


def _ship_note(x: dict, lang: str) -> str:
    """Hebrew site only: shipping price to Israel read by hand from the item page (ship_il_usd)."""
    if lang != "he" or not x.get("ship_il_usd"):
        return ""
    return f'<div style="font-size:.8rem;opacity:.8;margin-top:4px">+ משלוח כ-{money(x["ship_il_usd"], lang)}</div>'


def talia_cards(lang: str, limit: int = 0, key: str = "talia_picks", tag: str = "talia") -> str:
    import urllib.parse
    ps = [x for x in SETTINGS.get(key, []) if _visible(x, lang)]
    if limit:
        ps = ps[:limit]
    base = SETTINGS.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
    cta = TALIA[lang]["cta"]
    return "".join(
        f'<a class="hcard" rel="sponsored nofollow" target="_blank" href="{esc(base + "?ulp=" + urllib.parse.quote("https://www.aliexpress.com/item/" + x["id"] + ".html", safe="") + "&subid=" + lang + "_site_" + tag)}">'
        f'<img src="{esc(x["img"])}" alt="{esc((x.get("name_" + lang) or x["name"])[:90])}" loading="lazy" referrerpolicy="no-referrer" width="200" height="200">'
        f'<div class="in"><div class="t">{esc(x.get("name_" + lang) or x["name"])}</div><div class="prices">{_pick_price(x, lang, cta)}</div>{_ship_note(x, lang)}</div></a>'
        for x in ps)


def talia_rail(lang: str) -> str:
    if len(SETTINGS.get("talia_picks", [])) < 4:
        return ""
    T = TALIA[lang]
    more = {"he": "לכל הארון ←", "es": "Ver todo →", "en": "See all →"}[lang]
    return (f'<h2>👗 {esc(T["t"])} <a href="/{lang}/talia.html" style="font-size:.85rem;font-weight:600;margin-inline-start:8px">{more}</a></h2>'
            f'<div class="hotbar"><div class="rail">{talia_cards(lang, 16)}</div></div>')


def fashion_picks_rail(lang: str) -> str:
    """Hand-picked trending outfits (bodysuits, activewear) - general fashion, deliberately NOT under Talia's name."""
    if len(SETTINGS.get("fashion_picks", [])) < 4:
        return ""
    h = {"he": "✨ אאוטפיטים טרנדיים", "es": "✨ Outfits en tendencia", "en": "✨ Trending outfits"}[lang]
    return f'<h2>{h}</h2><div class="hotbar"><div class="rail">{talia_cards(lang, 0, "fashion_picks", "fashion_picks")}</div></div>'


def talia_sets(lang: str) -> str:
    """Numbered items of the latest videos and posts ("which number do you take?"): viewers come looking for a number (26.12.2026)."""
    import urllib.parse
    f = ROOT / "config" / "talia_sets.json"
    by = {x["id"]: x for x in SETTINGS.get("talia_picks", []) if _visible(x, lang)}
    base = SETTINGS.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
    sub_ = {"he": "לפי המספרים בסרטון ובפוסט", "es": "Con los números del vídeo y de la publicación", "en": "Same numbers as in the video and the post"}[lang]
    tg = {"he": "✈ פריטים חדשים ודילים כל יום בטלגרם", "es": "✈ Prendas nuevas y ofertas cada día en Telegram", "en": "✈ New items and deals every day on Telegram"}[lang]
    out = ""
    for st in (json.loads(f.read_text(encoding="utf-8")) if f.exists() else [])[:2]:
        cards = "".join(
            f'<a class="hcard" style="flex:none;position:relative" rel="sponsored nofollow" target="_blank" href="{esc(base + "?ulp=" + urllib.parse.quote("https://www.aliexpress.com/item/" + i + ".html", safe="") + "&subid=" + lang + "_talia_set")}">'
            f'<img src="{esc(by[i]["img"])}" alt="{esc((by[i].get("name_" + lang) or by[i]["name"])[:90])}" loading="lazy" referrerpolicy="no-referrer" width="200" height="200">'
            f'<b style="position:absolute;top:8px;inset-inline-start:8px;min-width:40px;height:40px;border-radius:50%;background:#d81b60;color:#fff;font-size:1.3rem;display:flex;align-items:center;justify-content:center;border:2px solid #fff">{n}</b>'
            f'<div class="in"><div class="t">{esc(by[i].get("name_" + lang) or by[i]["name"])}</div><div class="prices">{_pick_price(by[i], lang, TALIA[lang]["cta"])}</div>{_ship_note(by[i], lang)}</div></a>'
            for n, i in enumerate(st["ids"], 1) if i in by)   # a removed item keeps the other numbers unchanged
        gone = [(n, next((x for x in SETTINGS.get("talia_picks", []) if x["id"] == i), None)) for n, i in enumerate(st["ids"], 1) if i not in by]
        gone = [n for n, x in gone if x and lang in x.get("hide_langs", [])]   # shipping to Israel costs more than the item: say so
        miss = f'<p style="margin:10px 0">מספר {", ".join(map(str, gone))}: ירד מהרשימה, כי המשלוח לישראל עולה יותר מהפריט עצמו.</p>' if gone and lang == "he" else ""
        if cards:
            out += (f'<h2 style="margin-bottom:2px">🔢 {esc(st["title"][lang])}</h2><p style="margin:0 0 10px;opacity:.75">{sub_}</p>'
                    f'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px">{cards}</div>{miss}')
    return out and out + (f'<p style="text-align:center;margin:18px 0"><a href="{tg_url(lang)}" rel="noopener" style="display:inline-block;padding:13px 22px;border-radius:999px;background:#1b6fd1;color:#fff;font-weight:700;text-decoration:none">{tg}</a></p>'
                          f'<h2>👗 {esc(TALIA[lang]["t"])}</h2>')


def talia_page(lang: str) -> str:
    T = TALIA[lang]
    ps = SETTINGS.get("talia_picks", [])
    ck = max((x.get("checked", "") for x in ps), default="")
    note = T["note"].format(d=f"{ck[8:10]}.{ck[5:7]}" if ck else "")
    grid = talia_cards(lang).replace('class="hcard"', 'class="hcard" style="flex:none"')
    return (f'<section class="hero" style="background:linear-gradient(135deg,#ff7eb3,#a66cff);color:#fff"><h1>👗 {esc(T["t"])}</h1>'
            f'<p style="color:inherit;opacity:.95">{esc(T["sub"])}</p></section>'
            f'<p style="margin:10px 0;opacity:.75;font-size:.9rem">{esc(note)}</p>{talia_sets(lang)}'
            f'<p style="font-weight:700"><a href="/{lang}/guide/{GUIDE_SLUG}.html?slot=talia">{esc(GUIDE_BUDGET[lang][0])} →</a></p>'
            f'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px">{grid}</div>')


GUIDE_SLUG = "black-friday-teen-girls"
GUIDE_UNTIL = "2026-12-01"   # home-page banner shows through Cyber Monday
GUIDE_GROUPS = [(range(0, 11), {"he": "🧥 מעילים וג'קטים לחורף", "es": "🧥 Abrigos y chaquetas de invierno", "en": "🧥 Winter coats & jackets"}),
                (range(11, 18), {"he": "👚 חולצות וטופים", "es": "👚 Camisetas y tops", "en": "👚 Tees & tops"}),
                (range(18, 20), {"he": "🧘‍♀️ ספורט ויוגה", "es": "🧘‍♀️ Deporte y yoga", "en": "🧘‍♀️ Sport & yoga"}),
                (range(20, 22), {"he": "💍 טבעות ואקססוריז", "es": "💍 Anillos y accesorios", "en": "💍 Rings & accessories"}),
                (range(22, 30), {"he": "🧥 עוד מעילים וג'קטים", "es": "🧥 Más abrigos y chaquetas", "en": "🧥 More coats & jackets"}),
                (range(30, 35), {"he": "👖 סטים, טרנינגים ומכנסיים", "es": "👖 Conjuntos, chándales y pantalones", "en": "👖 Sets, tracksuits & pants"}),
                (range(35, 36), {"he": "👢 נעליים ומגפיים לחורף", "es": "👢 Zapatos y botas de invierno", "en": "👢 Winter shoes & boots"}),
                (range(36, 38), {"he": "🕶️ משקפיים", "es": "🕶️ Gafas", "en": "🕶️ Glasses"})]
GUIDE = {
    "he": {"title": "אופנה לנערות מאליאקספרס: {n} פריטים שטליה בחרה, לפי תקציב",
           "h1": "👗 אופנה לנערות מאליאקספרס: {n} פריטים שטליה בחרה, לפי תקציב",
           "meta": "מחפשים בגדים או מתנה לנערה? {n} פריטים מאליאקספרס שטליה בחרה: מעילים, חולצות, סטים ואקססוריז, עם טבלה שמראה מה אפשר לקנות בכל תקציב ועצות למידות.",
           "lead": "יש לכם נערה בבית ואתם לא בטוחים מה היא תרצה? טליה בחרה בעצמה את {n} הפריטים שכאן. התחילו מהטבלה: היא מראה כמה עולה כל סוג פריט ומה הזול ביותר בו. המחירים נבדקו ב-{d} ויכולים להשתנות.",
           "tips_h": "💡 לפני שקונים – 4 טיפים להורים",
           "tips": ["מידות: בגדים מאליאקספרס בדרך כלל קטנים יותר. בדקו את טבלת המידות בסנטימטרים בדף המוצר, ואם יש ספק – מידה אחת מעל.",
                    "זמן משלוח: מופיע בדף המוצר לפני התשלום. אם זו מתנה לתאריך מסוים, הזמינו עכשיו.",
                    "המחיר: בדקנו אותו ב-{d}. במבצעים המחיר זז מהר – לחצו על הפריט כדי לראות את המחיר העדכני.",
                    "שתפו אותה: שלחו לה את הקישור ותנו לה לבחור – ככה אין טעויות בסגנון."],
           "more": "לכל הארון של טליה ←", "strip": "מתנות בלאק פריידיי לנערות – 38 פריטי אופנה במחיר אמיתי", "strip_cta": "למדריך"},
    "es": {"title": "Ropa para chicas adolescentes en AliExpress: {n} prendas por presupuesto",
           "h1": "👗 Ropa para chicas adolescentes en AliExpress: {n} prendas elegidas por Talia, por presupuesto",
           "meta": "¿Buscas ropa o un regalo para una adolescente? {n} prendas de AliExpress elegidas por Talia: abrigos, camisetas, conjuntos y accesorios, con una tabla de precios por presupuesto y consejos de tallas.",
           "lead": "¿Tienes una adolescente en casa y no sabes qué le gustará? Talia eligió las {n} prendas de esta página. Empieza por la tabla: muestra cuánto cuesta cada tipo de prenda y cuál es la más barata. Los precios se comprobaron el {d} y pueden cambiar.",
           "tips_h": "💡 Antes de comprar – 4 consejos para padres",
           "tips": ["Tallas: la ropa de AliExpress suele ser más pequeña. Revisa la tabla de tallas en centímetros y, si dudas, elige una talla más.",
                    "Envío: el plazo aparece en la página del producto antes de pagar. Si es un regalo con fecha, pídelo ya.",
                    "Precio: lo comprobamos el {d}. En rebajas cambia rápido – abre el producto para ver el precio actual.",
                    "Compártelo con ella: envíale el enlace y deja que elija – así aciertas con el estilo."],
           "more": "Ver todo el armario de Talia →", "strip": "Black Friday para chicas adolescentes – 38 prendas a precio real", "strip_cta": "Ver la guía"},
    "en": {"title": "Teen girl clothes on AliExpress: {n} picks by budget",
           "h1": "👗 Teen girl clothes on AliExpress: {n} pieces picked by Talia, by budget",
           "meta": "Looking for clothes or a gift for a teen girl? {n} AliExpress pieces picked by Talia: coats, tees, sets and accessories, with a price table by budget and sizing tips.",
           "lead": "Got a teen girl at home and not sure what she will like? Talia picked the {n} pieces on this page. Start with the table: it shows what each type of item costs and which one is cheapest. Prices were checked on {d} and can change.",
           "tips_h": "💡 Before you buy – 4 tips for parents",
           "tips": ["Sizing: AliExpress clothes usually run small. Check the size chart in centimeters on the product page, and size up if unsure.",
                    "Shipping time: shown on the product page before you pay. If it's a gift for a set date, order now.",
                    "Price: we checked it on {d}. Sale prices move fast – tap the item to see the current price.",
                    "Share it with her: send her the link and let her choose – no style mistakes."],
           "more": "See all of Talia's Closet →", "strip": "Black Friday gifts for teen girls – 22 fashion picks at a real price", "strip_cta": "Read the guide"},
}


GUIDE_BUDGET = {"he": ("💰 מה אפשר לקנות בכל תקציב", "סוג", "פריטים", "טווח מחירים", "הזול ביותר"),
                "es": ("💰 Qué puedes comprar con cada presupuesto", "Tipo", "Prendas", "Precios", "La más barata"),
                "en": ("💰 What each budget buys", "Type", "Items", "Price range", "Cheapest")}


def guide_page(lang: str) -> str:
    G = GUIDE[lang]
    ps = SETTINGS.get("talia_picks", [])
    mine = [x for x in ps if _visible(x, lang) and x.get("guide") is not None]
    ck = min((x["checked"] for x in mine if x.get("checked")), default="")   # the oldest price on this page
    d = f"{ck[8:10]}.{ck[5:7]}" if ck else ""
    full = talia_cards(lang, tag="guide").split('</a>')[:-1]
    secs = ""
    groups = [x.get("guide") for x in ps if _visible(x, lang)]   # same order as talia_cards (unverified picks are hidden)
    for gi, (rng, h) in enumerate(GUIDE_GROUPS):
        cards = "".join(full[i] + "</a>" for i, g in enumerate(groups) if g == gi and i < len(full)).replace('class="hcard"', 'class="hcard" style="flex:none"')
        if cards:
            secs += f'<h2>{esc(h[lang])}</h2><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px">{cards}</div>'
    tips = "".join(f"<li>{esc(t.format(d=d))}</li>" for t in G["tips"])
    B = GUIDE_BUDGET[lang]                                                   # what each kind of item costs, from the picks themselves
    cell, rows = 'style="padding:7px 4px;border-bottom:1px solid #dfe7e5;text-align:start;vertical-align:top"', []
    for gi, (_, h) in enumerate(GUIDE_GROUPS):
        g = sorted((x for x in mine if x["guide"] == gi and x.get("price_usd")), key=lambda x: x["price_usd"])
        if g:
            lo = g[0]
            rows.append((lo["price_usd"], f'<tr><td {cell}>{esc(h[lang])}</td><td {cell}>{len(g)}</td><td {cell}><bdi>{money(lo["price_usd"], lang)}'
                         + (f' – {money(g[-1]["price_usd"], lang)}' if len(g) > 1 else "") + f'</bdi></td><td {cell}>{esc(lo.get("name_" + lang) or lo["name"])}</td></tr>'))
    table = (f'<h2>{esc(B[0])}</h2><div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:.9rem"><thead><tr>'
             + "".join(f"<th {cell}>{esc(c)}</th>" for c in B[1:]) + "</tr></thead><tbody>" + "".join(t for _, t in sorted(rows, key=lambda r: r[0])) + "</tbody></table></div>")
    return (f'<section class="hero" style="background:linear-gradient(135deg,#111,#a66cff);color:#fff"><h1>{esc(G["h1"].format(n=len(mine)))}</h1>'
            f'<p style="color:inherit;opacity:.95">{esc(G["lead"].format(n=len(mine), d=d))}</p></section>'
            f'{table}{secs}<section style="margin:22px 0;padding:14px 18px;border-radius:14px;background:#f6f0ff"><h2 style="margin-top:0">{esc(G["tips_h"])}</h2><ul>{tips}</ul></section>'
            f'<p style="text-align:center;font-weight:700"><a href="/{lang}/talia.html">{esc(G["more"])}</a></p>')


def row(d: dict) -> str:
    """Wide list row in the style of the big deal communities."""
    lang, s, u = d["lang"], LANGS[d["lang"]]["strings"], UI[d["lang"]]
    href = f"/{lang}/deal/{d['slug']}.html"
    niche = LANGS[lang]["niches"].get(d.get("niche", ""), {}).get("title", "")
    search = esc(f"{title_of(d)} {d['title']} {niche}".lower())
    exp = d.get("expired")
    tag = f'<span class="badge">{esc(s["expired"])}</span>' if exp else ""
    return f"""<article class="deal-row{' expired' if exp else ''}" data-s="{search}" data-heat="{rank_heat(d)}" data-new="{d.get('day', '').replace('-', '')}" data-off="{d['discount'] if _off(d) else 0}">
<a class="pic" href="{href}"><img src="{esc(d['image'])}" alt="{esc(title_of(d)[:80])}" loading="lazy" referrerpolicy="no-referrer" width="150" height="150"></a>
<div><div class="meta"><span class="temp"><bdi>{round(rank_heat(d))}°</bdi></span><span>{esc(when(d, lang))}</span>{tag}</div>
<a class="t" href="{href}">{esc(title_of(d))}</a>
<div class="prices"><span class="price">{money(d['price_usd'], lang)}</span>{f'<span class="was">{money(d["median_30d"], lang)}</span>' if _off(d) else ''}{_pct_html(d)}</div>
<div class="row-foot"><span class="meta">{ICONS.get(d.get('niche', ''), '')} {esc(niche)} · {esc(store_label(u['at'], d.get('store', '')))}</span>
<a class="go-btn" rel="sponsored nofollow" href="{esc(click_url(d))}">{esc(store_label(u['cta'], d.get('store', '')))}</a></div></div></article>"""


def rank_heat(d: dict) -> float:
    """Heat for ordering. A deal whose price went back up (no real discount left) stays on the site, but never among the hottest (24.12).
    Past-season deals (settings "season_end") go under everything else."""
    if out_of_season(d.get("niche", "")):
        return min(d["heat"], 10.0)
    return d["heat"] if d.get("showcase") or d.get("discount", 0) >= 0.15 else min(d["heat"], 35.0)


_DANGLE = set("a al ante con contra de del desde e el en entre la las lo los o para por sin sobre su sus tu un una unos unas y "
              "an and at by for from in of on or the to with של עם את על או גם כל עד מן אל בין ללא".split())


def short_title(t: str, n: int = 42) -> str:
    """Cut at a word, and never end on a connecting word or an open bracket ("Set de taza y platillo de cerámica a")."""
    if len(t) <= n:
        return t
    w = t[:n + 1].rsplit(" ", 1)[0].split()
    while len(w) > 2 and (w[-1].lower().strip(",;:()-–/|&+") in _DANGLE or not re.search(r"\w", w[-1]) or w[-1].startswith("(") and ")" not in w[-1]):
        w.pop()
    return " ".join(w).rstrip(" ,;:(-–/|&+")


def hot_rail(items: list, lang: str) -> str:
    if not items:
        return ""
    u = UI[lang]
    return f"""<h2>{esc(u['hot'])}</h2><div class="hotbar"><div class="rail" id="rail">{''.join(card(d) for d in items)}</div>
<button class="arrow prev" type="button" aria-label="{esc(u['prev'])}">‹</button><button class="arrow next" type="button" aria-label="{esc(u['next'])}">›</button></div>"""


TG_CTA = {"he": ("רוצים את הדיל הבא בזמן? דילים חדשים ישר לטלגרם.", "הצטרפות לערוץ"),
          "es": ("¿Quieres la próxima oferta a tiempo? Nuevas ofertas directas en Telegram.", "Unirme al canal"),
          "en": ("Want the next deal in time? New deals straight to Telegram.", "Join the channel")}


def tg_url(lang: str, place: str = "site") -> str:
    """Channel link for site buttons: a named invite link (measurable) or the public one."""
    return SETTINGS.get("tg_invites", {}).get(lang, {}).get(place) or LANGS[lang]["channel_url"]


# One deal a day in the private chat with @dilim_check_bot (Ash 26.12.2026): instant, and no subscriber count to see. Code: cloudflare/scheduler-worker.js, PX.
DAILY = {"es": ("Una oferta al día en tu Telegram, en privado. Eliges el tema y paras cuando quieras.", "Recibir en privado", "Canal", "1 oferta/día en privado"),
         "en": ("One deal a day in your Telegram, in private. Pick a topic, stop any time.", "Get it in private", "Channel", "1 deal a day, in private")}
DAILY_TOPICS = ("audio", "coffee", "tech", "home", "tools", "car", "pets", "sports", "fashion", "watch", "kids")


def daily_url(lang: str, place: str, niche: str = "") -> str:
    return f"https://t.me/dilim_check_bot?start={lang}_day_" + (f"{niche}_" if niche in DAILY_TOPICS else "") + place


NICHE_DESC = {"he": "{t}: דילים מאלי אקספרס עם מחיר וקישור ישיר לכל מוצר. מתעדכן כל יום.",
              "es": "{t}: ofertas de AliExpress con precio y enlace directo a cada producto. Actualizado a diario.",
              "en": "{t}: AliExpress deals with price and a direct link to every product. Updated daily."}
SIMILAR = {"he": "דילים דומים", "es": "Ofertas similares", "en": "Similar deals"}
SHARE = {"he": ("שלחו לחבר:", "וואטסאפ", "טלגרם"), "es": ("Envíalo a un amigo:", "WhatsApp", "Telegram"),
         "en": ("Send to a friend:", "WhatsApp", "Telegram")}


def share_buttons(d: dict, path: str) -> str:
    """Plain share links; ?ref= marks visits that came from a shared deal."""
    from urllib.parse import quote
    url, text = BASE + path.removesuffix(".html"), title_of(d)[:90]
    t, wa, tg = SHARE[d["lang"]]
    wa_url = "https://wa.me/?text=" + quote(f"{text} {url}?ref=wa", safe="")
    tg_share = "https://t.me/share/url?url=" + quote(f"{url}?ref=tg", safe="") + "&text=" + quote(text, safe="")
    return (f'<p class="share" style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:12px 0 0"><span>{esc(t)}</span>'
            f'<a class="btn" rel="nofollow noopener" target="_blank" href="{esc(wa_url)}">{esc(wa)}</a>'
            f'<a class="btn" rel="nofollow noopener" target="_blank" href="{esc(tg_share)}">{esc(tg)}</a></p>')


def similar(d: dict, rings: dict, n: int = 6) -> str:
    """Live deals of the same niche. A live deal shows the next n in a fixed ring, so every one gets links."""
    ring = rings.get(d.get("niche", ""), [])
    pids = [x["pid"] for x in ring]
    start = pids.index(d["pid"]) + 1 if d["pid"] in pids else sum(map(ord, d["pid"])) % max(len(ring), 1)
    picks = [x for x in (ring[(start + i) % len(ring)] for i in range(min(n, len(ring)))) if x["pid"] != d["pid"]]
    if not picks:
        return ""
    return (f'<h2>{esc(SIMILAR[d["lang"]])}</h2><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(150px,1fr))">'
            f'{"".join(card(x) for x in picks)}</div>')


# Spanish gift page for 6 January. Built only until that date.
REYES_UNTIL = "2027-01-06"
REYES_NICHES = ("kids", "watch", "audio", "tech", "fashion", "home", "sports", "pets")
REYES = dict(title="Regalos de Reyes en AliExpress 2027: ¿llegan a tiempo? | dealim.net",
             h1="Regalos de Reyes en AliExpress",
             desc="Ideas de regalo para Reyes en AliExpress: juguetes, relojes, auriculares, moda y hogar. Antes de pagar, mira la fecha de entrega estimada.",
             warn="Puede que un pedido no llegue antes del 6 de enero. Revisa la fecha de entrega estimada en AliExpress antes de pagar.",
             strip="Ideas de regalo para Reyes", cta="Ver ideas")


REYES_NOT = re.compile(r"lavado|detergente|polvo|talco|pañal|limpi|repuesto|recambio|cleaner|detergent|powder|spare part", re.I)   # household items are not gifts


def reyes_body(live: list) -> str:
    by = {k: sorted((d for d in live if d.get("niche") == k and not d.get("showcase") and not REYES_NOT.search(f"{title_of(d)} {d['title']}")),
                    key=lambda d: (d["heat"], d.get("orders") or 0), reverse=True)[:6] for k in REYES_NICHES}
    picks = [d for k in REYES_NICHES for d in by[k]]
    return (f'<section class="hero"><h1>🎁 {esc(REYES["h1"])}</h1><p>{esc(REYES["warn"])}</p></section>'
            + listing(picks, "es")) if picks else ""


def tg_cta(lang: str, niche: str = "") -> str:
    t, b = TG_CTA[lang]
    if lang in DAILY:
        t, d = DAILY[lang][:2]
        return (f'<div class="box" style="margin-top:14px"><p style="margin:0 0 8px">{esc(t)}</p><div style="display:flex;gap:8px;flex-wrap:wrap">'
                f'<a class="btn main" rel="noopener" href="{daily_url(lang, "cta", niche)}">🔔 {esc(d)}</a><a class="btn" href="{tg_url(lang)}">✈ {esc(b)}</a></div></div>')
    return (f'<div class="box" style="margin-top:14px"><p style="margin:0 0 8px">{esc(t)}</p>'
            f'<a class="btn main" href="{tg_url(lang)}">✈ {esc(b)}</a></div>')


def sidebar(lang: str) -> str:
    c, u, s = LANGS[lang], UI[lang], LANGS[lang]["strings"]
    bot = f"https://t.me/{SETTINGS.get('bot_username', 'dilim_deals_bot')}"
    cl = f'<a href="/{lang}/coupons.html">🎟️ {esc(COUPONS.tab_label(lang))}</a>' + "".join(f'<a href="/{lang}/niche/{k}.html">{ICONS.get(k, "")} {esc(n["title"])}</a>' for k, n in c["niches"].items() if k != "brands" or k in ACTIVE.get(lang, ()))
    daily = f'<div class="box"><h3>🔔 {esc(DAILY[lang][1])}</h3><p>{esc(DAILY[lang][0])}</p><a class="btn main" rel="noopener" href="{daily_url(lang, "side")}">Telegram</a></div>' if lang in DAILY else ""
    return f"""<aside class="side">{daily}<div class="box"><h3>✈ Telegram</h3><p>{esc(u['join_box'])}</p><a class="btn main" href="{tg_url(lang)}">{esc(s['join_channel'])}</a></div>
<div class="box"><h3>🔔 {esc(s.get('alert_cta', ''))}</h3><p>{esc(u['alert_box'])}</p><a class="btn" href="{bot}">@{esc(SETTINGS.get('bot_username', ''))}</a></div>
<div class="box"><h3>{esc(u['how_box'])}</h3><p>{esc(u['how_short'])}</p><a class="btn" href="/{lang}/how.html">{esc(s['how_title'])}</a></div>
<div class="box"><h3>{esc(u['cats'])}</h3><div class="cl">{cl}</div></div></aside>"""


def _rows_with_cta(deals: list) -> str:
    rows = [row(d) for d in deals]
    if len(rows) > 8:
        niches = {d.get("niche", "") for d in deals}
        rows.insert(8, tg_cta(deals[0]["lang"], niches.pop() if len(niches) == 1 else "").replace('class="box"', 'class="box midcta"', 1))
    return "".join(rows)


def listing(deals: list, lang: str) -> str:
    u, s = UI[lang], LANGS[lang]["strings"]
    if not deals:
        return f'<p class="empty">{esc(s["no_deals"])}</p>'
    return f"""<div class="tabs" role="tablist"><button class="on" data-k="heat" role="tab" aria-selected="true">{esc(u['tab_hot'])}</button>
<button data-k="new" role="tab" aria-selected="false">{esc(u['tab_new'])}</button><button data-k="off" role="tab" aria-selected="false">{esc(u['tab_off'])}</button></div>
<div class="list" id="list">{_rows_with_cta(deals)}</div><p class="empty" id="none" data-t="{esc(u['none_found'])}" hidden></p>"""


def chart(history: list, lang: str) -> str:
    pts = [p for _, p in history]
    if len(pts) < 2:
        return ""
    w, h, pad = 560, 160, 24
    lo, hi = min(pts), max(pts)
    span = (hi - lo) or 1
    xs = [pad + i * (w - 2 * pad) / (len(pts) - 1) for i in range(len(pts))]
    ys = [h - pad - (p - lo) / span * (h - 2 * pad) for p in pts]
    path = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(zip(xs, ys)))
    return f"""<div class="chart"><div class="note">{esc(LANGS[lang]['strings']['price_history'])}</div>
<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="price history" direction="ltr" style="direction:ltr">
<path d="{path}" fill="none" stroke="#e4572e" stroke-width="2.5"/>
<circle cx="{xs[-1]:.1f}" cy="{ys[-1]:.1f}" r="5" fill="#1f8a5b"/>
<text x="{pad}" y="14" font-size="12" fill="currentColor">{plain(hi, lang)}</text>
<text x="{pad}" y="{h - 4}" font-size="12" fill="currentColor">{plain(lo, lang)}</text></svg></div>"""


def load_archive(lang: str) -> list[dict]:
    f = DATA / f"deals_{lang}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []


def _long_ended(d: dict) -> bool:
    """Ended more than 3 days ago (by "ended"; older records have only the day they were posted). 14 days until 30.12.2026: Search Console showed 3,000 pages waiting for a crawl
    or left out, and not one search visit to an ended deal, while the advisor and coupon pages were still waiting."""
    when = d.get("ended") or d.get("day")
    return bool(d.get("expired") and when and when < (date.today() - timedelta(days=3)).isoformat())


def load_retired(lang: str) -> list[dict]:
    """Ended deals trimmed from the archive: page kept (as ended), not listed, not in the sitemap."""
    f = DATA / f"retired_{lang}.json"
    return [dict(d, expired=True) for d in json.loads(f.read_text(encoding="utf-8"))] if f.exists() else []


def static_days(urls: list, lastmod: dict, built: str) -> None:
    """lastmod of pages that are not deals: the day their own content (<main>) changed, by fingerprint in data/page_lastmod.json. Until 30.12.2026 they all claimed the build day."""
    reg = DATA / "page_lastmod.json"
    old = json.loads(reg.read_text(encoding="utf-8")) if reg.exists() else {}
    now = {}
    for u in urls:
        if u in lastmod or "/audio" in u and "/niche/" not in u and not u.startswith("/he/"):      # the audio pages have their own list (growth/pages.py)
            continue
        f = OUT / (u.strip("/") + "/index.html" if u.endswith("/") else u[1:])
        m = re.search(r"<main.*?</main>", f.read_text(encoding="utf-8"), re.S)
        h = hashlib.sha1(re.sub(r"<script.*?</script>|<[^>]+>", " ", m[0] if m else "", flags=re.S).encode()).hexdigest()[:12]
        now[u] = old[u] if old.get(u, {}).get("h") == h else {"h": h, "d": built}
        lastmod[u] = now[u]["d"]
    if now != old:
        reg.write_text(json.dumps(now, indent=0, sort_keys=True), encoding="utf-8")


EV_OVER = {"he": ("המבצע הסתיים.", "הדילים של האירוע כבר לא בתוקף. הנה מה שחם עכשיו:", "כל הדילים"),
           "es": ("La campaña ha terminado.", "Las ofertas de este evento ya no están activas. Esto es lo que hay ahora:", "Todas las ofertas"),
           "en": ("This sale has ended.", "The deals from this event are over. Here is what is live now:", "All deals")}
DEAL_OVER = {"he": ("הדיל הסתיים", "המחיר שמוצג הוא האחרון שראינו, ואולי כבר השתנה.", "מחיר אחרון שראינו", "חלופות פעילות", "הדיל הסתיים, חלופות פעילות"),
             "es": ("Oferta terminada", "El precio que ves es el último que registramos; puede haber cambiado.", "Último precio visto", "Alternativas activas", "oferta terminada y alternativas"),
             "en": ("Deal ended", "The price shown is the last one we saw; it may have changed.", "Last price seen", "Live alternatives", "deal ended, live alternatives")}

ACTIVE: dict = {}   # lang -> niches that currently have live deals (empty ones are hidden from menus)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    urls = []
    lastmod = {}          # deal page -> day its content last changed; other pages use the build day
    archives = {l: load_archive(l) for l in LANGS}

    for lang, c in LANGS.items():
        s = c["strings"]
        deals = archives[lang]
        live = [d for d in deals if not d.get("expired")]
        ACTIVE[lang] = {d.get("niche") for d in live}
        root = OUT / lang
        (root / "deal").mkdir(parents=True)
        (root / "niche").mkdir()

        today = date.today().isoformat()
        rank = lambda d: (rank_heat(d), d.get("orders") or 0)
        ordered = sorted(live, key=rank, reverse=True) + [d for d in deals if d.get("expired")]
        strip = ""
        for ev in SETTINGS.get("events", []):
            if ev.get("keywords"):     # keyword event (e.g. GTA 6): matching deals of any day, minus excluded words
                import re
                rx = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in ev["keywords"]) + r")\b", re.I)
                ex = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in ev.get("exclude", [])) + r")\b", re.I) if ev.get("exclude") else None
                ev_deals = [d for d in live if rx.search(d.get("title", "")) and not (ex and ex.search(d.get("title", "")))]
            else:
                ev_deals = [d for d in live if ev["start"] <= d.get("day", "") <= ev["end"]]
            if not (ev["start"] <= today or ev_deals):      # once started, the page stays in every language: the language switch and old posts link to it (25.12)
                continue
            (root / "event").mkdir(exist_ok=True)
            t = ev["title"][lang]
            over = today > ev["end"]
            ev_sorted = sorted(ev_deals, key=rank, reverse=True)
            sub = (ev.get("subtitle") or {}).get(lang) or c["site_tagline"]
            lst = listing(ev_sorted, lang)
            if ev.get("badge"):        # e.g. "🎮 ל-GTA 6" on every product row of the event page
                lst = lst.replace('<div class="meta"><span class="temp">', f'<div class="meta"><span class="badge" style="background:#ff2d95;color:#fff">{esc(ev["badge"][lang])}</span><span class="temp">')
            hero_css = ev.get("hero_css", "")
            eb = (f'<section class="hero" style="{hero_css}"><h1>{esc(t)}</h1><p style="color:inherit;opacity:.92">{esc(sub)}</p></section>'
                  + (hot_rail(ev_sorted[:12], lang) if len(ev_sorted) >= 4 else "") + lst)
            if over:       # finished sale: say so, send people to what is live now, keep it out of Google
                now_ev = next((e for e in SETTINGS.get("events", []) if e["start"] <= today <= e["end"]), None)
                links_ = [(f"/{lang}/event/{now_ev['key']}.html", now_ev["title"][lang])] if now_ev else []
                links_ += [(f"/{lang}/", EV_OVER[lang][2]), (f"/{lang}/coupons.html", COUPONS.tab_label(lang))]
                fresh = [d for d in ordered[:len(live)] if not d.get("showcase")][:12]
                eb = (f'<section class="ended"><b>{esc(EV_OVER[lang][0])}</b><p>{esc(EV_OVER[lang][1])}</p><p>'
                      + " &nbsp; ".join(f'<a href="{a}">{esc(b_)}</a>' for a, b_ in links_) + "</p></section>"
                      + f'<h1 style="font-size:1.3rem">{esc(t)}</h1>' + hot_rail(fresh, lang))
                sub = EV_OVER[lang][0] + " " + EV_OVER[lang][1]
            (root / "event" / f"{ev['key']}.html").write_text(page(
                lang, f"/{lang}/event/{ev['key']}.html", f"{t}{' – ' + EV_OVER[lang][0].rstrip('.') if over else ''} | {c['site_title']}", sub, eb,
                og_image=ev_sorted[0]["image"] if ev_sorted else "", **(dict(robots="noindex,follow", hreflang_self=True) if over else {})), encoding="utf-8")
            if today <= ev["end"]:
                urls.append(f"/{lang}/event/{ev['key']}.html")
            if ev["start"] <= today <= ev["end"]:
                strip += f'<div class="event"><div class="wrap"><span>🎯 {esc(t)}</span><a href="/{lang}/event/{ev["key"]}.html">{esc(UI[lang]["ev_cta"])}</a></div></div>'

        rb = reyes_body(ordered[:len(live)]) if lang == "es" and today <= REYES_UNTIL else ""
        if rb:
            (root / "reyes.html").write_text(page(lang, "/es/reyes.html", REYES["title"], REYES["desc"], rb,
                                                  alt_paths={"es": "/es/reyes.html", "he": "/he/", "en": "/en/"},
                                                  hreflang_self=True, og_image=next((d["image"] for d in ordered[:len(live)] if d.get("niche") == "kids" and d.get("store") == "aliexpress" and d.get("image")), "")), encoding="utf-8")
            urls.append("/es/reyes.html")
            strip += (f'<div class="event" style="background:linear-gradient(90deg,#5b2a86,#c8102e)"><div class="wrap"><span>👑 {esc(REYES["strip"])}</span>'
                      f'<a href="/es/reyes.html">{esc(REYES["cta"])}</a></div></div>')

        if today <= GUIDE_UNTIL and len(SETTINGS.get("talia_picks", [])) >= 4:   # Black Friday guide banner
            strip += (f'<div class="event" style="background:linear-gradient(90deg,#ff7eb3,#a66cff)"><div class="wrap"><span>🖤 {esc(GUIDE[lang]["strip"])}</span>'
                      f'<a href="/{lang}/guide/{GUIDE_SLUG}.html">{esc(GUIDE[lang]["strip_cta"])}</a></div></div>')

        if lang in ("es", "en"):   # Chi-Fi guide banner on the home page (Ash 18.12)
            from webgen import chifi_guide as CG
            if CG.items(SETTINGS):
                strip += (f'<div class="event" style="background:linear-gradient(90deg,#0d1b2a,#1b998b)"><div class="wrap"><span>🎧 {esc(CG.STRIP[lang][0])}</span>'
                          f'<a href="/{lang}/guide/{CG.SLUG}.html?slot=home">{esc(CG.STRIP[lang][1])}</a></div></div>')

        jm = [d for d in live if d.get("showcase")][:16]
        sn = " & ".join(sorted({store_name(d) for d in jm}))
        joom_rail = (f'<h2>🟣 {esc({"es": "Novedades en ", "en": "New on ", "he": "חדש ב-"}[lang] + sn)}</h2>'
                     f'<div class="hotbar"><div class="rail">{"".join(card(d) for d in jm)}</div></div>') if len(jm) >= 4 else ""
        from webgen import gear_pages as GP
        body = f"""{hot_rail(sorted([d for d in live if not d.get("showcase")], key=rank, reverse=True)[:12], lang)}{talia_rail(lang)}{joom_rail}{GP.home_link(lang)}
<div class="layout"><section><h1 class="sr" style="font-size:1.3rem;margin:22px 0 4px">{esc(s['latest'])}</h1>{listing(ordered[:80], lang)}</section>{sidebar(lang)}</div>"""
        (root / "index.html").write_text(
            page(lang, f"/{lang}/", c["site_title"], c["meta_description"], body, active="all", top=strip, og_image=next((d.get("image") for d in ordered if not d.get("expired") and d.get("image")), "")), encoding="utf-8")
        urls.append(f"/{lang}/")

        (root / "search.json").write_text(json.dumps(   # the search box looks through every live deal, not only the 80 on the page (24.12)
            [[title_of(d), d["slug"], plain(d["price_usd"], lang) if lang != "he" else f"{d['price_usd'] * c['currency_rate_from_usd']:,.2f} {c['currency']}",
              d["image"], round(d["discount"] * 100) if _off(d) else 0,
              " ".join(x for x in (d["title"] if d["title"] != title_of(d) else "", c["niches"].get(d.get("niche", ""), {}).get("title", "")) if x)]
             for d in ordered[:len(live)]]
            + [[x["name"], f"/{lang}/niche/audio", plain(x["price_usd"], lang) if lang != "he" else f"{x['price_usd'] * c['currency_rate_from_usd']:,.2f} {c['currency']}",
                x["img"], 0, c["niches"]["audio"]["title"]]     # hand-picked audio gear has no deal page: open the audio category
               for x in SETTINGS.get("audiophile_picks", []) if x.get("price_usd") and x.get("img")
               and x["id"] not in SETTINGS.get("audiophile_blocked_ids", []) and x.get("store") not in SETTINGS.get("audiophile_blocked_stores", [])],
            ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        for key, n in c["niches"].items():
            items = [d for d in ordered if d.get("niche") == key]
            title = f"{n.get('h1') or n['title'] + ' – ' + SEO_WORDS[lang][0]} | dealim.net"
            hot_n = [d for d in items if not d.get("expired")][:12]
            b = f"""{hot_rail(hot_n, lang) if len(hot_n) >= 4 else ''}{chifi_banner(lang) if key == "audio" else ''}{iem_banner(lang) if key == "audio" else ''}{kb_banner(lang, deals) + mouse_banner(lang) if key == "brands" else ''}{deck_banner(lang, "niche_" + key) if key in ("brands", "tech") else ''}{picks_rail(lang) if key in ("brands", "audio") else ''}{talia_rail(lang) if key == "fashion" else ''}{fashion_picks_rail(lang) if key == "fashion" else ''}<div class="layout"><section><h1 style="font-size:1.3rem;margin:22px 0 4px">{ICONS.get(key, '')} {esc(n.get('h1') or n['title'])}</h1>
{listing(items[:SETTINGS.get(f"list_max_{key}", 80)], lang)}</section>{sidebar(lang)}</div>"""
            (root / "niche" / f"{key}.html").write_text(
                page(lang, f"/{lang}/niche/{key}.html", title, n.get('desc') or NICHE_DESC[lang].format(t=n['title']), b, active=key, og_image=(key == "audio" and audio_og_image()) or next((d.get("image") for d in items if not d.get("expired") and d.get("image")), "")),
                encoding="utf-8")
            urls.append(f"/{lang}/niche/{key}.html")

        live_pids = {d["pid"] for d in deals}
        rings: dict = {}
        for d in sorted((x for x in deals if not x.get("expired")), key=lambda x: x["pid"]):
            rings.setdefault(d.get("niche", ""), []).append(d)
        seen_titles: set = set()
        for d in deals + [r for r in load_retired(lang) if r["pid"] not in live_pids]:
            p_path = f"/{lang}/deal/{d['slug']}.html"
            pct = round(d["discount"] * 100)
            t0 = " ".join((d.get('title_local') or d['title']).split())
            t0 = short_title(t0)
            if _off(d):
                title = f"{t0} – {plain(d['price_usd'], lang)} (-{pct}%) | {store_name(d)}"
                price, was, shop = plain(d['price_usd'], lang), plain(d['median_30d'], lang), store_name(d)
                desc = {"he": f"{t0} ב-{price} במקום {was} (-{pct}%) ב-{shop}. דילים חדשים כל יום בטלגרם.",
                        "es": f"{t0} por {price} (antes {was}, -{pct}%) en {shop}. Nuevas ofertas cada día en Telegram.",
                        "en": f"{t0} for {price} (was {was}, -{pct}%) at {shop}. New deals daily on Telegram."}[lang]
            else:
                title = f"{t0} – {plain(d['price_usd'], lang)} | {store_name(d)}"
                price, shop = plain(d['price_usd'], lang), store_name(d)
                desc = {"he": f"{t0} ב-{price} ב-{shop}. דילים חדשים כל יום בטלגרם.",
                        "es": f"{t0} por {price} en {shop}. Nuevas ofertas cada día en Telegram.",
                        "en": f"{t0} for {price} at {shop}. New deals daily on Telegram."}[lang]
            if d.get("expired"):     # ended: no old price or % in Google results (22.12)
                O = DEAL_OVER[lang]
                title = f"{t0} – {O[4]} | {store_name(d)}"
                desc = f"{t0}: {O[0]}. {O[1]}" + {"he": " דילים דומים שפעילים עכשיו בעמוד.", "es": " Ofertas similares activas en la página.", "en": " Similar live deals on the page."}[lang]
            if title in seen_titles:
                title = f"{title} #{d['pid'][-4:]}"
            seen_titles.add(title)
            schema = {"@context": "https://schema.org", "@type": "Product", "name": " ".join((d.get("title_local") or d["title"]).split()),
                      "description": desc, "image": d["image"], "offers": {"@type": "Offer",
                      "priceValidUntil": (date.today() + timedelta(days=7)).isoformat(),
                      "price": round(d["price_usd"] * c["currency_rate_from_usd"], 2),
                      "priceCurrency": {"₪": "ILS", "€": "EUR", "$": "USD"}[c["currency"]],
                      "availability": "https://schema.org/OutOfStock" if d.get("expired") else "https://schema.org/InStock",
                      "url": BASE + p_path.removesuffix(".html")}}
            if d.get("title_local") and d["title_local"] != d["title"]:
                schema["alternateName"] = d["title"]   # original name: matches searches in English too
            meta = f"⭐ {d['rating']:.1f} · {d.get('orders') or 0:,} {esc(s['orders'])}" if d.get("rating") else ""
            # An expired deal still links out: the visitor came for this product, and the current
            # price may still be good (the click and any sale stay attributed).
            cur = {"he": "לצפייה במחיר הנוכחי", "es": "Ver precio actual", "en": "See current price"}[lang]
            go = (f'<a class="go" rel="sponsored nofollow" href="{esc(click_url(d))}">🔎 {esc(cur)}</a>' if d.get("expired")
                  else f'<a class="go" rel="sponsored nofollow" href="{esc(click_url(d))}">🛒 {esc(store_label(s["go"], d.get("store", "")))}</a>')
            b = f"""<article class="deal"><img referrerpolicy="no-referrer" src="{esc(d['image'])}" alt="{esc(d['title'][:80])}">
<div><h1>{esc(d.get('title_local') or d['title'])}</h1>
<div><span class="price">{money(d['price_usd'], lang)}</span>{f'<span class="was">{money(d["median_30d"], lang)}</span>' if _off(d) and not d.get("expired") else ''}</div>
<div class="badges" style="margin:8px 0">{f'<span class="badge off">-{pct}%</span><span class="badge heat">{esc(s["heat"])} {round(d["heat"])}/100</span>' if _off(d) and not d.get("expired") else f'<span class="badge">{store_name(d)}</span>'}</div>
<p class="note">{meta}</p>{go}{chart(d.get("history", []), lang) if _off(d) or d.get("store") not in STORE_NAMES else ""}
{f'<p class="note">{esc(s["price_note"])}</p>' if _off(d) else ''}{share_buttons(d, p_path)}{tg_cta(lang)}</div></article>"""
            if d.get("expired"):
                O, sim = DEAL_OVER[lang], similar(d, rings)
                b = (f'<section class="ended"><b>⏱ {esc(O[0])}</b><p style="margin:4px 0 0">{esc(O[1])}</p></section>'
                     + sim.replace(esc(SIMILAR[lang]), esc(O[3]), 1).replace('class="grid" style="grid-template-columns:repeat(auto-fill,minmax(150px,1fr))"', 'class="rail"', 1)
                     + b.replace('<span class="price">', f'<span class="note">{esc(O[2])}: </span><span class="price old">', 1))
            else:
                b += similar(d, rings)
            if lang == "es":
                from webgen import kb_guide as _KG
                from webgen import mouse_guide as _MG
                b += _KG.link_block(d, deals) + _MG.link_block(d, SETTINGS)
            if d.get("niche") == "audio" and lang in ("es", "en"):   # audio advisor (28.12.2026)
                from webgen import gear_pages as _GP
                b += _GP.slot_link(lang, "deal_audio")
            from webgen import deck_guide as _DG
            b += _DG.link_block(d, lang, SETTINGS)
            # A deal page only exists in its own language: the switcher links to the language homes.
            alts = {l: (p_path if l == lang else f"/{l}/") for l in LANGS}
            (root / "deal" / f"{d['slug']}.html").write_text(
                page(lang, p_path, title, desc, b, alt_paths=alts, schema=schema, og_image=d.get("image") or "",
                     hreflang_self=True, robots="noindex,follow" if _long_ended(d) else "max-image-preview:large"),
                encoding="utf-8")
            if not d.get("expired"):
                urls.append(p_path)
                changed = d.get("mod") or d.get("day")
                if changed:
                    lastmod[p_path] = changed

        if len(SETTINGS.get("talia_picks", [])) >= 4:
            T = TALIA[lang]
            (root / "talia.html").write_text(page(lang, f"/{lang}/talia.html", f"{T['t']} – {T['sub'].split('–')[0].strip()} | dealim.net",
                                                  T["meta"], talia_page(lang), active="talia",
                                                  og_image=SETTINGS["talia_picks"][0]["img"]), encoding="utf-8")
            urls.append(f"/{lang}/talia.html")
            n_g = sum(_visible(x, lang) and x.get("guide") is not None for x in SETTINGS["talia_picks"])
            G = {k: v.format(n=n_g) if k in ("title", "h1", "meta") else v for k, v in GUIDE[lang].items()}
            gp = f"/{lang}/guide/{GUIDE_SLUG}.html"
            (root / "guide").mkdir(exist_ok=True)
            schema = {"@context": "https://schema.org", "@type": "Article", "headline": G["h1"], "description": G["meta"],
                      "datePublished": "2026-11-27", "dateModified": date.today().isoformat(), "inLanguage": lang,
                      "image": SETTINGS["talia_picks"][0]["img"], "author": {"@type": "Organization", "name": "dealim.net"}}
            (root / "guide" / f"{GUIDE_SLUG}.html").write_text(page(
                lang, gp, f"{G['title']} | dealim.net", G["meta"], guide_page(lang), active="talia", schema=schema,
                og_image=SETTINGS["talia_picks"][0]["img"]), encoding="utf-8")
            urls.append(gp)
        from webgen import gear_pages as GP
        from webgen import audio_setup as AS   # setup builder (Ash 22.12.2026), Hebrew since 26.12.2026
        if AS.ready(SETTINGS):
            ap = f"/{lang}/{AS.PATH}.html"
            shutil.copy(ROOT / "webgen" / "og" / f"audio-setup-{lang}.png", root / "audio-setup.png")
            adv = lang in GP.LANGS2   # audio advisor (Ash 28.12.2026): on top of the finder in en/es, Hebrew unchanged
            rate = c["currency_rate_from_usd"] if lang == "es" else LANGS["es"]["currency_rate_from_usd"]
            from webgen import audio_shell as AU   # look of the audio section in en/es (29.12.2026)
            (root / f"{AS.PATH}.html").write_text((AU.make(globals()) if adv else page)(
                lang, ap, f"{(GP.T if adv else AS.T)[lang]['title']} | dealim.net", (GP.T if adv else AS.T)[lang]["meta"],
                GP.setup_body(lang, rate, AS.body(lang, SETTINGS)) if adv else AS.body(lang, SETTINGS), active="audio", focus=("audio",),
                schema=GP.app_schema(lang, GP.T[lang]["title"], GP.T[lang]["meta"], f"/{lang}/{AS.PATH}") if adv else AS.schema(lang), og_image=f"{BASE}/{lang}/audio-setup.png"), encoding="utf-8")
            urls.append(ap)
            if adv:
                urls += GP.build(OUT, lang, AU.make(globals()), rate, CSS)
        if lang in ("es", "en"):   # Chi-Fi anchor guide (Ash 18.12.2026)
            from webgen import chifi_guide as CG
            if CG.items(SETTINGS):
                cp = f"/{lang}/guide/{CG.SLUG}.html"
                (root / "guide").mkdir(exist_ok=True)
                its = CG.items(SETTINGS)
                (root / "guide" / f"{CG.SLUG}.html").write_text(page(
                    lang, cp, f"{CG.T[lang]['title']} | dealim.net", CG.T[lang]["meta"], CG.body(lang, SETTINGS, money),
                    active="audio", focus=("audio",), schema=CG.schema(lang, SETTINGS), og_image=its[0][2]["img"], no_he=True,
                    alt_paths={"en": f"/en/guide/{CG.SLUG}.html", "es": f"/es/guide/{CG.SLUG}.html", "he": "/he/niche/audio.html"}), encoding="utf-8")
                urls.append(cp)
                # short address used in videos: /<lang>/guide -> the guide (Ash 18.12)
                (root / "guide" / "index.html").write_text(
                    f'<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex">'
                    f'<link rel="canonical" href="https://dealim.net{cp}">'
                    f'<meta http-equiv="refresh" content="0;url={cp}?ref=tt_guide">'
                    f'<script>location.replace("{cp}?ref=tt_guide")</script><a href="{cp}">{cp}</a>', encoding="utf-8")
        if lang == "es":   # Royal Kludge S85 / RK84 keyboard guide (22.12.2026), Spanish only
            from webgen import kb_guide as KG
            if KG.ready(deals):
                kp = f"/es/guide/{KG.SLUG}.html"
                (root / "guide").mkdir(exist_ok=True)
                rate = c["currency_rate_from_usd"]
                allk = deals + [r for r in load_retired(lang) if r["pid"] not in {d["pid"] for d in deals}]
                h1k, ttk, mtk = KG.titles(deals, rate)
                (root / "guide" / f"{KG.SLUG}.html").write_text(page(
                    lang, kp, ttk, mtk, KG.body(allk, money, click_url, rate), active="brands", focus=("brands", "tech"),
                    schema=KG.schema(deals, rate), og_image=KG.items(deals)[0][0]["image"], hreflang_self=True,
                    alt_paths={"es": kp, "en": "/en/", "he": "/he/"}), encoding="utf-8")
                urls.append(kp)
        if lang == "es":   # Attack Shark R5 Ultra mouse guide (24.12.2026), Spanish only
            from webgen import mouse_guide as MG
            if MG.ready(SETTINGS):
                mp = f"/es/guide/{MG.SLUG}.html"
                (root / "guide").mkdir(exist_ok=True)
                _, mt, mm = MG.titles(SETTINGS)
                (root / "guide" / f"{MG.SLUG}.html").write_text(page(
                    lang, mp, f"{mt} | dealim.net", mm, MG.body(SETTINGS, money), active="brands", focus=("brands", "tech"),
                    schema=MG.schema(SETTINGS), og_image=MG.items(SETTINGS)[0]["img"], hreflang_self=True,
                    alt_paths={"es": mp, "en": "/en/", "he": "/he/"}), encoding="utf-8")
                urls.append(mp)
        if lang == "es":   # phono preamp guide (29.12.2026), Spanish only
            from webgen import phono_guide as PG
            if PG.ready(SETTINGS):
                pp = f"/es/guide/{PG.SLUG}.html"
                (root / "guide").mkdir(exist_ok=True)
                _, pt, pm = PG.titles(SETTINGS, money)
                (root / "guide" / f"{PG.SLUG}.html").write_text(page(
                    lang, pp, f"{pt} | dealim.net", pm, PG.body(SETTINGS, money), active="audio", focus=("audio",),
                    schema=PG.schema(SETTINGS, money), og_image=PG.items(SETTINGS)[0]["img"], hreflang_self=True,
                    alt_paths={"es": pp, "en": "/en/", "he": "/he/"}), encoding="utf-8")
                urls.append(pp)
        if lang == "es":   # USB-C DAC dongle guide (31.12.2026), Spanish only
            from webgen import dongle_guide as DGL
            if DGL.ready(SETTINGS):
                gp = f"/es/guide/{DGL.SLUG}.html"
                (root / "guide").mkdir(exist_ok=True)
                _, gt, gm = DGL.titles(SETTINGS, money)
                (root / "guide" / f"{DGL.SLUG}.html").write_text(page(
                    lang, gp, f"{gt} | dealim.net", gm, DGL.body(SETTINGS, money), active="audio", focus=("audio",),
                    schema=DGL.schema(SETTINGS, money), og_image=DGL.items(SETTINGS)[0]["img"], hreflang_self=True,
                    alt_paths={"es": gp, "en": "/en/", "he": "/he/"}), encoding="utf-8")
                urls.append(gp)
        if lang in ("es", "en"):   # Mirabox N4 Pro / Ajazz AKP05 guide (28.12.2026)
            from webgen import deck_guide as DG
            if DG.ready(SETTINGS):
                dp = f"/{lang}/guide/{DG.SLUG}.html"
                (root / "guide").mkdir(exist_ok=True)
                (root / "guide" / f"{DG.SLUG}.html").write_text(page(
                    lang, dp, f"{DG.T[lang]['title']} | dealim.net", DG.T[lang]["meta"], DG.body(lang, SETTINGS, money), active="tech", focus=("tech", "brands"),
                    schema=DG.schema(lang, SETTINGS), og_image=DG.items(SETTINGS)[0]["img"], no_he=True,
                    alt_paths={"en": f"/en/guide/{DG.SLUG}.html", "es": f"/es/guide/{DG.SLUG}.html", "he": "/he/niche/tech.html"}), encoding="utf-8")
                urls.append(dp)
        if lang == "es":   # old deal addresses Google still shows: each guide owns its own lines
            from webgen import deck_guide as DG, mouse_guide as MG
            (OUT / "_redirects").write_text((MG.REDIRECTS if MG.ready(SETTINGS) else "") + (DG.REDIRECTS if DG.ready(SETTINGS) else ""), encoding="utf-8")
        if lang == "en":   # budget IEM guide (21.12.2026), English only
            from webgen import iem_guide as IG
            if len(IG.items(SETTINGS)) >= 3:
                ip = f"/en/guide/{IG.SLUG}.html"
                (root / "guide").mkdir(exist_ok=True)
                (root / "guide" / f"{IG.SLUG}.html").write_text(page(
                    lang, ip, f"{IG.TITLE} | dealim.net", IG.META, IG.body(SETTINGS, money), active="audio", focus=("audio",),
                    schema=IG.schema(SETTINGS), og_image=IG.items(SETTINGS)[0][0]["img"], hreflang_self=True,
                    alt_paths={"en": ip, "es": "/es/niche/audio.html", "he": "/he/niche/audio.html"}), encoding="utf-8")
                urls.append(ip)
        (root / "coupons.html").write_text(page(lang, f"/{lang}/coupons.html", f"{COUPONS.title(lang)} | dealim.net",
                                                COUPONS.meta(lang), COUPONS.page_body(lang, live, card, click_url), active="coupons", schema=COUPONS.schema(lang), focus=(), og_image=f"{BASE}/og/coupons-{lang}.png" if COUPONS.any_active(lang) else ""), encoding="utf-8")
        urls.append(f"/{lang}/coupons.html")
        how =f'<section class="hero"><h1>{esc(s["how_title"])}</h1><p>{esc(s["how_body"])}</p><p>{esc(s["disclosure"])}</p></section>'
        (root / "how.html").write_text(page(lang, f"/{lang}/how.html", s["how_title"], s["how_body"][:150], how),
                                       encoding="utf-8")
        urls.append(f"/{lang}/how.html")
        about = (f'<section class="hero"><h1>{esc(s["about_title"])}</h1><p>{esc(s["about_1"])}</p><p><b>{esc(s["about_2"])}</b></p>'
                 f'<p>{esc(s["disclosure"])}</p><p><a href="{c["channel_url"]}">{esc(s["about_contact"])}</a></p></section>')
        from webgen import bot_page as BP
        if lang in BP.P:                       # free deals bot for other people's communities (Ash 21.12.2026)
            (root / "bot.html").write_text(page(lang, f"/{lang}/bot.html", f"{BP.P[lang]['title']} | dealim.net", BP.P[lang]["meta"],
                                                BP.body(lang, c["niches"], ICONS, live, money), schema=BP.schema(lang), focus=(), og_image=f"{BASE}/og/bot-{lang}.png",
                                                alt_paths={l: f"/{l}/bot.html" if l in BP.P else f"/{l}/" for l in LANGS}, no_he="he" not in BP.P), encoding="utf-8")
            urls.append(f"/{lang}/bot.html")
        from webgen import discord_page as DP
        dc_app = str(json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8")).get("discord_app_id") or "")
        if dc_app and lang in DP.P:            # the Discord app (25.12.2026)
            (root / "discord.html").write_text(page(lang, f"/{lang}/discord.html", f"{DP.P[lang]['title']} | dealim.net", DP.P[lang]["meta"],
                                                    DP.body(lang, dc_app), schema=DP.schema(lang), focus=(),
                                                    alt_paths={l: f"/{l}/discord.html" if l in DP.P else f"/{l}/" for l in LANGS}, no_he="he" not in DP.P), encoding="utf-8")
            urls.append(f"/{lang}/discord.html")
        (root / "about.html").write_text(page(lang, f"/{lang}/about.html", s["about_title"], s["about_1"][:150], about),
                                         encoding="utf-8")
        urls.append(f"/{lang}/about.html")

    # Root: send visitors straight to their language (last one used, else the browser's);
    # the picker stays for crawlers / no-JS. No hreflang here: the language homes list each other and not this page (30.12).
    picker = "".join(
        f'<section class="box" lang="{l}" dir="{c["dir"]}" style="text-align:start"><h2 style="margin:0 0 4px">{esc(c["site_title"])}</h2>'
        f'<p>{esc(c["site_tagline"])}</p>'
        f'<a class="btn main" style="margin-bottom:8px" href="/{l}/" hreflang="{l}">{esc(c["name"])} →</a>'
        f'<a class="btn" href="{esc(c["channel_url"])}" rel="noopener">Telegram · {esc(c["channel_url"].rsplit("/", 1)[-1])}</a></section>'
        for l, c in LANGS.items())
    root_desc = "AliExpress deals, coupons and promo codes, updated daily. עברית · Español · English."
    script = """<script>try{var s=null;try{s=localStorage.getItem('lang')}catch(e){}
var b=(navigator.languages&&navigator.languages[0]||navigator.language||'').toLowerCase().slice(0,2);if(b=='iw')b='he';
var l=['he','es','en'].indexOf(s)>-1?s:(['he','es'].indexOf(b)>-1?b:'en');location.replace('/'+l+'/'+location.search+location.hash)}catch(e){}</script>"""
    root_html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="p:domain_verify" content="1e16ad74537698ca877e7bbcb5a11d91"/>
<title>Deals · דילים · Ofertas</title><meta name="description" content="{esc(root_desc)}"><link rel="canonical" href="{BASE}/">
<meta property="og:type" content="website"><meta property="og:url" content="{BASE}/"><meta property="og:title" content="Deals · דילים · Ofertas"><meta property="og:description" content="{esc(root_desc)}">
<meta name="twitter:card" content="summary"><style>{CSS}</style></head>
<body>{script}<main class="wrap" style="max-width:560px;padding:40px 16px"><h1 style="text-align:center">🔥 Deals · דילים · Ofertas</h1>{picker}</main></body></html>"""
    (OUT / "index.html").write_text(root_html, encoding="utf-8")

    built = date.today().isoformat()
    static_days(urls, lastmod, built)
    sm = "".join(f"<url><loc>{BASE}{u.removesuffix('.html')}</loc><lastmod>{lastmod.get(u, built)}</lastmod></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>',
        encoding="utf-8")
    # Pinterest auto-publish: one RSS 2.0 feed per language, newest live deals, links on dealim.net
    from email.utils import format_datetime
    from datetime import datetime as _dt, timezone as _tz
    from xml.sax.saxutils import escape as xesc
    for lang, c in LANGS.items():
        s = c["strings"]
        live = sorted((d for d in archives[lang] if not d.get("expired") and d.get("image")),
                      key=lambda d: (d.get("day", ""), d["heat"]), reverse=True)[:10]   # few pins/day: bulk volume looked like spam to Pinterest
        if SETTINGS.get("pinterest_feed_off"):   # Ash 20.12.2026: Pinterest stopped (0 outbound clicks)
            live = []
        items, pin_meta = [], []
        for d in live:
            t = " ".join((d.get("title_local") or d["title"]).split())[:90]
            pct = round(d["discount"] * 100)
            head = f"{t} – {plain(d['price_usd'], lang)}" + (f" (-{pct}%)" if _off(d) else "")
            body = (f"{s['now']} {plain(d['price_usd'], lang)}" + (f" ({s['was']} {plain(d['median_30d'], lang)})" if _off(d) else "")
                    + f". {d.get('why') or c['site_tagline']}")
            when = format_datetime(_dt.fromisoformat((d.get("day") or date.today().isoformat()) + "T08:00:00").replace(tzinfo=_tz.utc))
            link = f"{BASE}/{lang}/deal/{d['slug']}"
            html_desc = f'<img src="{esc(d["image"])}"><p>{esc(body)}</p>'
            pin_meta.append({"id": d["slug"].rsplit("-", 1)[-1], "image": d["image"], "title": t,
                             "now": plain(d["price_usd"], lang), "was": plain(d["median_30d"], lang) if _off(d) else "",
                             "pct": pct if _off(d) else 0})
            items.append(f"<item><title>{xesc(head)}</title><link>{link}</link><guid isPermaLink=\"true\">{link}</guid>"
                         f"<pubDate>{when}</pubDate><description>{xesc(html_desc)}</description>"
                         f"<enclosure url=\"{xesc(d['image'])}\" type=\"image/jpeg\" length=\"0\"/></item>")
        (OUT / lang / "feed.xml").write_text(
            f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{xesc(c["site_title"])}</title>'
            f'<link>{BASE}/{lang}/</link><description>{xesc(c["meta_description"])}</description><language>{lang}</language>'
            + "".join(items) + "</channel></rss>", encoding="utf-8")
        (OUT / lang / "pins.json").write_text(json.dumps(pin_meta, ensure_ascii=False), encoding="utf-8")   # webgen.pins renders own images
    (OUT / "_headers").write_text("/*/feed.xml\n  Content-Type: application/rss+xml; charset=utf-8\n  Access-Control-Allow-Origin: *\n/logo.png\n  Access-Control-Allow-Origin: *\n/ev/*\n  X-Robots-Tag: noindex\n/gear/catalog.json\n  X-Robots-Tag: noindex\n", encoding="utf-8")
    shutil.copy(ROOT / "webgen" / "logo.png", OUT / "logo.png")
    shutil.copytree(ROOT / "webgen" / "og", OUT / "og", ignore=shutil.ignore_patterns("audio-setup*"))   # share previews
    (OUT / "llms.txt").write_text(   # short site map for AI assistants (ChatGPT, Perplexity, Meta AI...)
        "# dealim.net\n\n> AliExpress deals. Discounts are measured against the store's original price, or the product's price history when enough data exists. "
        "Updated several times a day in Hebrew, Spanish and English.\n\n## Pages\n"
        f"- [Hebrew deals]({BASE}/he/): דילים מאליאקספרס שבאמת ירדו במחיר\n"
        f"- [Spanish deals]({BASE}/es/): ofertas de AliExpress\n"
        f"- [English deals]({BASE}/en/): AliExpress deals\n"
        f"- [Audio picks (Hebrew)]({BASE}/he/niche/audio): DACs, amplifiers and players from official brand stores\n"
        f"- [Audio setup builder: which DAC or amp connects your gear]({BASE}/en/audio-setup), [ES]({BASE}/es/audio-setup), [HE]({BASE}/he/audio-setup)\n"
        f"- [Coupon codes and cart calculator (Spain)]({BASE}/es/coupons), [Israel]({BASE}/he/coupons), [US new customers]({BASE}/en/coupons)\n"
        + "".join(f"  - {n}: {COUPONS.meta(l)}\n" for l, n in (("es", "Spain"), ("he", "Israel"), ("en", "United States"))) +
        f"- [Guide: DACs and amplifiers by budget]({BASE}/en/guide/aliexpress-dac-amplifier-guide), [ES]({BASE}/es/guide/aliexpress-dac-amplifier-guide)\n"
        f"- [Guide: budget IEMs under $100]({BASE}/en/guide/best-budget-iems-under-100-aliexpress)\n"
        f"- [Guía: Attack Shark R5 Ultra y ratones ligeros]({BASE}/es/guide/attack-shark-r5-ultra-merece-la-pena-alternativas)\n"
        f"- [Guide: Mirabox N4 Pro, Ajazz AKP05 and Stream Deck + alternatives]({BASE}/en/guide/mirabox-n4-pro-ajazz-akp05-stream-deck-plus), [ES]({BASE}/es/guide/mirabox-n4-pro-ajazz-akp05-stream-deck-plus)\n"
        f"- [Free deals bot for Telegram groups]({BASE}/en/bot), [ES]({BASE}/es/bot)\n"
        f"- [How discounts are calculated]({BASE}/he/how)\n"
        f"- [Feeds]({BASE}/he/feed.xml), [ES]({BASE}/es/feed.xml), [EN]({BASE}/en/feed.xml)\n\n" + GP.llms(), encoding="utf-8")
    from webgen import check_data   # data for the "paste a link" Telegram bot (Cloudflare Worker)
    print("check.json products:", check_data.build(OUT, archives, LANGS))
    from webgen import discord_feed   # deals the Discord bot may post (Cloudflare Worker)
    print("dc.json deals:", discord_feed.build(OUT, LANGS))
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    # Per-platform short links (dealim.net/tt, /yt, ...): typeable in a TikTok caption or a bio,
    # each a separate path in Cloudflare Web Analytics; the visitor's source then rides along
    # into the Admitad link as subid1, so sales are attributed to the platform too.
    for code in SOURCES:
        (OUT / f"{code}.html").write_text(
            f'<!doctype html><html><head><meta charset="utf-8"><meta name="robots" content="noindex">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="p:domain_verify" content="1e16ad74537698ca877e7bbcb5a11d91"/><title>dealim.net</title></head>'
            f'<body style="font-family:sans-serif;text-align:center;padding:40px">🔥 dealim.net'
            f'<script>'
            f'setTimeout(function(){{var s=null;try{{s=localStorage.getItem("lang")}}catch(e){{}}'
            f'var b=(navigator.languages&&navigator.languages[0]||navigator.language||"").toLowerCase().slice(0,2);if(b=="iw")b="he";'
            f'var l=["he","es","en"].indexOf(s)>-1?s:(["he","es"].indexOf(b)>-1?b:"en");'
            f'location.replace("/"+l+"/?ref={code}"+location.hash)}},700)</script></body></html>', encoding="utf-8")
    # /<lang>/<source> (printed inside videos, e.g. dealim.net/es/tt): keeps both the language and the source
    for lang in LANGS:
        for code in SOURCES:
            to = f"/{lang}/?ref={code}"
            (OUT / lang / f"{code}.html").write_text(
                f'<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex">'
                f'<script>location.replace("{to}")</script><meta http-equiv="refresh" content="1;url={to}"><a href="{to}">dealim.net</a>',
                encoding="utf-8")
    # Without 404.html Cloudflare Pages answers every missing address with the root page and status 200 (soft 404)
    (OUT / "404.html").write_text(
        '<!doctype html><html><head><meta charset="utf-8"><meta name="robots" content="noindex">'
        '<meta name="viewport" content="width=device-width,initial-scale=1"><title>404 | dealim.net</title></head>'
        '<body style="font-family:sans-serif;text-align:center;padding:40px"><h1>404</h1>'
        + "".join(f'<p lang="{l}" dir="{c["dir"]}"><a href="/{l}/">{esc(c["site_title"])}</a></p>' for l, c in LANGS.items())
        + '</body></html>', encoding="utf-8")
    # Live-stream short links dealim.net/l/N (written by video.live): kept alive across rebuilds
    for lf in sorted(DATA.glob("live_links*.json")):
        from video.live import redirect_html, index_html
        pfx = lf.stem.split("_")[2] if lf.stem.count("_") >= 2 else "l"
        (OUT / pfx).mkdir(exist_ok=True)
        links = json.loads(lf.read_text(encoding="utf-8"))
        for x in links:
            (OUT / pfx / f"{x['n']}.html").write_text(redirect_html(x["url"]), encoding="utf-8")
        (OUT / pfx / "index.html").write_text(index_html(links, pfx), encoding="utf-8")
    # Google Search Console ownership file: must stay published or the site loses verification
    (OUT / "google70086153ac75eff1.html").write_text(
        "google-site-verification: google70086153ac75eff1.html", encoding="utf-8")
    from tools.indexnow import KEY as _IK
    (OUT / f"{_IK}.txt").write_text(_IK, encoding="utf-8")      # IndexNow: proves the address list comes from this site
    from growth import pages as audio_growth   # audio question pages, scenario library, calculators to embed, audio sitemap (29.12.2026)
    from webgen import audio_shell as AU
    AU.assets(OUT)
    audio_growth.build(OUT, AU.make(globals()))
    from webgen import links   # last: no page links to a page that was not built (28.12.2026)
    gone = links.finish(OUT, DATA)
    if gone:
        print("links repaired, pages not built:", ", ".join(gone))
    return len(urls)


if __name__ == "__main__":
    print("pages:", build())
