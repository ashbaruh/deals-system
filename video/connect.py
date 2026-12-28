"""Tool video: "what do I need between a TV and passive speakers?" with real captures of /en/audio-setup.

    SHOTS=<dir with pick.png, chain.png> python -m video.connect en   -> out/connect_video_en.mp4 (silent)
Captures: phone view (400 px, scale 2.5) of the tool with de=tv&a=pas&p=200. Update PRICE_NOTE with the page's check date.
"""
from __future__ import annotations

import os
from pathlib import Path

from . import make
from .closet import F
from .make import H, TMP, W

URL = "dealim.net/en/audio-setup?ref=tt"
TOTAL, PRICE_NOTE = "$92.90", "Prices checked 24 Dec. Tax, shipping and cables not included."
CSS = f"""
@font-face{{font-family:R;src:url('{(F / "rubik-latin-wght-normal.woff2").as_uri()}');font-weight:300 900}}
*{{box-sizing:border-box;margin:0}}
body{{width:{W}px;height:{H}px;overflow:hidden;font-family:R,sans-serif;color:#fff;position:relative;text-align:center;
 background:radial-gradient(120% 80% at 50% 0%,#1d8f7e 0%,#12343f 55%,#0b1a26 100%)}}
.ad{{position:absolute;top:70px;left:0;right:0;font-size:34px;opacity:.9}}
.h{{position:absolute;top:170px;left:60px;right:60px;font-size:92px;font-weight:900;line-height:1.08}}
.shot{{position:absolute;left:50%;transform:translateX(-50%);border-radius:36px;box-shadow:0 30px 90px rgba(0,0,0,.5)}}
.n{{display:block;margin:0 auto;width:800px;border-radius:36px;padding:34px 20px;background:#fff;color:#12343f;font-size:62px;font-weight:900}}
.a{{font-size:46px;font-weight:700;padding:20px 0;color:#ffd84d}}
.o{{background:#ffd84d}}
"""


def slides(lang):
    d = Path(os.environ["SHOTS"]).resolve()

    def pg(b):
        return f'<!doctype html><html lang="en"><meta charset="utf-8"><style>{CSS}</style><body><div class="ad">Ad · affiliate links</div>{b}</body></html>'

    return [
        (pg('<div class="h" style="top:420px;font-size:138px">Good old speakers.<br>New TV.<br><span style="color:#ffd84d">Nowhere to plug them in?</span></div>'
            '<div style="position:absolute;top:1330px;left:0;right:0;font-size:190px">📺 ❓ 🔈</div>'), 2.8),
        (pg('<div class="h">You need two boxes in between</div><div style="position:absolute;top:470px;left:0;right:0">'
            '<div class="n">📺 TV</div><div class="a">↓ optical cable</div><div class="n o">DAC</div><div class="a">↓ audio cable</div>'
            '<div class="n o">Amplifier</div><div class="a">↓ speaker wire</div><div class="n">🔈 Passive speakers</div></div>'
            '<div style="position:absolute;top:1560px;left:80px;right:80px;font-size:44px">Your TV needs an optical output</div>'), 4.2),
        (pg(f'<div class="h" style="font-size:84px">Which ones? Pick three things</div><img class="shot" style="top:400px;width:720px" src="{(d / "pick.png").as_uri()}">'), 3.6),
        (pg(f'<div class="h" style="font-size:84px">Cheapest match: about <span style="color:#ffd84d">{TOTAL}</span></div>'
            f'<img class="shot" style="top:400px;width:860px" src="{(d / "chain.png").as_uri()}">'
            f'<div style="position:absolute;top:1640px;left:60px;right:60px;font-size:38px">{PRICE_NOTE}</div>'), 4.6),
        (pg(f'<div class="h" style="top:480px;font-size:112px">Try it with your own gear</div>'
            f'<div style="position:absolute;top:860px;left:40px;right:40px;background:#fff;color:#12343f;border-radius:40px;padding:50px 10px;font-size:52px;font-weight:900">{URL}</div>'
            '<div style="position:absolute;top:1090px;left:60px;right:60px;font-size:54px;font-weight:700">Free, no sign-up. Type it in your browser.</div>'), 3.8),
    ]


def main():
    from playwright.sync_api import sync_playwright
    TMP.mkdir(parents=True, exist_ok=True)
    make.SLIDES_FN, make.PREFIX = slides, "connect_"
    with sync_playwright() as pw:
        make.render("en", pw)


if __name__ == "__main__":
    main()
