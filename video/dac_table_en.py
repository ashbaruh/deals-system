"""Tool video (EN): "Analog output + passive speakers: do I need a DAC?" with the real table of the DAC guide.

    SHOTS=<dir with table.png> python -m video.dac_table_en   -> out/dactableen_video_en.mp4 (silent)
table.png: element screenshot of the first <table> of public/en/guide/aliexpress-dac-amplifier-guide.html (4th column hidden).
"""
from __future__ import annotations

import os
from pathlib import Path

from . import make
from .closet import F
from .make import H, TMP, W

URL1, URL2 = "dealim.net/en/guide/", "aliexpress-dac-amplifier-guide?ref=tt"
CSS = f"""
@font-face{{font-family:R;src:url('{(F / "rubik-latin-wght-normal.woff2").as_uri()}');font-weight:300 900}}
*{{box-sizing:border-box;margin:0}}
body{{width:{W}px;height:{H}px;overflow:hidden;font-family:R,sans-serif;color:#fff;position:relative;text-align:center;
 background:radial-gradient(120% 80% at 50% 0%,#1d8f7e 0%,#12343f 55%,#0b1a26 100%)}}
.ad{{position:absolute;top:70px;left:0;right:0;font-size:34px;opacity:.9}}
.h{{position:absolute;top:170px;left:60px;right:60px;font-size:92px;font-weight:900;line-height:1.08}}
.shot{{position:absolute;left:50%;transform:translateX(-50%);border-radius:36px;box-shadow:0 30px 90px rgba(0,0,0,.5)}}
.y{{color:#ffd84d}}
.u{{position:absolute;left:40px;right:40px;background:#fff;color:#12343f;border-radius:40px;padding:46px 10px;font-weight:900}}
"""


def slides(lang):
    d = Path(os.environ["SHOTS"]).resolve()

    def pg(b):
        return f'<!doctype html><html lang="en"><meta charset="utf-8"><style>{CSS}</style><body><div class="ad">Ad · affiliate links</div>{b}</body></html>'

    return [
        (pg('<div class="h" style="top:380px;font-size:112px">Analog output<br>+ passive speakers.<br><span class="y">Do I need a DAC?</span></div>'
            '<div style="position:absolute;top:1330px;left:0;right:0;font-size:190px">🔌 ❓ 🔈</div>'), 3.4),
        (pg(f'<div class="h" style="font-size:84px">This table answers it</div><img class="shot" style="top:380px;width:900px" src="{(d / "table.png").as_uri()}">'), 5.2),
        (pg('<div class="h" style="top:300px;font-size:96px">Analog out<br>+ passive speakers<br>=</div>'
            '<div style="position:absolute;top:900px;left:60px;right:60px;font-size:120px;font-weight:900" class="y">Just an amplifier.<br>No DAC.</div>'
            '<div style="position:absolute;top:1380px;left:60px;right:60px;font-size:60px;font-weight:700">A DAC is for digital sources like USB</div>'), 3.8),
        (pg('<div class="h" style="top:430px;font-size:104px">Check your setup in the guide</div>'
            f'<div class="u" style="top:800px"><div style="font-size:50px">{URL1}</div><div style="font-size:42px;margin-top:10px">{URL2}</div></div>'
            '<div style="position:absolute;top:1110px;left:60px;right:60px;font-size:54px;font-weight:700">Free, no sign-up.<br>Type the address in your browser.</div>'), 3.8),
    ]


def main():
    from playwright.sync_api import sync_playwright
    TMP.mkdir(parents=True, exist_ok=True)
    make.OUT.mkdir(parents=True, exist_ok=True)
    make.SLIDES_FN, make.PREFIX = slides, "dactableen_"
    with sync_playwright() as pw:
        make.render("en", pw)


if __name__ == "__main__":
    main()
