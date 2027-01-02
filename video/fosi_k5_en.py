"""Product video (EN): Moondrop Space Travel 2 Ultra. python -m video.moondrop -> out/moon_video_en.mp4"""
from __future__ import annotations
from . import make
from .closet import F
from .make import H, TMP, W

CSS = f"""
@font-face{{font-family:R;src:url('{(F / "rubik-latin-wght-normal.woff2").as_uri()}');font-weight:300 900}}
*{{box-sizing:border-box;margin:0}}
body{{width:{W}px;height:{H}px;overflow:hidden;font-family:R,sans-serif;color:#fff;position:relative;text-align:center;
 background:radial-gradient(120% 80% at 50% 0%,#5b3fd0 0%,#1f1a4d 55%,#0d0b24 100%)}}
.ad{{position:absolute;top:290px;left:0;right:0;font-size:34px;opacity:.9}}
.h{{position:absolute;top:400px;left:60px;right:60px;font-size:104px;font-weight:900;line-height:1.08}}
.y{{color:#ffd84d}}
.card{{position:absolute;top:760px;left:50%;transform:translateX(-50%);width:720px;height:720px;background:#fff;border-radius:48px;overflow:hidden;display:flex;align-items:center;justify-content:center}}
.card img{{width:100%;height:100%;object-fit:contain}}
.u{{position:absolute;left:40px;right:40px;background:#fff;color:#1f1a4d;border-radius:40px;padding:46px 10px;font-weight:900}}
"""


def pg(b):
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><style>{CSS}</style><body><div class="ad">Ad · affiliate link</div>{b}</body></html>'


def slides(lang):
    img = (TMP / "k5.jpg").as_uri()
    return [
        (pg('<div class="h">PS5 or PC<br>audio sounding<br><span class="y">flat?</span></div>'
            '<div style="position:absolute;top:1100px;left:0;right:0;font-size:220px">\U0001F3AE</div>'), 3.0),
        (pg(f'<div class="h" style="top:360px;font-size:88px">Fosi Audio<br>K5 Pro DAC</div><div class="card" style="top:800px"><img src="{img}"></div>'
            '<div style="position:absolute;top:1560px;left:0;right:0;font-size:56px;font-weight:700">USB-C \u00b7 Optical \u00b7 Mic</div>'), 4.2),
        (pg('<div class="h" style="top:420px">Price today<br>on the page</div>'
            '<div style="position:absolute;top:900px;left:0;right:0;font-size:200px;font-weight:900" class="y">$54.68</div>'
            '<div style="position:absolute;top:1190px;left:0;right:0;font-size:80px;opacity:.8"><s>$103.79</s></div>'
            '<div style="position:absolute;top:1400px;left:60px;right:60px;font-size:50px;font-weight:700">Sale listed until 7 Jan \u00b7 seen 2 Jan 2027</div>'), 3.8),
        (pg('<div class="h" style="top:430px;font-size:100px">Go straight<br>to the product</div>'
            '<div class="u" style="top:850px"><div style="font-size:110px">dealim.net/v/9</div></div>'
            '<div style="position:absolute;top:1160px;left:60px;right:60px;font-size:50px;font-weight:700">Type it in your browser.<br>Price may change.</div>'), 4.0),
    ]


def main():
    from playwright.sync_api import sync_playwright
    TMP.mkdir(parents=True, exist_ok=True)
    make.OUT.mkdir(parents=True, exist_ok=True)
    make.SLIDES_FN, make.PREFIX = slides, "k5_"
    with sync_playwright() as pw:
        make.render("en", pw)


if __name__ == "__main__":
    main()
