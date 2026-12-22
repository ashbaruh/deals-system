"""Guide (21.12.2026): 'Best budget IEMs under $100 on AliExpress', English only.

Only audiophile_picks with comm_ok are shown (see chifi_guide._ok / COMMISSION RULE in CLAUDE.md).
Specs are quoted from the sources linked in ITEMS; nothing here was listening-tested by us.
"""
import html
import urllib.parse
from datetime import date

from webgen import chifi_guide as CG

SLUG = "best-budget-iems-under-100-aliexpress"
SUBID = "en_guide_iem"
TITLE = "Best Budget IEMs Under $100 on AliExpress (Compared)"
H1 = "🎧 Best budget IEMs under $100 on AliExpress"
META = ("Six wired IEMs under $100 on AliExpress compared by published specs: plug, impedance, sensitivity, "
        "sound tuning, who each one suits and what to check before buying.")

# id, plug, impedance, sensitivity, about, good for, skip if, source url, source name
ITEMS = [
    ("1005010266131600", "3.5 mm or USB-C (by option)", "32 Ω", "103 dB at 1 kHz",
     "One 10 mm DLC-diaphragm dynamic driver. The maker describes a warm, bass-forward tuning.",
     "A first wired IEM on a small budget, including phones without a headphone jack (USB-C option).",
     "You want a neutral or bright sound.",
     "https://www.linsoul.com/products/kiwi-ears-belle", "Linsoul"),
    ("1005011688328267", "3.5 mm or USB-C (by option)", "Not stated", "Not stated",
     "10 mm dynamic driver with a detachable 2-pin cable. Tom's Guide reports strong bass and lively treble.",
     "Listeners who like both bass and treble to stand out; the USB-C version has an inline mic.",
     "You are sensitive to lively treble, or you buy by published electrical specs.",
     "https://www.tomsguide.com/audio/earbuds/dunu-titan-x-iems-review", "Tom's Guide"),
    ("1005011939578482", "3.5 mm or USB-C (by option)", "32 Ω", "103 dB at 1 kHz",
     "DLC dynamic driver, 0.78 mm 2-pin cable. The maker describes a warm sound with strong sub-bass and full mids.",
     "Vocals plus deep bass; there are mic options in both 3.5 mm and USB-C.",
     "You want crisp, very detailed treble.",
     "https://www.linsoul.com/products/kiwi-ears-x-b_media-chorus", "Linsoul"),
    ("1005010198633151", "Check the listing", "22 Ω", "110 dB (1 kHz, 500 mVrms)",
     "10 mm dynamic driver, 0.78 mm 2-pin cable, storage bag in the box. The maker describes a warm tuning.",
     "Those who want a pouch included and a warm sound.",
     "You need a mic or USB-C: the product page we used states neither.",
     "https://www.linsoul.com/products/hiby-yula", "Linsoul"),
    ("1005010804244226", "3.5 mm, or USB-C with mic (by option)", "18 Ω", "106 dB at 1 kHz",
     "10 mm titanium-coated dynamic driver, 0.78 mm 2-pin cable. The maker describes a balanced, neutral tuning.",
     "Anyone who prefers a balanced sound over heavy bass.",
     "You want big bass, or a carrying case in the box (none is listed).",
     "https://www.linsoul.com/products/kiwi-ears-cadenza-ii", "Linsoul"),
    ("1005006182121651", "3.5 mm and 4.4 mm", "33 Ω", "122 dB/Vrms at 1 kHz",
     "Single dynamic driver with a ceramic-coated diaphragm, 0.78 mm 2-pin cable with both plugs.",
     "You already have, or plan to get, a DAC or player with a 4.4 mm balanced output.",
     "You only need a simple phone earphone with a mic: no mic option is stated.",
     "https://amp.apos.audio/products/moondrop-aria-2-iems", "Apos"),
]

CHECK = [
    "The option you select. The same listing can sell 3.5 mm, 3.5 mm with mic and USB-C versions at different prices.",
    "Your phone's port. No headphone jack means a USB-C option or a USB DAC dongle.",
    "Fit. The seal of the ear tip changes bass a lot; try every size in the box.",
    "The seller. Buy from the brand's store or a known audio dealer.",
    "The final total at checkout: shipping and tax depend on your country.",
]

QA = [
    ("Do budget IEMs need an amplifier?",
     "Usually not. These are low-impedance models that a phone or laptop can drive. A dongle helps if your device has no jack, sounds noisy or is too quiet."),
    ("Can I compare the sensitivity numbers directly?",
     "Not always. Brands use different units (per milliwatt or per volt) and some do not say which. Use them as a rough guide only."),
    ("What does 0.78 mm 2-pin mean?",
     "It is the connector between the earpiece and the cable. A damaged cable can be replaced with another 0.78 mm 2-pin cable."),
    ("Did you test these IEMs?",
     "No. This comparison uses published specs, the makers' descriptions and, where noted, a third-party review."),
]


def items(settings: dict) -> list:
    ok = CG._ok(settings)
    return [(ok[i[0]],) + i[1:] for i in ITEMS if i[0] in ok]


def body(settings: dict, money) -> str:
    esc = html.escape
    its = items(settings)
    base = settings.get("affiliate_base", "https://rzekl.com/g/1e8d11449413a2dc498e16525dc3e8/")
    ck = max((x[0].get("checked", "") for x in its), default="")
    d = date.fromisoformat(ck).strftime("%d %B %Y") if ck else ""
    cell = 'style="padding:7px 4px;border-bottom:1px solid #dfe7e5;text-align:start"'

    def url(x):
        return (base + "?ulp=" + urllib.parse.quote("https://www.aliexpress.com/item/" + x["id"] + ".html", safe="")
                + "&subid=" + SUBID)

    def link(x, text):
        return f'<a rel="sponsored nofollow" target="_blank" href="{esc(url(x))}">{text}</a>'

    out = (f'<section class="hero" style="background:linear-gradient(135deg,#0d1b2a,#1b998b);color:#fff"><h1>{esc(H1)}</h1>'
           f'<p style="color:inherit;opacity:.95">{len(its)} wired in-ear monitors, compared by published specs. '
           f'We have not listening-tested them. Some links are affiliate links: if you buy, we earn a small commission at no cost to you.</p></section>')
    head = "".join(f"<th {cell}>{c}</th>" for c in ("Model", "Plug", "Impedance", "Sensitivity", "Price"))
    trs = "".join("<tr>" + "".join(f"<td {cell}>{v}</td>" for v in
                  (link(x, esc(x["name"])), esc(plug), esc(imp), esc(sens), money(x["price_usd"], "en"))) + "</tr>"
                  for x, plug, imp, sens, *_ in its)
    out += (f'<h2>📊 Quick comparison</h2><div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:.88rem">'
            f'<thead><tr>{head}</tr></thead><tbody>{trs}</tbody></table></div><h2>Who each one is for</h2>')
    for x, _plug, _imp, _sens, about, good, skip, src, sname in its:
        u = esc(url(x))
        out += (f'<article class="deal-row"><a class="pic" rel="sponsored nofollow" target="_blank" href="{u}">'
                f'<img src="{esc(x["img"])}" alt="{esc(x["name"])}" loading="lazy" referrerpolicy="no-referrer" width="150" height="150"></a>'
                f'<div><a class="t" rel="sponsored nofollow" target="_blank" href="{u}">{esc(x["name"])}</a>'
                f'<p style="margin:6px 0">{esc(about)}</p><p style="margin:6px 0">✅ <b>Good for:</b> {esc(good)}<br>'
                f'❌ <b>Skip if:</b> {esc(skip)}</p><p style="margin:6px 0;font-size:.85rem">Source: <a href="{esc(src)}" target="_blank" rel="nofollow noopener">{esc(sname)}</a></p>'
                f'<div class="row-foot" style="flex-wrap:wrap"><span class="meta">{esc(x.get("store", ""))}</span><span class="price">{money(x["price_usd"], "en")}</span>'
                f'<a class="go-btn" rel="sponsored nofollow" target="_blank" href="{u}">See current price</a></div></div></article>')
    out += f'<h2>What to check before you buy</h2><ul>{"".join(f"<li>{esc(t)}</li>" for t in CHECK)}</ul>'
    out += "<h2>❓ Frequently asked questions</h2>" + "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in QA)
    out += (f'<p style="opacity:.75;font-size:.9rem">Prices checked {d}; they can change.</p>'
            f'<p style="text-align:center;font-weight:700"><a href="/en/guide/{CG.SLUG}.html?slot=iem_dac">Need a DAC or amp? Read the guide</a><br>'
            f'<a href="/en/audio-setup.html?slot=guide_iem">What do you need to connect your headphones? Build it</a><br>'
            f'<a href="/en/niche/audio.html">More audio deals →</a></p>')
    return out


def schema(settings: dict) -> dict:
    return {"@context": "https://schema.org", "@type": "Article", "headline": TITLE, "description": META,
            "datePublished": "2026-12-21", "dateModified": date.today().isoformat(), "inLanguage": "en",
            "image": items(settings)[0][0]["img"], "author": {"@type": "Organization", "name": "dealim.net"}}


def banner() -> str:
    """Link from the English audio category."""
    return (f'<a href="/en/guide/{SLUG}.html?slot=iem_niche" style="display:block;margin:16px 0;padding:14px 18px;border-radius:14px;'
            f'background:linear-gradient(90deg,#1b263b,#415a77);color:#fff;font-weight:700;text-decoration:none">🎧 Best budget IEMs under $100 → Read the comparison</a>')
