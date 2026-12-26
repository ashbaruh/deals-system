"""Numbered fashion pick video ("which number do you take?"), the format with the most views so far.

    IDS=28,57,8 HOOK="8 מעילים לחורף" python -m video.closet he
IDS = positions in talia_picks (config/settings.json). CROP="22:0.58" keeps only the left part of an image.
Output: out/closet_video_{lang}.mp4 with our own music loop. No prices on screen: they go stale.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

from PIL import Image

from . import make
from .make import H, OUT, ROOT, TMP, W

F = ROOT / "video" / "fonts"
T = {
    "he": dict(q="איזה מספר את לוקחת?", c="כתבי בתגובות 👇", all="כל הפריטים באתר", tg="דילים חדשים כל יום בטלגרם",
               ch="@mivtzaim_kuponim", url="dealim.net/he/talia", ad="פרסומת · קישורי שותפים"),
    "es": dict(q="¿Con qué número te quedas?", c="Dímelo en comentarios 👇", all="Todo en la web", tg="Ofertas nuevas cada día en Telegram",
               ch="@ofertas_descuentos_es", url="dealim.net/es/talia", ad="Publicidad · enlaces de afiliado"),
    "en": dict(q="Which number are you taking?", c="Tell me in the comments 👇", all="All items on the site", tg="New deals every day on Telegram",
               ch="@discount_deals_promo", url="dealim.net/en/talia", ad="Ad · affiliate links"),
}
CSS = f"""
@font-face{{font-family:R;src:url('{(F / "rubik-hebrew-wght-normal.woff2").as_uri()}');font-weight:300 900;unicode-range:U+0590-05FF,U+200C-2010,U+20AA}}
@font-face{{font-family:R;src:url('{(F / "rubik-latin-wght-normal.woff2").as_uri()}');font-weight:300 900}}
*{{box-sizing:border-box;margin:0}}
body{{width:{W}px;height:{H}px;overflow:hidden;font-family:R,sans-serif;color:#fff;background:#1c1418;position:relative}}
html{{overflow:hidden}}
.bg{{position:absolute;inset:0;transform:scale(1.12);background-size:cover;background-position:center;filter:blur(38px) brightness(.55)}}
.im{{position:absolute;top:300px;left:50px;width:980px;height:1130px;border-radius:44px;background:#fff center/cover no-repeat;box-shadow:0 30px 90px rgba(0,0,0,.5)}}
.num{{position:absolute;top:130px;left:50%;transform:translateX(-50%);width:270px;height:270px;border-radius:50%;background:#ff3d7f;font-size:180px;font-weight:900;display:flex;align-items:center;justify-content:center;border:12px solid #fff}}
.nm{{position:absolute;top:1465px;left:60px;right:60px;text-align:center;font-size:64px;font-weight:800;line-height:1.12;text-shadow:0 4px 18px rgba(0,0,0,.6)}}
.q{{position:absolute;top:150px;left:50px;right:50px;text-align:center;font-weight:900;font-size:118px;line-height:1.04;text-shadow:0 6px 24px rgba(0,0,0,.6)}}
.s{{display:inline-block;background:#ff3d7f;border-radius:60px;padding:18px 44px;font-size:62px;font-weight:800;margin-top:34px}}
.g{{position:absolute;top:640px;left:50px;width:980px;display:grid;grid-template-columns:1fr 1fr;gap:20px}}
.g div{{height:430px;border-radius:32px;background:#fff center/cover no-repeat;position:relative}}
.g b{{position:absolute;top:14px;left:14px;width:96px;height:96px;border-radius:50%;background:#ff3d7f;font-size:62px;display:flex;align-items:center;justify-content:center}}
.e{{position:absolute;left:60px;right:60px;text-align:center}}
.box{{background:#fff;color:#1c1418;border-radius:40px;padding:34px 20px;font-size:74px;font-weight:900;margin-top:22px}}
.ad{{position:absolute;top:60px;left:0;right:0;text-align:center;font-size:34px;opacity:.9}}
"""


def items():
    picks = json.loads((ROOT / "config" / "settings.json").read_text(encoding="utf-8"))["talia_picks"]
    crop = dict((int(a), float(b)) for a, b in (x.split(":") for x in os.environ.get("CROP", "").split(",") if x))
    out = []
    for i in map(int, os.environ["IDS"].split(",")):
        p = picks[i]
        if not (p.get("comm_ok") and p.get("live")):
            sys.exit(f"pick {i} has no commission check or is not live")
        if set(sys.argv[1:] or ["he"]) & set(p.get("hide_langs", [])):
            sys.exit(f"pick {i} is hidden in this language (shipping costs more than the item)")
        f = TMP / f"closet_{p['id']}.jpg"
        subprocess.run(["curl", "-sSf", "-o", str(f), p["img"]], check=True)
        im = Image.open(f).convert("RGB")
        if i in crop:
            im = im.crop((0, 0, int(im.width * crop[i]), im.height))
        im.save(f, quality=94)
        out.append((p, f.as_uri()))
    return out


def slides(lang):
    t, its = T[lang], items()

    def pg(b, bg):
        return (f'<!doctype html><html lang="{lang}" dir="{"rtl" if lang == "he" else "ltr"}"><meta charset="utf-8"><style>{CSS}</style>'
                f'<body><div class="bg" style="background-image:url({bg})"></div>{b}</body></html>')

    n = len(its)
    grid = "".join(f'<div style="background-image:url({u})"><b>{k}</b></div>' for k, (_, u) in enumerate(its[:4], 1))
    out = [(pg(f'<div class="ad">{t["ad"]}</div><div class="q">{os.environ["HOOK"]}<br><span class="s">{t["q"]}</span></div><div class="g">{grid}</div>', its[0][1]), 2.2)]
    for k, (p, u) in enumerate(its, 1):
        out.append((pg(f'<div class="im" style="background-image:url({u})"></div><div class="num">{k}</div><div class="nm">{(p.get("name_" + lang) or p["name"]).replace("ז'קט", "ג'קט").replace(" HXAO", "")}</div>', u), 1.75))
    out.append((pg(f'<div class="e" style="top:330px"><div style="font-size:112px;font-weight:900;line-height:1.05">{t["q"]}</div>'
                   f'<div style="font-size:66px;font-weight:700;margin-top:30px">{t["c"]}</div></div>'
                   f'<div class="e" style="top:830px;font-size:58px;font-weight:700">{t["all"]}<div class="box" dir="ltr">{t["url"]}</div>'
                   f'<div style="margin-top:70px">{t["tg"]}</div><div class="box" dir="ltr">{t["ch"]}</div></div>', its[-1][1]), 3.4))
    print(f"{n} items")
    return out


def main():
    from playwright.sync_api import sync_playwright
    TMP.mkdir(parents=True, exist_ok=True)
    make.SLIDES_FN, make.PREFIX = slides, "closet_"
    loop = OUT / "loop.wav"
    if not loop.exists():
        subprocess.run([sys.executable, "-m", "video.music", str(loop)], check=True, cwd=ROOT)
    with sync_playwright() as pw:
        for lang in sys.argv[1:] or ["he"]:
            mp4 = make.render(lang, pw)
            tmp = mp4.with_suffix(".m.mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-i", str(loop), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                            "-c:a", "aac", "-b:a", "160k", "-af", "volume=0.7", "-shortest", "-movflags", "+faststart", str(tmp)], check=True)
            tmp.replace(mp4)


if __name__ == "__main__":
    main()
