"""Product video (EN): Moondrop Space Travel 2 Ultra. python -m video.moondrop -> out/v3_video_en.mp4"""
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
    return f'<!doctype html><html lang="es"><meta charset="utf-8"><style>{CSS}</style><body><div class="ad">Anuncio · enlace de afiliado</div>{b}</body></html>'


def slides(lang):
    img = (TMP / "v3.jpg").as_uri()
    return [
        (pg('<div class="h" style="font-size:96px">Hasta 300 W×2<br>con un ampli<br><span class="y">de 46 $</span></div>'
            '<div style="position:absolute;top:1100px;left:0;right:0;font-size:220px">\U0001F50A</div>').replace("Anuncio \u00b7 enlace de afiliado", "Anuncio \u00b7 enlace de afiliado"), 3.0),
        (pg(f'<div class="h" style="top:360px;font-size:88px">Fosi Audio V3<br>TPA3255</div><div class="card" style="top:800px"><img src="{img}"></div>'
            '<div style="position:absolute;top:1560px;left:0;right:0;font-size:56px;font-weight:700">Clase D \u00b7 2\u00d7300 W \u00b7 2\u20138 \u03a9</div>'), 4.2),
        (pg('<div class="h" style="top:420px">Precio hoy<br>en la ficha</div>'
            '<div style="position:absolute;top:900px;left:0;right:0;font-size:200px;font-weight:900" class="y">$46.37</div>'
            '<div style="position:absolute;top:1190px;left:0;right:0;font-size:80px;opacity:.8"><s>$77.99</s></div>'
            '<div style="position:absolute;top:1400px;left:60px;right:60px;font-size:50px;font-weight:700">Sin fuente de alimentaci\u00f3n (se compra aparte) \u00b7 visto 1 ene 2027</div>'), 3.8),
        (pg('<div class="h" style="top:430px;font-size:100px">Ve directo<br>al producto</div>'
            '<div class="u" style="top:850px"><div style="font-size:110px">dealim.net/v/7</div></div>'
            '<div style="position:absolute;top:1160px;left:60px;right:60px;font-size:50px;font-weight:700">Escr\u00edbelo en tu navegador.<br>El precio puede cambiar.</div>'), 4.0),
    ]


def main():
    from playwright.sync_api import sync_playwright
    TMP.mkdir(parents=True, exist_ok=True)
    make.OUT.mkdir(parents=True, exist_ok=True)
    make.SLIDES_FN, make.PREFIX = slides, "v3_"
    with sync_playwright() as pw:
        make.render("es", pw)


if __name__ == "__main__":
    main()
