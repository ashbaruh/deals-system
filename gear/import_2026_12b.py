"""Second import (28.12.2026, 22:40-01:00): about 90 more makers, UK shop prices, new kinds of gear. Every value was read on that day on the page
named in `src`, or on the shop page that the shop search link opens. Sites whose terms ban automated reading were left out (gear/coverage.json).
Run once:  python -m gear.import_2026_12b   (keeps every older record; saves the previous version first)"""
import json
import re
from pathlib import Path
from urllib.parse import quote_plus

from gear import update

D = "2026-12-28"
SHOP = {"P": "https://petertyson.co.uk/catalogsearch/result/?q=", "A": "https://www.audioaffair.co.uk/catalogsearch/result/?q="}
ROLE = {"b": "bookshelf", "t": "tower", "c": "center", "s": "surround", "h": "height", "o": "onwall"}
IO = {"e": "earc", "a": "arc", "o": "optical", "c": "coax", "u": "usb", "b": "bt", "n": "net", "l": "line", "p": "phono", "m": "phono_mc", "x": "xlr", "M": "main_in", "h": "hdmi"}
OUT = {"l": "line", "x": "xlr", "s": "sub", "r": "pre", "h": "headphone", "o": "optical", "c": "coax", "u": "usb", "H": "hdmi", "m": "phono_mm"}
NC = "condition not stated"
ITEMS, PRICES = {}, []


def sid(s):
    return "-".join(re.findall(r"[a-z0-9]+", s.lower().replace("²", " mk2").replace("&", " ").replace("+", " plus ")))


def shop(letter, name):
    return {"u": SHOP[letter] + quote_plus(re.sub(r"[()]", "", name).lower()), "d": D, "k": "shop"}


def base(brand, model, typ, url="", kind="maker"):
    old = model.endswith("*")
    m = model.rstrip("*").strip()
    i = {"id": sid(f"{brand} {m}"), "brand": brand, "model": m, "type": typ, "src": [{"u": url, "d": D, "k": kind}] if url else [], "f": {}}
    if old:
        i["old"] = True
    if i["id"] in ITEMS:
        raise SystemExit("twice: " + i["id"])
    ITEMS[i["id"]] = i
    return i


def money(i, p, unit):
    """'699P' = 699 pounds at Peter Tyson, '1395A' = at Audio Affair."""
    if not p:
        return
    s = shop(p[-1], f"{i['brand']} {i['model']}")
    if s not in i["src"]:
        i["src"].append(s)
    if unit:
        i["f"]["price_uk"] = {"v": float(p[:-1]), "u": "GBP", "c": unit, "m": "UK", "s": i["src"].index(s)}


def num(x):
    return float(x) if "." in x else int(x)


def spk(brand, url, sc, fc, text, z0="", kind="maker"):
    """model|role|sens|znom|zmin|low|high|amp|price|page"""
    for ln in text.strip().splitlines():
        a = (ln.strip().split("|") + [""] * 10)[:10]
        i = base(brand, a[0], "speaker", url.replace("{}", a[9]) if url and (a[9] or "{}" not in url) else "", kind)
        i["role"] = ROLE[a[1]]
        money(i, a[8], {"c": "each"}.get(a[1], "" if a[1] in "sho" else "pair"))
        if not i["src"]:
            raise SystemExit("no source: " + ln)
        f = i["f"]
        if a[2]:
            f["sens"] = {"v": num(a[2]), "u": "dB", "c": sc}
        z = a[3] or z0
        if z and "-" in z:
            f["compat"] = {"v": [int(x) for x in z.split("-")], "u": "ohm", "c": "maker: works with amplifier outputs rated for these loads"}
        elif z:
            f["znom"] = {"v": num(z), "u": "ohm"}
        if a[4]:
            f["zmin"] = {"v": num(a[4]), "u": "ohm"}
        if a[5]:
            f["fr"] = {"v": [num(a[5]), num(a[6]) if a[6] else None], "u": "Hz", "c": fc}
        if a[7]:
            f["ampw"] = {"v": [int(x) for x in a[7].split("-")], "u": "W"}


def amp(brand, url, pc, text, kind="maker"):
    """model|w8|w4|inputs|outputs|price|page|flags   flags: pw power amp, pre preamp, chN channels, w6=, HT"""
    for ln in text.strip().splitlines():
        a = (ln.strip().split("|") + [""] * 8)[:8]
        i = base(brand, a[0], "amp", url.replace("{}", a[6]) if url and (a[6] or "{}" not in url) else "", kind)
        money(i, a[5], "each")
        if not i["src"]:
            raise SystemExit("no source: " + ln)
        f = i["f"]
        if a[1]:
            f["w8"] = {"v": num(a[1]), "u": "W", "c": f"8 ohm, {pc}"}
        if a[2]:
            f["w4"] = {"v": num(a[2]), "u": "W", "c": f"4 ohm, {pc}"}
        fl = a[7].split()
        if a[3]:
            f["inputs"] = {"v": [IO[x] for x in a[3]]}
        if a[4]:
            f["outputs"] = {"v": [] if a[4] == "-" else [OUT[x] for x in a[4]]}
        for x in fl:
            if x in ("pw", "pre"):
                i["kind"] = {"pw": "power", "pre": "pre"}[x]
            elif x.startswith("ch"):
                f["ch"] = {"v": int(x[2:])}
            elif x.startswith("w6="):
                f["w6"] = {"v": num(x[3:]), "u": "W", "c": f"6 ohm, {pc}"}
        if i.get("kind") == "power" and "inputs" not in f:
            f["inputs"] = {"v": ["main_in"]}


def avr(brand, url, pc, text, kind="maker"):
    """model|amps|w8|decodes|eq|inputs|price|page|subs|pre   amps 0 = processor without amplifiers"""
    for ln in text.strip().splitlines():
        a = (ln.strip().split("|") + [""] * 10)[:10]
        i = base(brand, a[0], "avr", url.replace("{}", a[7]) if url and (a[7] or "{}" not in url) else "", kind)
        money(i, a[6], "each")
        if not i["src"]:
            raise SystemExit("no source: " + ln)
        f = i["f"]
        if a[1] != "":
            f["amps"] = {"v": int(a[1])}
            if a[1] == "0":
                i["kind"] = "proc"
        if a[2]:
            f["w8"] = {"v": num(a[2]), "u": "W", "c": f"8 ohm, {pc}"}
        if a[3]:
            f["proc"] = {"v": a[3]}
        if a[4]:
            f["eq"] = {"v": [a[4]]}
        if a[5]:
            f["inputs"] = {"v": [IO[x] for x in a[5]]}
        if a[8]:
            f["subs"] = {"v": int(a[8])}
        if a[9]:
            f["pre"] = {"v": a[9]}


def box(brand, typ, url, text, kind="maker"):
    """model|inputs|outputs|price|page|low|high|extra   for active speakers, DACs, streamers, phono stages, soundbars, turntables, TVs, players"""
    for ln in text.strip().splitlines():
        a = (ln.strip().split("|") + [""] * 8)[:8]
        i = base(brand, a[0], typ, url.replace("{}", a[4]) if url and (a[4] or "{}" not in url) else "", kind)
        money(i, a[3], "pair" if typ == "active" and a[7] != "each" else "each")
        if not i["src"]:
            raise SystemExit("no source: " + ln)
        f = i["f"]
        if typ == "active" and a[7] == "each":
            i["one"] = True                     # one box or one speaker plays alone: never doubled in a total
        if a[1]:
            f["inputs"] = {"v": ([] if a[1] == "-" else ["phono_mm" if x == "p" and typ == "phono" else IO[x] for x in a[1]])}
        if a[2]:
            o = [] if a[2] == "-" else [OUT[x] for x in a[2]]
            if typ == "active":
                if "sub" in o:
                    f["sub_out"] = {"v": 1}
            else:
                f["outputs"] = {"v": o}
        if a[5]:
            f["fr"] = {"v": [num(a[5]), num(a[6]) if a[6] else None], "u": "Hz", "c": "-6 dB" if brand in ("Genelec", "ADAM Audio") else "tolerance not stated"}
        for x in a[7].split():
            if x.startswith("d="):
                f["design"] = {"v": x[2:]}
            elif x.startswith("z="):
                f["znom"] = {"v": num(x[2:]), "u": "ohm"}


def sub(brand, url, text, kind="maker"):
    """model|low|high|rms|inputs|price|page"""
    for ln in text.strip().splitlines():
        a = (ln.strip().split("|") + [""] * 7)[:7]
        i = base(brand, a[0], "sub", url.replace("{}", a[6]) if url and (a[6] or "{}" not in url) else "", kind)
        money(i, a[5], "each")
        if not i["src"]:
            raise SystemExit("no source: " + ln)
        f = i["f"]
        if a[1]:
            f["fr"] = {"v": [num(a[1]), num(a[2]) if a[2] else None], "u": "Hz", "c": "tolerance not stated"}
        if a[3]:
            f["rms"] = {"v": num(a[3]), "u": "W", "c": "RMS"}
        if a[4]:
            f["inputs"] = {"v": [{"l": "line", "f": "lfe", "s": "speaker"}[x] for x in a[4]]}


def usd(name, v, unit="each", s=0, f="price"):
    i = ITEMS[sid(name)]
    i["f"][f] = {"v": v, "u": "EUR" if f == "price_eu" else "USD", "c": unit, "m": "EU" if f == "price_eu" else "US", "s": s}


V = "2.83 V / 1 m"
T0 = "tolerance not stated"
AMPC = "maker's rated output"
SHC = "shop's figure, condition not stated"

# ---------------------------------------------------------------- loudspeakers
spk("Dynaudio", "https://dynaudio.com/home-audio/{}", V, "±3 dB", """
Emit 10|b|86|6||64|25000|||emit/emit-10
Emit 20|b|86|6||53|25000|||emit/emit-20
Emit 30|t|88|4||45|25000|||emit/emit-30
Emit 50|t|86|4||33|25000|||emit/emit-50
Emit 25C|c|87|4||53|25000|||emit/emit-25c
Evoke 10|b|84|6||47|23000|||evoke/evoke-10
Evoke 20|b|86|6||40|23000|||evoke/evoke-20
Evoke 30|t|88|4||40|23000|||evoke/evoke-30
Evoke 50|t|87|4|3|35|23000|||evoke/evoke-50
Evoke 25C|c|88|4||50|23000|||evoke/evoke-25c
Contour 20i|b|86|4||39|23000|||contour-i/contour-20i
Contour 30i|t|87|4||32|23000|||contour-i/contour-30i
Contour 60i|t|88|4||28|23000|||contour-i/contour-60i
Contour 25Ci|c|87|4||35|23000|||contour-i/contour-25ci
Contour 20 Black Edition|b|86|4||50|23000|||black-edition/contour-20-black-edition
Confidence 20|b|87|6|5|42|22000|||confidence/confidence-20
Confidence 30|t|88|4|2.8|38|22000|||confidence/confidence-30
Confidence 50|t|87|4|2.7|35|22000|||confidence/confidence-50
Confidence 60|t|87|4|3.7|29|22000|||confidence/confidence-60
Confidence 50i|t|88|4||37|27000|||confidence-i/confidence-50i
Heritage Special|b|85|4||42|23000|||heritage-collection/heritage-special
Contour Legacy|t|90|4||42|29000|||heritage-collection/contour-legacy
Special Forty|b|86|6||41|23000|||special-forty/special-forty
Evidence Platinum Collector's Edition|t|89|4||28|25000|||evidence/evidence-platinum-collectors-edition
Consequence Ultimate Edition*|t|85|4||17|30000|||consequence/consequence-ultimate-edition""")
sub("Dynaudio", "https://dynaudio.com/home-audio/sub/{}", "Sub 3||||||sub-3\nSub 6||||||sub-6")
box("Dynaudio", "active", "https://dynaudio.com/home-audio/{}", "Focus 10||||focus\nFocus 30||||focus\nFocus 50||||focus\nFocus 30 XD*||||focus-xd")

spk("Fyne Audio", "https://fyneaudio.com/product/{}/", V, T0, """
F300i|b|87|||||20-70||f300i
F301i|b|89|||||35-150||f301i
F301*|b|89|||||25-100||f301
F302i|t|90|||||40-180||f302i
F303i|t|91|||||30-120||f303i
F303*|t|91|||||||f303
F300i LCR|c|90|||||25-100||f300i-lcr
F5E|b|87|||||30-90||f5e
F55E|t|88|||||30-120||f55e
F501E|t|90|||||30-150||f501e
F5E LCR|c|88|||||30-100||f5e-lcr
F502E LCR|c|92|||||30-150||f502e-lcr
F500|b|89|||||30-120||f500
F501|t|90|||||35-150||f501
F502|t|91|||||40-180||f502
F500C|c|91|||||30-120||f500c
F500SP|b|90|||||30-120|1799P|f500sp
F501SP|t|91|||||30-180|3799P|f501sp
F502SP|t|92|||||30-200|5299P|f502sp
F57SP-6|t|91||||||1499P|f57sp-6
F57SP-8|t|92||||||1999P|f57sp-8
F501S|t|90|||||30-150||f501s
F502S|t|91|||||30-180||f502s
F502S LCR|c|90|||||||f502s-lcr
F700|b|89|||||30-150||f700
F701|b|91|||||||f701
F702|t|92|||||||f702
F703|t|94|||||||f703
F704|t|96|||||||f704
F701SP|b|90|||||||f701sp
F702SP|t|92|||||||f702sp
F703SP|t|94|||||||f703sp
F704SP|t|96|||||||f704sp
F1-5|b|87|||||||f1-5
F1-8|t|91|||||||f1-8
F1-10|t|94|||||||f1-10
F1-12|t|96|||||||f1-12
Vintage Five|b|87|||||||vintage-five
Vintage Ten|t|94|||||||vintage-ten
Vintage Twelve|t|96|||||||vintage-twelve
Vintage Fifteen|t|97|||||||vintage-fifteen
Vintage Classic X|t|||||||6499P
Vintage Classic XII|t|||||||8499P""", z0="8")
sub("Fyne Audio", "https://fyneaudio.com/product/{}/", "F3-8||||||f3-8\nF3-10|||||299P|f3-10\nF3-12||||||f3-12")

spk("MartinLogan", "https://www.martinlogan.com/en/product/{}", "condition not read", T0, """
Neolith|t|90|4||23|22000|||neolith
Renaissance ESL 15A|t|92|4||22|21000|20-700||renaissance-esl-15a
Expression ESL 13A|t|91|4||24|23000|20-600||expression-esl-13a
Impression ESL 11A|t|91|4||29|23000|20-550||impression-esl-11a
Classic ESL 9|t|90|4||34|23000|20-400||classic-esl-9
Illusion ESL C34A|c|90|6||45|23000|||illusion-esl-c34a
Focus ESL C18|c|90|4||50|23000|||focus-esl-c18
Motion 2i|b|86|6||110|23000|||motion-2i
Motion 4i|b|90|4||70|23000|20-150||motion-4i
Motion 6i|c|89|6||||||motion-6i
Motion 8i|c|89|4||70|23000|||motion-8i
Motion B10|b|92|5||56||20-200|1395A
Motion C10|c|93|4||63|||1194.99A
Motion MP10|c|92|5||81|||
Motion XT B100|b|93|4||45||20-250|1895A
Motion XT F100|t|92|4||31||20-450|5495A
Motion XT F200|t|92|4||27||20-600|6495A
Motion F10|t|92|4||38||20-250|2994.99A
Motion F20|t|92|4||35||20-300|3995A
Motion XT C100|c|93|5||42||20-300|1794.99A""".replace("Motion MP10|c|92|5||81|||\n", ""))
sub("MartinLogan", "", "Grotto 12|22|120|||2358.99A\nGrotto 15|20|120|||2889A", "shop")

spk("Bowers & Wilkins", "", NC, T0, """
607 S3|b||8|||||599P
606 S3|b|||||||699P
603 S3|t||8|3||||1849P
HTM6 S3|c||||72|||469P
707 S3|b|84|||45|||1299P
706 S3|b|88|8|3.7|45|||1649P
705 S3|b|88|||45|||2599P
704 S3|t|88|8|3.1|43|||2999P
703 S3|t|90|8|3.1|28|||4199P
702 S3|t|90|8|3.1|28|||5499P
HTM71 S3|c|89|8|3.1|45|||1699P
HTM72 S3|c|87|8|4.3|48|||1099P
705 S3 Signature|b|88|||50|||3399P
702 S3 Signature|t|90|8|3.1|46|||7299P
805 D4|b|88|8|4.6|34|||8749P
804 D4|t|89|8|3|20|||13999P
801 D4|t|90|8|3|13|||35999P
801 D4 Signature|t|||||||47499P
Nautilus|t|||||||95000P
M-1|b|85|||64|||""".replace("703 S3|t|90|8|3.1", "703 S3|t|90||3.1").replace("|8|3.7", "||3.7").replace("|8|3.1", "||3.1").replace("|8|4.3", "||4.3").replace("|8|4.6", "||4.6").replace("|8|3|", "||3|").replace("\nM-1|b|85|||64|||", ""), kind="shop")
sub("Bowers & Wilkins", "", "ASW608|||||649P\nASW610|||||799P\nDB4S|||||1949P", "shop")

spk("Focal", "", NC, T0, """
Theva N1|b|89|8||||25-100|529P
Theva N2|t|90||2.9||||1199P
Theva N3|t|91||2.9||||1499P
Theva N3-D|t|||||||1799P
Theva Center|c|91|8|||||349P
Theva Surround|s|89||||||349P
Aria Evo X N1|b|89.5|8||55||25-120|849P
Aria Evo X N2|t|91.5||2.9||||2369P
Aria Evo X N3|t|92||2.8|||40-300|2679P
Aria Evo X N4|t|92.5||2.5||||3499P
Aria Evo X Center|c|91||4.3||||699P
Aria SR900|s|||||||549P
Kanta N1|b|88||3.9||||5499P
Kanta N2|t|91||3.1||||8299P
Kanta N3|t|91||3||||9999P
Kanta Center|c|91||3.5||||2799P
Sopra N1|b|89||3.9||||7999P
Sopra N2|t|91||3.1||||14999P
Sopra N3|t|91.5||3.1||||17999P
Sopra Center|c|91||4.1||||3299P
Scala Utopia Evo|t|92||3.2||||29999P
Maestro Utopia Evo|t|93||3.1||||59999P
Stella Utopia EM Evo|t|94||2.8||||109999P
Grande Utopia EM Evo|t|94||3||||219999P""", kind="shop")
sub("Focal", "", "Sub 600P|||||648.99A\nChora 600P|||||549P\nSub 1000F|||||849P", "shop")
box("Focal", "active", "", "Diva Utopia|||29999P", "shop")

spk("Sonus faber", "", NC, T0, """
Lumina I|b|84|||65|||925P
Lumina II|b|86|||55|||1150P
Lumina II Amator|b|86|||55|||1520P
Lumina III|t|||||||2300P
Lumina V|t|89|||38|||2875P
Lumina V Amator|t|89|||38|||3475P
Sonetto I G2|b|||||||2125P
Sonetto II G2|b|||||||2675P
Sonetto III G2|t|||||||4850P
Sonetto V G2|t|||||||6595P
Sonetto VIII G2|t|||||||8475P
Sonetto Center I G2|c|||||||2725P
Olympica Nova Center I|c|90|||45|||5175P
Guarneri G5|b|86|||40|||15775P
Maxima Amator|t|88|||35|||17500P
Electa Amator III|b|88|||40|||10890P
Il Cremonese ex3me|t|92|||25|||60000P""", z0="4", kind="shop")
sub("Sonus faber", "", "Gravis I|||||985P\nGravis II|||||1399P", "shop")
box("Sonus faber", "active", "", "Duetto|||1999P||37\nOmnia|||849P||30||each", "shop")

spk("Paradigm", "https://www.paradigm.com/en/{}", "anechoic, voltage not stated", T0, """
Persona B|b|89|8||||||passive/persona-b
Persona C|c|90|8||||||center/persona-c
Founder 40B|b|89|8||69|23000|||passive/founder-40b
Founder 90C|c|91|8||55|23000|||center/founder-90c
Founder 70LCR|c|89|8||79|23000|||center/founder-70lcr
Premier 100B v2|b|87|8||62|23000|||bookshelf/premier-120b-v2
Premier 220B v2|b|88|8||58|23000|||bookshelf/premier-220b-v2
Premier 520LCR v2|c|90|8||75|23000|||center/premier-520lcr-v2
Premier 620C v2|c|90|8||49|23000|||center/premier-620c-v2
Prestige 15B*|b|87|8||57|20000|||passive/prestige-15b
Prestige 45C*|c|90|8||75|20000|||center/prestige-45c
Prestige 55C*|c|91|8||55|20000|||center/prestige-55c
Prestige 25S*|s|88|8||||||rears-surrounds/prestige-25s
Studio 10*|b|86|8||62|22000|||passive/studio-10
Studio 20*|b|87|8||54|22000|||passive/studio-20
Studio CC-490*|c|87|8||65|20000|||center/studio-cc-490
Studio CC-590*|c|88|8||55|20000|||center/studio-cc-590
Studio CC-690*|c|90|8||47|20000|||center/studio-cc-690
Studio ADP-590*|s|85|8||85|20000|||rears-surrounds/studio-adp-590
Signature S1*|b|87|8||65|45000|||passive/signature-s1
Signature S2*|b|88|8||52|45000|||passive/signature-s2
Signature C1*|c|85|8||73|35000|||center/signature-c1
Signature C3*|c|88|8||46|35000|||center/signature-c3
Signature C5*|c|90|8||43|35000|||center/signature-c5
Mini Monitor*|b|87|8||75|22000|||passive/mini-monitor
Atom Monitor*|b|87|8||86|22000|||passive/atom-monitor
Center 1*|c|89|8||75|22000|||center/center-1
Center 3*|c|90|8||66|22000|||center/center-3
Inspiration*|b|89|8||54|45000|||passive/inspiration""".replace("Premier 100B v2", "Premier 120B v2"))
sub("Paradigm", "https://www.paradigm.com/en/{}", """
Defiance X10|29|240||||ported/defiance-x10
Defiance X12|20|230||||ported/defiance-x12
Defiance X15|18|240||||ported/defiance-x15
Defiance V8|34|200||||ported/defiance-v8
Defiance V10|29|200||||ported/defiance-v10
Defiance V12|23|200||||ported/defiance-v12
Prestige 1000SW*|22|255||||sealed/prestige-1000sw
Prestige 2000SW*|19|250||||sealed/prestige-2000sw
Seismic 110*|17|250||||sealed/seismic-110
Essentials Sub 10|23|200||||sealed/essentials-sub-10
Essentials Sub 12|19|200||||sealed/essentials-sub-12""")

spk("Triangle", "https://trianglehifi.com/products/{}", "condition not read", T0, """
Borea BR04|b|90|8|4.6|||||borea-br04
Borea BR05|b|90|8|4.7|||||borea-br05
Borea BR08|t|92|8|3|||||enceinte-colonne-hi-fi-borea-br08
Borea BR09|t|92|8|3.3|||||enceinte-colonne-borea-br09
Borea BR10|t|92|8|3|||||enceinte-colonne-hi-fi-borea-br10-paire
Borea BRC2|c|95|8||||||enceinte-centrale-borea-brc2
Borea BRS1|s|89|8|4.6|||||enceintes-surround-borea-brs1
Borea BRA1|h|89|8|4.5|||||borea-bra1-enceinte-deffets
Solstice 3|b|90|8|5.3|||||solstice-3
Solstice C3|c|92|8|4.5|||||solstice-c3
Solstice 8|t|91|8|3.6|||||solstice-8
Magellan Duetto 40th|b|88|8|4|||||magellan-duetto-40th
Magellan Cello 40th|t|90|8|3.4|||||magellan-cello-40th
Magellan Quatuor 40th|t|91|8|3.4|||||magellan-quatuor-40th
Magellan Voce 40th|c|91|8|3.6|||||magellan-voce-40th""")
sub("Triangle", "https://trianglehifi.com/products/{}", "Thetis 300|32|120||||caisson-de-grave-thetis-300\nThetis 340|25|120|340|||caisson-de-grave-thetis-340")
box("Triangle", "active", "https://trianglehifi.com/products/{}", "LN05A||||enceinte-colonne-sans-fil-bluetooth-ln05a\nBorea BR02 Connect||||enceintes-bibliotheque-bluetooth-borea-br02-connect\nBorea BR03 Connect||||enceintes-actives-bluetooth-borea-br03-connect\nCapella||||capella")

spk("Spendor", "https://spendoraudio.com/{}/", "condition not read", T0, """
A1.2|b|83|8|6.4|60|26000|25-100||a-line-loudspeakers
A2.2|t|83|8|6.4|46|26000|25-125||a-line-loudspeakers
A4.2|t|85|6.75|5.4|36|27000|25-150||a-line-loudspeakers
A7.2|t|85|6.75|5.4|33|27000|25-200||a-line-loudspeakers
AC1|c|84|8|6.6|55|25000|||a-line-loudspeakers
AC2|c|86|8|6.6|49|25000|||a-line-loudspeakers
D7.2|t|90|8|5|29|25000|25-200||d-line-loudspeakers
D9.2|t|90|8|4.6|27|25000|25-250||d-line-loudspeakers
DC1|c|88|8|4.1|42|25000|||d-line-loudspeakers
DS1|s|86|8|5.8|60|25000|||d-line-loudspeakers
Classic 4/5|b|84|8|6.6|55|25000|25-100||classic-loudspeakers
Classic 3/1|b|88|8|5.9|40|25000|25-150||classic-loudspeakers
Classic 2/3|b|88|8|6.8|35|25000|25-200||classic-loudspeakers
Classic 1/2|b|87|8|4|30|25000|||classic-loudspeakers
Classic 100|b|87|8|4.7|25|25000|||classic-loudspeakers
Classic 200|t|89|8|6|20|25000|25-300||classic-loudspeakers""")

spk("Harbeth", "https://harbeth.co.uk/{}/", V, T0, """
P3ESR XD2|b|83|6||||||p3esr-xd2-loudspeaker
Compact 7ES-3 XD2|b|86|6||||||c7es-3-xd2-loudspeaker
Monitor 30.3 XD2|b|85|6||||||m30-3-xd2-loudspeaker
Super HL5plus XD2|b|86|6||||||shl5plus-xd2-loudspeaker
Monitor 40.5 XD2|b|86|6||||||monitor-40-5-xd2-loudspeaker""")
box("Harbeth", "active", "https://harbeth.co.uk/{}/", "NLE-1||||nle-1")

spk("PMC", "", "1 W / 1 m, shop's figure", T0, """
Prodigy 1|b|87.5|6||||20-250|1248.99A
Prodigy 5|t|87.5|6||||20-250|1995A
twenty5.21i|b|86.5|8||46|||2574.99A
twenty5.22i|b|89|8||39||15-200|3875A
twenty5.23i|t|86.5|8||28|||4575A
twenty5.24i|t|89|8||27|||6575A
twenty5.26i|t|86|8||27||15-300|9975A
twenty5.Ci|c|90|6||45||25-200|2574.99A""", kind="shop")
sub("PMC", "", "twenty5 Sub|30||600||4494.99A", "shop")
box("PMC", "active", "", "twenty5.21i Active|||4374.99A\ntwenty5.22i Active|||5775A\ntwenty5.23i Active|||6575A\ntwenty5.24i Active|||8775A", "shop")

spk("ProAc", "", NC, T0, """
Response D2R|b|88.5|8||||30-150|3849A
Response D20R|t|88.5|8||28||20-180|4100A
Response D30R|t|89|8||20|||6750A
Response D48R|t|90|4||20|||8634.99A
Response DB3|b|88.5|8||38|||2249A
Response DB1|b|87.5|8||35||20-100|2945A
Response DT8|t|90|4||38|||3185A
Tablette 10 Signature|b|86|10||||5-50|2148.99A
Studio SM100|b|88|8||||30-150|2664.99A
K1|b|90|8||28|||7815A
K3|t|89|4||25||10-250|12980A
K6|t|90|4||25|||17640A
K6 Signature|t|||||||23855A
K10|t|91.5|4||20|||43479.99A
Centre Voice|c|88|4|||||1335A""", kind="shop")

spk("Klipsch", "", "2.83 V / 1 m, condition not stated further", T0, """
R-40M|b|90|||68|||228A
R-60M|b|||||||389A
RP-500M II|b|92|||50|25000||419A
RP-600M II|b|94.5|||44|25000||489.99A
RP-5000F II|t|95|||40|||1038.99A
RP-6000F II|t|96|||38|||1185A
RP-8000F II|t|98|||35|||1349A
RP-8060FA II|t|98|||35|||2249A
RP-504C II|c|96|||50|||599A
RP-404C II|c|94|||87|||438.99A
RP-500C II|c|94|||56|||399A
RP-502S II|s|94|||62|||678.99A
RP-500SA II|h|||||||519.99A
R-40SA|h|||||||299A
RF-7 III|t||||32|24000||3819A
RC-64 III|c|99|||57|24000||1479A
Forte IV|t|99||||||6095A
Heresy IV|t|||||||4695A
La Scala AL6|t|||||||15498.99A
Klipschorn AK7|t|||||||21999A
Jubilee|t|||||||44999A""", z0="8", kind="shop")
spk("Klipsch", "", "2.83 V / 1 m, maker's in-room figure", T0, """
R-800F|t|96|||38|||954.99A
R-605FA|t|96|||38|||1218.99A
R-50C|c|96|||90|||228.99A
R-30C|c|90|||78|||318.99A""", z0="8", kind="shop")
sub("Klipsch", "", "R-8SW|||||249A\nR-121SW|28||||393.99A\nSUB-100|26||||299A\nRP-1000SW|19||||564.99A\nRP-1200SW|19||||629A\nRP-1600SW|||||1349A", "shop")
box("Klipsch", "active", "", "R-40PM|||414.99A||60\nR-50PM|||449A||55\nThe Fives II|||1188.99A||50\nThe Sevens II|||1799A||39\nThe Nines II|||2249A||31\nProMedia Lumina 2.1|||369A||||each", "shop")
box("Klipsch", "soundbar", "", "Flexus Core 100|||288.99A\nFlexus Core 300|||999A", "shop")

spk("Q Acoustics", "", NC, T0, """
3010c|b||||||15-80|179A
3020c|b||||||25-90|219A
3030c|b||||||25-90|288.99A
3040c|t||||43||25-120|539A
3050c|t||||||25-150|648.99A
3090c|c||||||25-120|168.99A
5010|b||||||15-90|348.99A
5020|b||||||25-100|399A
5040|t||||||25-150|699A
5050|t||||||25-175|999A
5090|c||||||25-150|329A
Concept 30|b||||54||25-100|699A
Concept 50|t||||54||25-100|1499A
Concept 90|c||||67||25-150|498.99A
Concept 300|b|84||4.7|55|||2499A
Concept 500|t||||41||25-100|3498.99A""", z0="6", kind="shop")
sub("Q Acoustics", "", "3060S|35||||339A\nQSUB80|||||359A\nQSUB100|||||449A\nQSUB120|||||539A", "shop")
box("Q Acoustics", "active", "", "M20|||299A\nM40|||449A\nActive 200|||1199A||46", "shop")

spk("Magnat", "https://magnat.com/{}/", "condition not read", T0, """
Monitor S30|b|90|4-8||34|38000|||monitor-s30
Monitor S70|t|91|||19|38000|||monitor-s70
Monitor S14 C|c|90|||||||monitor-s14-c
Monitor S80 ATM|t|90|4||26|38000|||monitor-s80-atm
Signature 607|t|92|||24|41000|||signature-607
Signature 809|t|92|||32|41000|||signature-809
Signature 999|t|93|||31|42000|||signature-999
Signature Center Pro II|c|91|4||||||signature-center-pro-ii
Signature Edelstein|b|90|||45|38000|||signature-edelstein
Cinema Ultra LCR 100-THX|b|93|||||||magnat-cinema-ultra-lcr-100-thx
Cinema Ultra AEH 400-ATM|h|89|6||||||magnat-cinema-ultra-aeh-400-atm
ATM 202|h|88|6||||||atm-202""")
sub("Magnat", "https://magnat.com/{}/", "Cinema Ultra Sub 300-THX|18|200||||magnat-cinema-ultra-sub-300-thx\nOmega CS 12|18|200||||omega-cs-12")

spk("Acoustic Energy", "https://www.acoustic-energy.co.uk/products/{}/", "condition not read", "±6 dB", """
AE1 40th Anniversary|b|87|6||50||||ae1-anniversary
AE2 40th Anniversary|b|88|6||35||||ae2-anniversary
AE300 mk2|b|86|6||42|29000|||acoustic-energy-300-series
AE309 mk2|t|89|6||33|29000|||acoustic-energy-300-series
AE320 mk2|t|||||||| acoustic-energy-300-series
AE307 mk2|c|||||||| acoustic-energy-300-series
AE500 mk2|b|87|8||45|26000|||500-series
AE509 mk2|t|89|8||32|28000|||500-series
AE520 mk2|t|||||||| 500-series
AE507 mk2|c|||||||| 500-series
AE100|b|||||||279P
AE105|o|||||||224P
AE109|t|89|||41|||599P
AE120|t|89|||39|||799P""".replace("| ac", "|ac").replace("| 5", "|5"))
box("Acoustic Energy", "active", "https://www.acoustic-energy.co.uk/products/{}/", "AE Active||||ae-active")

spk("Jamo", "https://www.jamo.com/products/{}", V, "±3 dB", """
Concert Element 50|b|89.5|4||45|22000|||concert-element-50
Concert Element 70|t|92|4||42|22000|||concert-element-70
Concert Element 90|t|90|4||||||concert-element-90
Concert Legacy 8|b|87|4||34|21000|||concert-legacy-8
Concert Legacy 9|t|92|4||33|21000|||concert-legacy-9
Concert Legacy 11|t||4||32||||concert-legacy-11
C 603 MKII|b|86|6||55|20000|||c603-mkii-bookshelf-speaker
C 605 MKII|t|89|6||45|20000|||c605-mkii-floor-standing-speaker
C 607 MKII|t|89|6||||||c607-mkii-floor-standing-speaker
C 60 CEN MKII|c|88|6||55|20000|||c60-cen-mkii-centre-speaker
D 590|t||4||||||d590-floor-standing-speaker""")
sub("Jamo", "https://www.jamo.com/products/{}", "Concert Element SW10||||||concert-element-sw10\nSUB 210||||||sub-210\nJ 10 SUB||||||j10-sub")
box("Jamo", "active", "https://www.jamo.com/products/{}", "C 705 PA MKII||||c705pa-mkii-active-bookshelf-speaker\nC 707 PA||||c707pa-active-bookshelf-speaker")

spk("Mission", "", NC, T0, """
LX-1 MKII|b||||||20-80|179A
LX-2 MKII|b||||||20-100|219A
LX-3 MKII|t||||||20-120|249A
LX-4 MKII|t||||||30-120|329A
LX-5 MKII|t||||||30-150|449A
LX-6 MKII|t||||||30-200|549A
LX-3D MKII|s|||||||249A
LX-C1 MKII|c|||||||149A
LX-C2 MKII|c|||||||228.99A
QX-C MKII|c||4|||||239A
700|b||||45||25-150|1299A
750|b||6|||||699A
770|b||||||25-200|3299A""", z0="8", kind="shop")
sub("Mission", "", "LX-10|40|120|||389A", "shop")
box("Mission", "active", "", "LX Connect|||899A", "shop")
spk("Quad", "", NC, T0, """
S-1|b|||||||399A
S-2|b|||||||498.99A
Elegan 1|b||||||30-150|749A
Elegan 2|t||||||30-200|1499A
Revela 1|b||6||54||30-120|1794.99A
Revela 2|t||6||40||20-200|3495A
ESL 2812X|t||||37|||10998.99A
ESL 2912X|t||||32|||12999A""", kind="shop")
spk("Castle", "", NC, T0, "Windsor Duke|b||8||||30-150|4499A", kind="shop")
spk("Leak", "", NC, T0, "Sandwich 100|b|86|6||||25-100|498.99A\nSandwich 150|b||6||||25-150|999A\nSandwich 250|b||6||||25-250|1995A", kind="shop")
spk("HECO", "", NC, T0, "Direkt Premium|t||4-8||25||20-320|2598.99A", kind="shop")
spk("ATC", "", NC, T0, """
SCM7|b|84|8||60|||1095A
SCM11|b|85|8||56|||1650A
SCM19|b|85|8||54|||2595A
SCM20SL|b||||60|||3990A
SCM50SL|t|85|8||70|||11949.99A
SCM100SL|t|88|8||65|||16100A
SCM150SL|t|91|8||60|||21249.99A
C1C|c|86|8||57|||875A
C3C|c|88|8||54|||1275A
HTS7|o|84|8||||
HTS11|o|85|8||||
HTS40|o|85|8||||""".replace("\nHTS7|o|84|8||||\nHTS11|o|85|8||||\nHTS40|o|85|8||||", ""), kind="shop")
sub("ATC", "", "C1 Mk2|||||1925A\nC6|18||||9099.99A", "shop")
box("ATC", "active", "", "SCM19A|||4800A||54\nSCM40A|||8499.99A||48\nSCM20ASL Tower|||7494.99A||80\nSCM50ASL Tower|||17600A||70\nSCM100ASL Tower|||22100A||65", "shop")
spk("Elipson", "", NC, T0, """
Heritage XLS11|b|90|6||45|||1494.99A
Heritage XLS15|t||6|||||1995A
Legacy 3210|b||6||42|||2495A
Legacy 3220|t|89|6||35|||4494.99A
Legacy 3230|t|91|4||25|||7494.99A
BS50 Tribute|b|92|||40|||4494.99A
Planet M|s|88|8|||||""".replace("\nPlanet M|s|88|8|||||", ""), kind="shop")
sub("Elipson", "", "Planet Sub|30||200||399A", "shop")
spk("Arendal Sound", "https://arendalsound.com/product/{}/", V, T0, """
1961 Bookshelf|b|84|4||60|20000|||1961-bookshelf
1961 Monitor|b|87|4||70|20000|||1961-monitor
1961 Tower|t|87|4||39|20000|||1961-tower
1961 Center|c|87|4||70|20000|||1961-center
1961 Surround|s|84|4||75|20000|||1961-surround
1961 Height|h|84|4||75|20000|||1961-height
1528 Bookshelf 8|b|||||||| 1528-bookshelf-8
1528 Monitor 8|b|||||||| 1528-monitor-8
1528 Tower 8|t|||||||| 1528-tower-8
1528 Center 8|c|||||||| 1528-center-8
1610 Bookshelf 8|b|||||||| 1610-bookshelf-8
1610 Tower 8|t|||||||| 1610-tower-8
1610 Center 8|c|||||||| 1610-center-8
1723 Bookshelf S THX|b|||||||| 1723-bookshelf-s-thx
1723 Monitor S THX|b|||||||| 1723-monitor-s-thx
1723 Monitor THX|b|||||||| 1723-monitor-thx
1723 Tower S THX|t|||||||| 1723-tower-s-thx
1723 Tower THX|t|||||||| 1723-tower-thx
1723 Center THX|c|||||||| 1723-center-thx
1723 Center S THX|c|||||||| 1723-center-s-thx""".replace("| 1", "|1"))
sub("Arendal Sound", "https://arendalsound.com/product/{}/", "1961 Subwoofer 1S||||||1961-subwoofer-1s\n1961 Subwoofer 1V||||||1961-subwoofer-1v\n1723 Subwoofer 1S||||||1723-subwoofer-1s\n1723 Subwoofer 2S||||||1723-subwoofer-2s\n1723 Subwoofer 1V||||||1723-subwoofer-1v\n1723 Subwoofer 2V||||||1723-subwoofer-2v")
spk("XTZ", "https://xtzsound.eu/en/product-type/xtz/bookshelf-surround-speakers/cat/04tjt4y", V, T0, """
99.36 FLR V2|t|87|4-8
Spirit 11|t|87|4-8
99.25 LCR V2|b|88|4-8
Cinema M6|b|89|4-8
Cinema S2 Atmos|h|86|8
Cinema S5 Dipole|s|87|4-8
Spirit 2|b|86|4-8
Spirit 4|b|86|4-8
Spirit 6 LCR|c|86|4-8
Spirit 8 LCR|c|86|4-8""")
sub("XTZ", "https://xtzsound.eu/en/product-type/xtz/subwoofers/cat/xvt-trv", "Cinema Sub 1x12 EDGE|30|120|700\nCinema Sub 2x12 EDGE|30|120\nCinema Sub 3x12|16|160|500\nSpirit Sub 12|25|160\nSub 10.17 EDGE|30|120|700\nSub 12.17 EDGE|30|120|700\nSub 8.17|40|160|200")
amp("XTZ", "https://xtzsound.eu/en/product-type/xtz/amplifier/cat/znt6tyx", "maker's rated output, both figures as printed", "EDGE A2-300||300|||||pw ch2\nEDGE A2-400||420|||||pw ch2")
spk("HSU Research", "https://hsuresearch.com/products/{}", "maker's figure, impedance not stated", "±2 dB", "CCB-8|b|94|8||50|20000|||ccb-8-speaker\nMFL-6|b||8||60|20000|||mfl-6-speaker")
sub("HSU Research", "https://hsuresearch.com/products/{}", "VTF-TN1|||600|ls||vtf-tn1\nVTF-2 MK5|||350|ls||vtf-2-mk5-subwoofer\nULS-15 MK2|||600|ls||uls-15-mk2-subwoofer\nVTF-3 MK5 HP|||600|ls||vtf-3-mk5-hp-subwoofer\nD15-SC|||1200|ls||d15-sc".replace("|350|", "||"))
for n, p in (("VTF-TN1", 1249), ("VTF-2 MK5", 729), ("ULS-15 MK2", 949), ("VTF-3 MK5 HP", 1049), ("D15-SC", 1449)):
    usd(f"HSU Research {n}", p)
for n in ("VTF-TN1", "ULS-15 MK2", "VTF-3 MK5 HP"):
    ITEMS[sid(f"HSU Research {n}")]["f"].pop("rms")          # the page text was cut after "2000 W short term, 6..": the exact figure was not read
sub("Rythmik Audio", "https://www.rythmikaudio.com/{}.html", "LV12M|||300|||LV12M\nL12|||300|||L12\nFVX12|||400|||FVX12\nF12|||400|s||F12\nF12-400|||400|||F12-400\nE15|||600|||E15\nFVX15||||||FVX15\nFV15HP||||s||FV15HP\nF18||||||F18")
for n, p in (("LV12M", 923), ("L12", 791), ("FVX12", 1459), ("F12", 1439), ("F12-400", 1127), ("E15", 1635)):
    usd(f"Rythmik Audio {n}", p)
sub("REL", "", "T/5x|||||699P\nT/7x|||||999P\nT/9x|||||1399P\nTzero MKIII|||||449P\nHT/1003 MKII|||||699P\nHT/1205 MKII|||||899P\nHT/1510 Predator|||||1799P\nClassic 98|||||1299P\nClassic 99|||||1799P\nNo. 32|||||4999P", "shop")
sub("Velodyne", "", "Impact X 10|||||899P\nImpact X 12|||||999P\nImpact X 15|||||1599P\nMicroVee X|||||1399P\nMiniVee X|||||1399P\nDeep Blue 8|||||899P\nDeep Blue 10|||||1099P\nDeep Blue 12|||||1349P\nDeep Blue 15|||||1649P\nDeep Waves 10|||||1699P\nDeep Waves 12|||||1899P\nVI-Q 10|||||1799P\nVI-Q 12|||||1999P\nVI-Q 15|||||2499P\nDigital Drive Plus 10|||||4999P\nDigital Drive Plus 12|||||5499P\nDigital Drive Plus 15|||||6599P\nDigital Drive Plus 18|||||8249P", "shop")
NG = "https://www.newegg.com/monoprice-114566-amplifiers-receivers/p/0MJ-00AR-00010"
SV = "https://www.soundandvision.com/content/monoprice-unveil-thx-subwoofers-cedia"
sub("Monolith by Monoprice", SV, "THX 10|||500\nTHX 12|||500\nTHX 15|||1000", "press")

# ---------------------------------------------------------------- amplifiers
HG = "https://www.hegel.com/en/products/{}"
amp("Hegel", HG, "1 kHz, 1% THD", """
H95|60||locun|r||integrated/h95
H150|75||lp|||integrated/h150
H190V|150||xlpocun|||integrated/h190v
H200|||||| integrated/h200
H400|250||xl|||integrated/h400
H600|303||xl|r||integrated/h600
H80*|75|125||||discontinued/h80
H90*||||||discontinued/h90
Rost*|75||xlcoun|||discontinued/rost
H100*|120|220||||discontinued/h100
H120*|75||xlocun|||discontinued/h120
H160*|150|250||||discontinued/h160
H190*|150||xlocun|||discontinued/h190
H200 (2005)*|200|350||||discontinued/h200
H300*|250|430||||discontinued/h300
H360*|250|420||||discontinued/h360
H390*|250||xlocun|||discontinued/h390
H590*|301||xlocun|||discontinued/h590
H20|200|||||power/h20|pw ch2
H30A||||||power/h30a|pw
H4SE*|300|||||discontinued/h4se|pw
C53|150|300||||custom/c53|pw ch3
C54|150|300||||custom/c54|pw ch4
C55|150|300||||custom/c55|pw ch5
P20||||||pre/p20|pre
P30A||||||pre/p30a|pre""".replace("| i", "|i"))
for n in ("h95", "h190v", "h400", "h120", "h190", "h390", "h590"):
    ITEMS["hegel-" + n]["f"]["minload"] = {"v": 2, "u": "ohm"}
box("Hegel", "dac", HG, "D50|c|lx||dac/d50\nHD12*||||discontinued/hd12\nHD25*||||discontinued/hd25\nHD30*||||discontinued/hd30")
box("Hegel", "phono", HG, "V10|pm|l||phono/v10")

AR = "https://www.arcam.co.uk/our-products.htm"
amp("Arcam", "", SHC, """
Radia A5|50||cobpl|h|749A
Radia A15|80||cobpl|h|1199A
Radia A25|100||coubpl|h|1698.99A
Radia SA35|120||eacoubnlpm||2999P
Radia SA45|180||eacoubnlpmx|s|4499P""".replace("|50||cobpl|h|", "|||||").replace("|80||cobpl|h|", "|||||").replace("|100||coubpl|h|", "|||||"), "shop")
amp("Arcam", AR, AMPC, """
A50 Signature
SA10*
SA20*
SA30*
FMJ A18*
FMJ A28*
FMJ A38*
Diva A65 Plus*
Diva A75 Plus*
Diva A85*|85|130
Diva A70*||100
Diva A80*
Diva A90*
PA240|||||||pw ch2
PA410|50|70|||||pw ch4
PA720|||||||pw ch7
P38*|||||||pw ch2""")
avr("Arcam", AR, "2 channels driven, 20 Hz-20 kHz", """
AVA15||85
AVA25||120
AVA35||145
AVP45|0
AVR5*
AVR10*
AVR11
AVR20*
AVR21
AVR30*
AVR31|||||e
AVR600*
AVR250*
AVR280*
AVR300*
AVR350*
AV40*|0
AV41|0|||||2994.99A""")
box("Arcam", "streamer", "", "Radia ST5|n|loc|588.99A\nRadia ST25|coun|l|1499A", "shop")
box("Arcam", "streamer", AR, "ST60*|n|")
spk("Arcam", "", NC, T0, "Radia R15|b||||||||\nx|b".split("\n")[0].replace("||||||||", "||||||") + "|1289P\nRadia R25|t|||||||1969P\nRadia R35|t|||||||3999P\nRadia R45|t|||||||5999P\nRadia R35C|c|||||||1699P".replace("|||||||", "|||||||"), kind="shop") if False else None
spk("Arcam", "", NC, T0, "Radia R15|b|||||||1289P\nRadia R25|t|||||||1969P\nRadia R35|t|||||||3999P\nRadia R45|t|||||||5999P\nRadia R35C|c|||||||1699P", kind="shop")

RG = "https://www.rega.co.uk/products/{}"
amp("Rega", RG, AMPC, """
io|30||lp|||Io
Brio MK7|50|72|lp|||brio-mk7
Elex MK4|72||lp|||elex-mk4|w6=90
Elicit MK5|105||lp|rs||elicit-mk5|w6=127
Aethos|156||lM|r||aethos
Osiris|162|250|lx|||osiris
Solis|168|305||||solis-power-amplifier|pw ch2
Mercury||||||mercury-pre-amplifier|pre""".replace("|rs|", "|r|"))
spk("Rega", RG, "condition not read", T0, "Kyte|b|89|6||||||kyte\nAya|t|89.5|6||||||aya-loudspeakers")
box("Rega", "phono", RG, "Fono Mini A2D|p|lu||fono-mini-a2d\nFono MM MK5|p|l||fono-mm-mk5\nFono MC MK4|m|l||fono-mc-mk4\nAos MM|p|l||aos-mm\nAos MC|m|l||aos-mc\nAura MC|m|l||aura-mc")
box("Rega", "turntable", RG, "Planar 1||m||planar-1\nPlanar 1 Plus||l||planar-1-plus\nPlanar 2||m||planar-2\nPlanar 3||m||planar-3\nPlanar 6||m||planar-6\nPlanar 8||m||planar-8\nPlanar 10||m||planar-10")

LX = "https://luxman.com/product/{}/"
amp("Luxman", LX, AMPC, """
L-509Z|120|220|lp||10995A|l-509z
L-507Z|110|220|lp||7995A|l-507z
L-505Z|100|150|lp||5495A|l-505z
L-509X*|120|220|lp|||l-509x
L-590AXII*|30||lp|||l-590axii
L-507uXII*|110|210|lp|||l-507uxii
L-550AXII*|20||lp|||l-550axii
L-505uXII*|100|150|lp|||l-505uxii
L-595A SE*|30||lp|||l-595ase
L-100 Centennial|20||lp|||l-100-centennial
SQ-N150|||lp|||sq-n150|w6=10
LX-380|20||lp|||lx-380
M-10X|150||||15995A|m-10x|pw ch2
B-100 Centennial|125|250||||b-100-centennial|pw
M-900u*|150|300||||m-900u|pw ch2
M-700u*|120|210||||m-700u|pw ch2
M-200|25|35||||m-200|pw ch2
MQ-88uC|25||||5000A|mq-88uc|pw ch2
MQ-300|8|||||mq-300|pw ch2
C-10X||||||c-10x|pre
C-900u*||||||c-900u|pre
C-700u*||||||c-700u|pre
CL-1000||||||cl-1000|pre""")
box("Luxman", "dac", LX, "DA-07X|||5795A|da-07x\nDA-06*||||da-06\nDA-250*||||da-250\nDA-150*||||da-150")
box("Luxman", "streamer", LX, "NT-07|an||6495A|nt-07")
box("Luxman", "phono", LX, "E-07|pm|l|5495A|e-07\nE-250|pm|l|1995A|e-250")
box("Luxman", "turntable", LX, "PD-191A||m|10995A|pd-191a\nPD-151 MARK II||m|5495A|pd-151-mark-ii\nPD-171A*||m||pd-171a")

AC = "https://www.accuphase.com/model/{}.html"
amp("Accuphase", AC, AMPC, """
E-800S|50|100||||e-800s
E-800*|50|100||||e-800
E-700|35|70||||e-700
E-6000|260|350||||e-6000
E-4000|180|||||e-4000
E-3000|100|||||e-3000
P-7500|300|||||p-7500|pw ch2
P-4600|150|||||p-4600|pw ch2
A-300|125|250||||a-300|pw
A-80|65|||||a-80|pw ch2
A-48S|50|||||a-48s|pw ch2""")

MC = "https://www.mcintoshlabs.com/products/{}"
amp("McIntosh", MC, AMPC, """
MA252|100|160|lp|s|5890P|integrated-amplifiers/MA252
MA352|200|320|lp|s|9990P|integrated-amplifiers/MA352
MA5300*|100||||4999P
MA7200|200|200|alpmouM|s|9190P|integrated-amplifiers/MA7200
MA8950|200|200|alpmouM|s|12490P|integrated-amplifiers/MA8950
MA9500|300|300|alpmouM|s|16590P|integrated-amplifiers/MA9500
MA12000|350|350|alpmouM|s|20790P|integrated-amplifiers/MA12000
MA2375|75|75|lpmM|s|16900P|integrated-amplifiers/MA2375
MSA5500|100|160|alpounM|s|6999P|integrated-amplifiers/MSA5500
MC462|450||||13495P|amplifiers/MC462|pw ch2
MC312|300||||11990P|amplifiers/MC312|pw ch2
MC152|150||||7990P|amplifiers/MC152|pw ch2
MC275|75||||8990P|amplifiers/MC275B|pw ch2
MC611|600||||12490P|amplifiers/MC611|pw
MC830|300||||4250P||pw
MC1502|150||||16990P||pw ch2
MC255|||||7999P||pw ch5
MC303|300|||||amplifiers/MC303|pw ch3
MI502|500||||6490P|amplifiers/MI502|pw ch2
MI254|250|||||amplifiers/MI254|pw ch4
MI128|120|||||amplifiers/MI128|pw ch8
C8|||||5690P||pre
C49|||||7190P||pre
C55|||||11790P||pre
C2800|||||12490P||pre
C12000|||||22580P||pre""".replace("alpounM", "alpouM"))
avr("McIntosh", MC, AMPC, "MX124|0||||||home-theater-processors/MX124\nMX200|0||||||home-theater-processors/MX200\nMX123|0|||||6000P\nMHT300||120||||12490P")
box("McIntosh", "streamer", MC, "DS200|||5890P|music-streamers/DS200\nMB25||||music-streamers/MB25")
box("McIntosh", "turntable", MC, "MT2|||4499P\nMT5|||10990P|turntables/MT5\nMT10|||17990P|turntables/MT10")
box("McIntosh", "phono", "", "MP100|pm||2499P", "shop")
spk("McIntosh", MC, "", "", "ML1|b||||||||speakers/ML1")
sub("McIntosh", MC, "PS1K||||||subwoofers/PS1K\nPS2K||||||subwoofers/PS2K")

amp("Musical Fidelity", "", SHC, """
M3si|85||lupm||1098.99A
M5si|150||lup|r|1848.99A
M6 500i|500||lpx||3999A
M8xi|550||oculx|rh|4995A
A1|25||lpm|r|1395A
B1xi|60|100|lbpm||699A
Nu-Vista 600.2|160||lx||7998.99A
Nu-Vista 800.2|330||lx|r|10998.99A
M6s PRX|230||Mx||2499A||pw ch2
M8s-500s|||||3999A||pw ch2
M8s-700m|||||3599A||pw
M6x 250.5|||||2649A||pw ch5
M6x 250.7|||||3099A||pw ch7
M6x 250.11|||||3498.99A||pw ch11""", "shop")
box("Musical Fidelity", "dac", "", "M3x DAC|ocu|lx|1349A\nM6x DAC|ocu|lxh|2099A\nM8x DAC|||3599A", "shop")
box("Musical Fidelity", "streamer", "", "MX-Stream|n|u|798.99A", "shop")
box("Musical Fidelity", "phono", "", "M3x Vinyl|pm|l|1236A\nM6x Vinyl|pm|lx|1749A", "shop")
box("Musical Fidelity", "turntable", "", "M6xTT|||4799A\nM8xTT|||8249A", "shop")
spk("Musical Fidelity", "", NC, T0, "LS3/5A|b|||||||2094.99A", kind="shop")

amp("Naim", "", SHC, """
Uniti Atom HDMI|40||acoubnl|rh|2299P
Uniti Star Lite|70||||3199P
Uniti Nova|80||||4399P
Uniti Nova PE|150||||6499P
NAP 250 (2023)|100||||5699P||pw ch2
NAP 350|175||||5999P||pw
NAP 500 DR|140||||26999P||pw ch2
NSC 222|||nl||5699P||pre
NAC 332|||||7900P||pre
NAC 552|||||26999P||pre""".replace("|acoubnl|", "|acoubnl|").replace("|nl||", "|||"), "shop")
box("Naim", "streamer", "", "NSS 333|||7899P\nND 555|||18499P\nUniti Atom Headphone Edition|||2299P", "shop")
box("Naim", "phono", "", "NVC TT|||1999P", "shop")
box("Naim", "active", "", "Mu-so 2nd Generation|||899P||||each", "shop")
amp("Roksan", "", SHC, "Caspian 4G Integrated|105||||2999P\nCaspian 4G Streaming Amplifier|105||||3999P\nCaspian 4G Power Amplifier|105||||2999P||pw ch2\nCaspian 4G Streaming Preamplifier|||||3499P||pre", "shop")
amp("Primare", "", SHC, "I15|60|100|l|r|1199A\nI15 Prisma|||||1149A\nI25|100||oubnl|r|2495A\nI35|||oubnlx||3449A\nA35.2|||||2895A||pw ch2\nA35.8|||||4488.99A||pw ch8", "shop")
avr("Primare", "", SHC, "SPA25||90||Dirac Live|eocubnl|4098.99A\nSP25|0||||eocubnl|3399A".replace("|Dirac Live|", "||"), "shop")
box("Primare", "streamer", "", "NP5 Prisma|||468.99A\nSC15 Prisma|||1248.99A", "shop")
box("Primare", "phono", "", "R15|||888.99A\nR35|||1469A", "shop")
amp("Cyrus", "", SHC, "40 AMP|||eocunlp|h|3389A\n40 PPA|||||1995A", "shop")
box("Cyrus", "streamer", "", "40 ST|||2645A", "shop")
box("Cyrus", "turntable", "", "TTP|||3195A", "shop")
amp("Creek", "", SHC, "Voyage i20|120|240|oublpx|rh|4494.99A\n4040A|55|110|ocublpx|h|798.99A", "shop")
amp("Quad", "", SHC, "303|||||1194.99A||pw ch2\n33|||||1194.99A||pre\nArtera Solus Play|||||1599A\nArtera Stereo|||||1488.99A||pw ch2", "shop")
amp("Lyngdorf", "", SHC, "TDAI-1120||120|eoubnlp|s|2199P\nTDAI-2210||210|||3799P\nTDAI-3400||400|||5299P", "shop")
amp("ATC", "", SHC, "SIA2-100|||||2600A\nSIA2-150 MKII|||||3875A\nP1|||||2700A||pw ch2\nP2|||||3600A||pw ch2\nCA2 MKII|||||2150A||pre\nSCA2|||||7775A||pre", "shop")
amp("Linn", "", SHC, "Majik 2100|||||2090A||pw ch2\nMajik 3100|||||2610A||pw ch3\nMajik 4100|||||2940A||pw ch4\nAkurate 2200|||||4430A||pw ch2\nKlimax Solo|||||10800A||pw\nKlimax Twin|||||9390A||pw ch2", "shop")
box("Linn", "streamer", "", "Akurate DS|||7524.99A\nSelekt DSM|||9950A", "shop")
box("Linn", "turntable", "", "Majik LP12||m|3699.99A\nKlimax LP12|||32199.99A", "shop")
spk("Linn", "", NC, T0, "Majik 112|c|||||||1194.99A", kind="shop")
box("Linn", "active", "", "520|||7700A\n530|||11589.99A", "shop")
amp("Mission", "", SHC, "778X|||||549A", "shop")
amp("Devialet", "", SHC, "Expert 140 Pro|||||4490A\nExpert 210 Pro|||||8900A", "shop")
box("Devialet", "soundbar", "", "Dione|||1899.99A", "shop")
box("Devialet", "active", "", "Mania|||789.99A||||each", "shop")
amp("Elipson", "", SHC, "Connect 250|||||224A\nA2700|||||1895A||pw ch2\nP1|||||1897.99A||pre", "shop")
amp("Technics", "", SHC, "SU-G700M2|70|140|ocunpml|rh|1949P\nSU-GX70|40||aocubnpl|rh|999P\nSU-R1000|150||ocupmlx|rh|7199A", "shop")
amp("WiiM", "", SHC, "Amp|60||aoubnl|s|348.99A\nAmp Pro|60|120|eaoubnl|s|399A\nAmp Ultra|100|200|aoubnl|s|549A\nVibelink Amp|100|200|ocl||269A", "shop")
box("WiiM", "streamer", "", "Pro|ocbnl|loc|168.99A\nPro Plus|ocbnl|loc|243.97A\nUltra|eaoubnlp|locsh|369A".replace("Pro|ocbnl|loc|168", "Pro|onbl|loc|168"), "shop")
sub("WiiM", "", "Sub Pro|||||449A", "shop")
box("WiiM", "active", "", "Sound|||249A||||each\nSound Lite|||189A||||each", "shop")
amp("Emotiva", "", SHC, """
BasX TA1|60|100|ocubnlpm|sh|669A
BasX A2|160|250|Mx||678.99A||pw ch2
BasX A2L|||M||369A||pw ch2
BasX A3|140|200|Mx||749A||pw ch3
BasX A4|||M||629A||pw ch4
BasX A5|95||M||689A||pw ch5
BasX A6|||M||749A||pw ch6
BasX A7 Plus|90|125|Mx||849A||pw ch7
BasX A11|||M||1698.99A||pw ch11
XPA-DR2|||Mx||2249A||pw ch2
XPA-DR3|||Mx||2688.99A||pw ch3
XPA-9 Gen3|||Mx||2739A||pw ch9
XPA-11 Gen3|||Mx||2739A||pw ch11
BasX PT1|||||498.99A||pre
BasX PT2|||||798.99A||pre""", "shop")
avr("Emotiva", "", SHC, "BasX MR1|||||eaocubl|1794.99A\nBasX MR1L|9|140|||e|1794.99A\nXMC-2|0||16||ocux|4398.99A\nRMC-1|0||16||ocuxp|5298.99A", "shop")
box("Emotiva", "dac", "", "XDA-3|||798.99A", "shop")
amp("Schiit Audio", "https://www.schiit.com/products", "maker's product list, load not stated", """
Gjallarhorn F|||M||||pw ch2
Aegir 2F|||M||||pw ch2
Vidar 2F|||M||||pw ch2
Tyr F|||M||||pw
Wotan|||Mx||||pw ch2
Saga 2|||||||pre
Kara F|||||||pre
Freya 2|||||||pre""")
box("Schiit Audio", "dac", "https://www.schiit.com/products", "Modi 5|u|l\nMimir|u|l\nBifrost 3|u|l\nGungnir 2|u|l\nYggdrasil Plus|u|l\nMagni 6|l|h\nJotunheim 3|l|h\nAsgard X|l|h\nVali 3|l|h\nLyr 5|l|h\nMidgard|l|h\nVestri|u|h\nGunnr|u|h")
box("Schiit Audio", "phono", "https://www.schiit.com/products", "Mani 3|pm|l\nSkoll F|pm|l\nHati|pm|l")
for n, p in {"Gjallarhorn F": 299, "Aegir 2F": 799, "Vidar 2F": 799, "Tyr F": 1699, "Wotan": 1999, "Saga 2": 279, "Kara F": 799, "Freya 2": 999, "Modi 5": 149, "Mimir": 299, "Bifrost 3": 699, "Gungnir 2": 1599, "Yggdrasil Plus": 2299, "Magni 6": 99, "Jotunheim 3": 499, "Asgard X": 399, "Vali 3": 149, "Lyr 5": 799, "Midgard": 219, "Vestri": 99, "Gunnr": 229, "Mani 3": 149, "Skoll F": 399, "Hati": 999}.items():
    usd("Schiit Audio " + n, p)
OA = "https://outlawaudio.com/shop/{}"
amp("Outlaw Audio", OA, "RMS, all channels driven", """
Model 2220|200|300|M||||pw
Model 5000X|120|180|Mx||||pw ch5
Model 7000X|130|200|M||||pw ch7
Model 7500|200|300|M||||pw ch5
Model 7700|200|300|M||||pw ch7""".replace("|M||||pw\n", "|M|||power_amplifiers/45-model-2220.html|pw\n").replace("|Mx||||pw ch5", "|M|||products/50-model-5000x-5-channel-amplifier.html|pw ch5").replace("130|200|M||||", "130|200|M|||power_amplifiers/25-model-7000x-7-channel-amplifier.html|").replace("200|300|M||||", "200|300|M|||11-power_amplifiers|"))
amp("Outlaw Audio", OA, AMPC, "RR2160 MKII||||||16-stereo-receivers")
for n, p in (("Model 2220", 449), ("Model 5000X", 849), ("Model 7000X", 1099), ("Model 7500", 1799), ("RR2160 MKII", 1199)):
    usd("Outlaw Audio " + n, p)
amp("Buckeye Amps", "https://www.buckeyeamp.com/shop/amplifiers", AMPC, "\n".join(f"{m}|||Mx||||pw ch{c}" for m, c in (("Purifi 1ET9040BA Monoblock", 1), ("Purifi 1ET6525SA Monoblock", 1), ("Purifi 1ET6525SA 2-Channel", 2), ("Purifi 1ET6525SA 3-Channel", 3), ("Hypex NCx500 Monoblock", 1), ("Hypex NCx500 2-Channel", 2), ("Hypex NCx500 3-Channel", 3), ("Hypex NC502MP 2-Channel", 2), ("Hypex NC502MP 4-Channel", 4), ("Hypex NC502MP 6-Channel", 6), ("Hypex NC502MP 8-Channel", 8), ("Hypex NCx252MP 2-Channel", 2), ("Hypex NCx252MP 4-Channel", 4), ("Hypex NCx252MP 6-Channel", 6), ("Hypex NCx252MP 8-Channel", 8))))
for m, w, p in (("Purifi 1ET9040BA Monoblock", 1400, 1295), ("Purifi 1ET6525SA Monoblock", 510, 925), ("Purifi 1ET6525SA 2-Channel", 510, 1195), ("Purifi 1ET6525SA 3-Channel", 510, 1595), ("Hypex NCx500 Monoblock", 700, 895), ("Hypex NCx500 2-Channel", 700, 1150), ("Hypex NCx500 3-Channel", 700, 1650), ("Hypex NC502MP 2-Channel", 500, 750), ("Hypex NC502MP 4-Channel", 500, 1250), ("Hypex NC502MP 6-Channel", 500, 1795), ("Hypex NC502MP 8-Channel", 500, 2500), ("Hypex NCx252MP 2-Channel", 250, 625), ("Hypex NCx252MP 4-Channel", 250, 995), ("Hypex NCx252MP 6-Channel", 250, 1350), ("Hypex NCx252MP 8-Channel", 250, 1675)):
    i = ITEMS[sid("Buckeye Amps " + m)]
    i["f"]["wmax"] = {"v": w, "u": "W", "c": "maker's maximum per channel, load not stated on the list page"}
    usd("Buckeye Amps " + m, p)
amp("Monolith by Monoprice", NG, "20 Hz-20 kHz, all channels driven", "7x200|200|300|Mx||||pw ch7", "shop")
amp("Monolith by Monoprice", "https://audioholics.com/amplifier-reviews/monoprice-2ch-3ch-5ch-and-7ch-amplifier-comparison", "20 Hz-20 kHz, FTC", "2x200|200|300|Mx||||pw ch2\n3x200|200|300|Mx||||pw ch3\n5x200|200|300|Mx||||pw ch5", "press")
amp("Monolith by Monoprice", "https://prnewswire.com/news-releases/monoprice-unveils-two-monolith-8-channel-class-d-home-theater-amps-301543399.html", AMPC, "8250X|200|400|Mx||||pw ch8\n8125X|100|175|Mx||||pw ch8", "maker")
usd("Monolith by Monoprice 5x200", 1799.99, s=0)
ITEMS["monolith-by-monoprice-5x200"]["src"].append({"u": "https://www.monoprice.com/Product?p_id=15593", "d": D, "k": "maker"})
ITEMS["monolith-by-monoprice-5x200"]["f"]["price"]["s"] = 1
amp("Loxjie", "https://geizhals.de/loxjie-a30-a2584439.html", AMPC, "A30|40|80|coulb|sh", "shop")
amp("Loxjie", "https://www.stereoindex.com/amplifiers/loxjie-a40-powerful-and-versatile-class-d-amplifier/", "maker's figure, below 1% THD+N", "A40||165|lpucoab|sh", "press")
IN = "https://integrahometheater.com/product/drx-8-4"
avr("Integra", IN, "20 Hz-20 kHz, 0.08% THD, 2 channels driven", "DRX-8.4|11|150|11.4|Dirac Live|e|||4|11.4")
usd("Integra DRX-8.4", 3349.99)
ITEMS["integra-drx-8-4"]["src"].append({"u": "https://upscaleaudio.com/products/integra-drx-8-4-11-4-channel-a-v-receiver", "d": D, "k": "shop"})
ITEMS["integra-drx-8-4"]["f"]["price"]["s"] = 1
avr("Integra", "https://www.adorama.com/indrx34.html", "headline figure of the shop", "DRX-3.4|9|100|9.2|Dirac Live|e", "shop")
avr("Integra", "https://www.whathifi.com/au/news/integra-announces-new-flagship-avr-thats-designed-for-integrators", "", "DRX-2.4\nDRX-5.4", "press")
SA = "https://www.stormaudio.com/{}/"
avr("StormAudio", SA, AMPC, "ISP Elite MK3|0||32|Dirac Live|e||processors/isp-elite-mk3\nISP Core 16|0||18|Dirac Live|e||processors/isp-core-16\nISP Evo|0||32|Dirac Live|e||processors/isp-evo\nISR Fusion 20|16||20|Dirac Live|e||receiver/isr-fusion-20")
amp("StormAudio", SA, AMPC, "Impulsion 8|200||||| amplifiers/impulsion-8|pw ch8".replace("| a", "|a"))
avr("Trinnov", "", "", "Altitude16|0||16|Trinnov Optimizer|x|17394.99A\nAltitude32|0|||Trinnov Optimizer||21599A", "shop")
amp("Trinnov", "", SHC, "Amethyst|||||9924.99A||pre\nAmplitude 8|||||12750A||pw ch8\nAmplitude 8m|||||8145A||pw ch8\nAmplitude 16|||||10275A||pw ch16", "shop")
avr("Onkyo", "", "2 channels, as printed by the shop", "TX-RZ30|||||eocbnlp|1199A\nTX-RZ50|9|120||Dirac Live|eocbnlp|1499A\nTX-RZ70|11|140||Dirac Live|eocbnlp|2298.99A".replace("|9|120||Dirac Live|", "||120|||").replace("||Dirac Live|", "|||"), "shop")
amp("Onkyo", "", SHC, "Icon A-50|110|180|aocubnlpm|rh|999A\nIcon M-80|150|200|Mx||1299A||pw ch2\nIcon P-80|||aocubnlpmx|srh|1199A||pre", "shop")
avr("JBL", "", SHC, "MA910HP||140|||eocbnlp|899A", "shop")
avr("Denon", "", "", "AVC-X6800H|||||\nx".split("\n")[0] + "|2799P", "shop") if False else None
avr("Marantz", "", "", "AV 10|0|||||5999P\nAV 20|0|||||4499P\nAV 30|0|||||3499P", "shop")
amp("Marantz", "", SHC, "Model 40n|||||1999P\nModel 30|||||2999P\nModel 10|||||12999P\nAMP 10|||||5999P||pw ch16\nAMP 20|||||4499P||pw\nAMP 30|||||3499P||pw", "shop")
amp("Denon", "", SHC, "PMA-3000NE|||||2999P", "shop")
avr("Yamaha", "", "", "CX-A5200|0|||||1999P", "shop")
amp("Yamaha", "", SHC, "A-S1200|90|150|lpm||2319A\nA-S2200|90|150|lpm||3429A\nA-S3200|||lpmx||5999A\nR-N2000A|100||aocubnlp|sr|2994.99A\nR-N1000A|||||1049P\nR-N800A|||||809P\nR-N600A|||||619P", "shop")
avr("Sony", "", "", "TA-AN1000|||||649P".replace("|||||", "||||||"), "shop")
amp("Anthem", "", SHC, "STR Integrated|200||lpmxuM|s|5295A\nMCA 225|||||2295A||pw ch2\nMCA 325|||||2795A||pw ch3\nMCA 525|||||3948.99A||pw ch5".replace("lpmxuM", "lpmxu"), "shop")
avr("Anthem", "", "", "AVM 70 8K|0|||ARC Genesis||4649A\nAVM 90 8K|0|||ARC Genesis||7649A\nMRX SLM||||ARC Genesis||1464.99A", "shop")
amp("Pro-Ject", "", SHC, "MaiA DS3|||||1049A\nStereo Box DS3|||||798.99A", "shop")
amp("Eversolo", "", SHC, "Play|60|110|aocubnlpm|s|678.99A\nAMP-F2|||||789P||pw ch2", "shop")

for i in ITEMS.values():                                    # Arcam keeps current and retired models on separate pages
    if i["brand"] == "Arcam" and i["src"][0]["u"] == AR:
        pg = {"ava15": "product,radia,av-receivers,ava15.htm", "ava25": "product,radia,av-receivers,ava25.htm", "ava35": "product,radia,av-receivers,ava35.htm", "avp45": "product,radia,av-processors,avp45.htm", "a50-signature": "product,radia,integrated-amplifiers,a50signature.htm"}.get(i["id"][6:], "discontinued-products.htm" if i.get("old") else "")
        i["src"][0]["u"] = "https://www.arcam.co.uk/" + pg if pg else AR

# ---------------------------------------------------------------- sources
box("Eversolo", "streamer", "", "DMP-A6|||699P\nDMP-A8|eaocubnl|lx|1689A\nT8|ocubn|ocu|1248.99A", "shop")
box("LUMIN", "streamer", "https://www.luminmusic.com/lumin-{}.html", "X2|n|lx||x2\nS2|n|lx||s2\nT3X|n|lx||t3x\nD3|n|lx||d3\nP2|anocul|lx||p2\nP1 Mini|anocul|lx||p1-mini\nU2X|n|ocu||u2x\nU2|n|ocu||u2\nU2 Mini|n|ocu||u2-mini")
amp("LUMIN", "https://www.luminmusic.com/lumin-{}.html", AMPC, "AMP|160||Mx|||amp|pw ch2")
box("Matrix Audio", "streamer", "", "Element P|||", "shop") if False else None
i = base("Matrix Audio", "Element P", "streamer", "https://www.audioaffair.co.uk/matrix-audio-element-p-streaming-system", "shop")
box("AURALiC", "streamer", "https://the-ear.net/review-hardware/altair-g1-1-all-this-and-great-sound/", "ALTAIR G1.1|ocunb|lxh", "press")
box("AURALiC", "streamer", "https://upscaleaudio.com/products/auralic-aries-g1-1-streamer-music-server", "ARIES G1.1|nb|ocu", "shop")
usd("AURALiC ALTAIR G1.1", 3249)
ITEMS["auralic-altair-g1-1"]["src"].append({"u": "https://audioadvisor.com/acaltai11", "d": D, "k": "shop"})
ITEMS["auralic-altair-g1-1"]["f"]["price"]["s"] = 1
box("Bluesound", "active", "", "PULSE M|||429A||||each\nPULSE FLEX|||299A||||each", "shop")
box("Bluesound", "soundbar", "", "PULSE CINEMA|||1248.99A\nPULSE CINEMA MINI|||849A", "shop")
box("Sonos", "streamer", "", "Port|||379P", "shop")
amp("Sonos", "", SHC, "Amp|||||699P", "shop")
sub("Sonos", "", "Sub 4|||||639P\nSub Mini|||||339P", "shop")
box("Pro-Ject", "streamer", "", "Stream Box S2 Ultra|||629A", "shop")
box("Audiolab", "streamer", "", "7000N Play|n|loc|549A\n9000N|ocun|lx|2499A", "shop")
amp("Audiolab", "", SHC, "9000P|100||Mx||1099P||pw ch2\n9000Q|||||1499P||pre", "shop")
box("Audiolab", "dac", "", "D7|||449P\nD9|||1099P", "shop")
RM = "https://thomann.co.uk/rme_adi_2_dac_fs.htm"
box("RME", "dac", RM, "ADI-2 DAC FS|ocu|lxh", "shop")
ITEMS["rme-adi-2-dac-fs"]["src"].append({"u": "https://headphones.com/products/rme-adi-2-dac-fs", "d": D, "k": "shop"})
usd("RME ADI-2 DAC FS", 1299, s=1)
box("RME", "dac", "https://www.rme-audio.de/{}", "ADI-2 Pro FS R||||converter/adi-2-pro-ex.html".replace("converter/adi-2-pro-ex.html", "") + "\nADI-2 FS||||ADI-2-FS.html\nADI-2/4 Pro SE||||", "maker") if False else None
box("RME", "dac", "https://rme-audio.de/{}", "ADI-2 FS||||ADI-2-FS.html\nADI-2 Pro EX||||converter/adi-2-pro-ex.html\nADI-2/4 Pro EX||||converter/adi-2-4-pro-ex.html")
box("Chord Electronics", "dac", "", "Qutest|||1249P\nHugo 2|||1795P\nDAVE|||10495P", "shop")
box("Chord Electronics", "phono", "", "Huei|||1149P", "shop")
box("Denafrips", "dac", "", "Enyo 15th|ocu|lx|690A\nAres 15th|ocu|lx|1190A\nPontus 15th|cu|lx|2090A\nVenus 15th|ocu|lx|3890A\nTerminator 15th|ocu|lx|5990A\nTerminator Plus 15th|ocu|lx|8388.99A", "shop")
box("FiiO", "dac", "", """
KA15|u|h|99A
KA17|u|h|123.99A
BTR17|ub|h|179A
K11|ocu|lh|119A
K11 R2R|ocu|lh|149A
K7|cu|lh|189A
K7 BT|ocub|lh|228.99A
K9|ocub|lxh|474A
K13 R2R|ocub|lxh|279A
K17|ocubn|lxh|798.99A
K17 R2R|ocubn|lxh|849A
K19|ocub|lxh|1199A""", "shop")
box("FiiO", "streamer", "", "S15|ocubn|lx|948.99A\nR9|ocubn|lxh|1398.99A\nSR11|n|ocu|99A", "shop")
amp("FiiO", "", SHC, "EA13|||l|h|768.99A", "shop")
box("FiiO", "headphone", "", "FT3|||288.99A\nFT5|||429A|||| \nFT7|||648.99A\nFT13|||288.99A\nFT15|||528.99A", "shop")
box("iFi Audio", "dac", "", "Uno|u|h|79P\nZEN DAC 3|u|lh|192P\nZEN CAN 3|l|h|194P\nhip-dac 3|u|h|199P\nGO bar|u|h|329P\nGO bar Kensei|u|h|449P\niDSD Diablo 2|||1299P\niCAN Phantom|||3749P\nZEN Blue 3|b|l|239P", "shop")
box("iFi Audio", "streamer", "", "NEO Stream|n||1299P", "shop")
box("iFi Audio", "phono", "", "ZEN Phono 3|pm|l|239P", "shop")

# ---------------------------------------------------------------- active speakers, monitors
box("Genelec", "active", "https://www.genelec.com/{}", """
8010A|x|||8010a|67|25000
8020D|x|||8020d|56|25000
8030C|x|||8030c|47|25000
8040B|x|||8040b|41|25000
8050B|x|||8050b|32|25000
8320A|x|||8320a|55|23000
8330A|x|||8330a|45|23000
8331A|x|||8331a|45|37000
8341A|x|||8341a|38|37000
8351B|x|||8351b|32|43000
8361A|x|||8361a|30|43000
G One|l|||g-one|67|25000
G Two|l|||g-two|56|25000
G Three|lx|||g-three|47|25000
G Four|lx|||g-four|41|25000""")
sub("Genelec", "https://www.genelec.com/{}", "F One|35|85||l||f-one\nF Two|27|85||l||f-two")
AD = "https://www.adam-audio.com/en/{}/"
box("ADAM Audio", "active", AD, "D3V|u|||desktop/d3v|45|23200\nT5V|lx|||t-series/t5v|45|25000\nT7V|lx|||t-series/t7v\nT8V|lx|||t-series/t8v|33|25000\nA4V|lx|||a-series/a4v|52|45000\nA7V|lx|||a-series/a7v|40|45000\nA77H|lx|||a-series/a77h|34|45000\nS2V|x|||s-series/s2v")
sub("ADAM Audio", AD, "T10S|28|120||l||t-series/t10s\nSub8|28|150||l||subwoofers/sub8\nSub12|22|150||l||subwoofers/sub12")
KA = "https://www.kaliaudio.com/{}"
box("Kali Audio", "active", KA, "LP-6 (2nd Wave)|lx|||lone-pine-studio-monitors|39\nLP-8 (2nd Wave)|lx|||lone-pine-studio-monitors\nIN-5||||independence|39\nIN-8 (2nd Wave)||||independence\nLP-UNF|ubl|||lp-unf|39\nIN-UNF||||in-unf|39")
usd("Kali Audio LP-UNF", 249, "pair")
box("Neumann", "active", "https://www.thomann.co.uk/{}", "KH 80 DSP||||neumann_kh_80_dsp.htm\nKH 120 II||||neumann_kh_120_ii.htm\nKH 150||||neumann_kh_150.htm\nKH 310 II||||neumann_kh_310_ii_left.htm", "shop")
sub("Neumann", "https://www.thomann.co.uk/{}", "KH 750 DSP||||||neumann_kh_750_dsp.htm", "shop")
box("JBL", "active", "https://www.thomann.co.uk/{}", "305P MkII||||jbl_305p_mkiii.htm\n306P MkII||||jbl_306p_mkii.htm\n308P MkII||||jbl_308p_mkiii.htm".replace("305P MkII", "305P MkIII").replace("308P MkII", "308P MkIII"), "shop")
box("Yamaha", "active", "https://www.thomann.co.uk/{}", "HS5||||yamaha_hs_5.htm\nHS8||||yamaha_hs_8.htm", "shop")
box("Kanto", "active", "", "YU|b|s|169P||60\nYU2|||198.99A||80\nYU4|||318.99A||60\nTUK|oubpl|s|349P||50\nORA Reference|||249P", "shop")
sub("Kanto", "", "SUB8|||||235P", "shop")
box("Technics", "active", "", "SC-CX700|||1499P", "shop")
sub("KEF", "", "x", "shop") if False else None

# ---------------------------------------------------------------- vinyl
box("Audio-Technica", "turntable", "", "AT-LP3xBT|||233.98A\nAT-LP5x||lm|297A\nAT-LP7x||lm|699A\nAT-LP8x||m|858.99A\nAT-LPW30TK||lm|228A\nAT-LPW40WN||lm|258.99A\nAT-LPW50PB||lm|299A\nAT-LPW50BT RW||lm|369A\nAT-LPA2|||1698.99A", "shop")
box("Audio-Technica", "active", "", "AT-SP3X|||146A", "shop")
box("Audio-Technica", "cartridge", "", "AT-VM95E|||48.99A||||d=MM\nAT-VM95EN|||108A||||d=MM\nAT-VM95ML|||147.99A||||d=MM\nAT-VM95SH|||158.95A||||d=MM\nAT-OC9XEB|||197A||||d=MC\nAT-OC9XEN|||267.99A||||d=MC\nAT-OC9XML|||452A||||d=MC", "shop")
box("Audio-Technica", "headphone", "", "ATH-ADX5000|||1578.99A\nATH-AD700X|||168.99A\nATH-AD900X|||257A\nATH-AD2000X|||629A", "shop")
box("Ortofon", "cartridge", "", "2M Red|||75A||||d=MM\n2M Blue|||144.99A||||d=MM\n2M Bronze|||299A||||d=MM\n2M Black|||429A||||d=MM\nOM5e|||51.99A||||d=MM\nQuintet Red|||249A||||d=MC\nQuintet Blue|||399A||||d=MC\nQuintet Bronze|||549A||||d=MC\nQuintet Black S|||749A||||d=MC\nCadenza Red|||1199A||||d=MC\nCadenza Blue|||1649A||||d=MC\nCadenza Bronze|||1998A||||d=MC\nCadenza Black|||2448A||||d=MC", "shop")
box("Nagaoka", "cartridge", "", "MP-100|||119A||||d=MM\nMP-110|||138.99A||||d=MM\nMP-150|||348.99A||||d=MM\nMP-200|||399A||||d=MM\nMP-300|||629A||||d=MM\nMP-500|||729A||||d=MM", "shop")
box("Sumiko", "cartridge", "", "Oyster|||72A||||d=MM\nRainier|||159A||||d=MM\nOlympia|||219A||||d=MM\nMoonstone|||249A||||d=MM\nAmethyst|||599A||||d=MM\nSongbird|||809A||||d=MC", "shop")
box("Goldring", "cartridge", "", "E1|||59A||||d=MM\nE2|||69A||||d=MM\nE3|||87.99A||||d=MM\n1006|||219A||||d=MM\n1012GX|||299A||||d=MM\n1022GX|||318.99A||||d=MM\n1042|||359A||||d=MM\nEroica LX|||495A||||d=MC\nEroica HX|||539A||||d=MC\nElite|||648A||||d=MC\nEthos|||894.99A||||d=MC", "shop")
box("Goldring", "turntable", "", "GR3|||558.99A", "shop")
box("Technics", "turntable", "", "SL-1500C||lm|899A\nSL-1200GR2||m|1749A\nSL-1210GR2||m|1749A\nSL-1300G|||2799P\nSL-40CBT|||749A", "shop")
box("Thorens", "turntable", "", "TD 201||lm|399A\nTD 202||lmu|495A\nTD 204||lm|798.99A\nTD 402 DD||lm|899A\nTD 403 DD||m|1398.99A\nTD 404 DD|||4499A\nTD 1500|||1995A\nTD 1601|||2790A\nTD 124 DD|||7995A", "shop")
box("Thorens", "phono", "", "MM-008|p|l|348.99A\nMM-008 ADC|p|lu|498.99A", "shop")
box("TEAC", "turntable", "", "TN-180BT-A3||lm|198.99A\nTN-280BT-A3||lm|329A\nTN-400BT-SE||lm|449A\nTN-3B-SE X||lm|429A\nTN-4D-SE||lmu|539A\nTN-5BB||mo|1398.99A".replace("TN-3B-SE X", "TN-3BX"), "shop")
box("Pro-Ject", "turntable", "", "E1.2|||239A\nE1.2 Phono||lm|299A\nT1 EVO|||347A\nT1 EVO Phono||lm|348.99A\nT2||lm|468.99A\nT2 Super Phono||lm|489A\nDebut EVO 2||m|573.99A\nDebut PRO B|||729A\nX1 B|||899A\nRPM 3 Carbon|||695A\nRPM 5 Carbon|||1494.99A\nXtension 12|||4499A".replace("T1 EVO|||347A\n", ""), "shop")
box("Pro-Ject", "phono", "", "Phono Box MM|p|l|75A\nPhono Box S2|pm|l|159A\nPhono Box S3 B|pm|l|348.99A\nPhono Box DS3 B|pm|l|528.99A\nTube Box S|pm|l|329A".replace("Tube Box S|pm|l", "Tube Box S||").replace("Phono Box S3 B|pm|l", "Phono Box S3 B||").replace("Phono Box DS3 B|pm|l", "Phono Box DS3 B||"), "shop")
box("Pro-Ject", "dac", "", "DAC Box E|||84.99A\nPre Box S2 Digital|||399A", "shop")
box("Elipson", "turntable", "", "Chroma 200|||299A\nChroma 200 RIAA||lm|329A\nChroma 200 RIAA BT||lm|459A\nChroma 400|||399A\nChroma 400 RIAA||lm|429.99A", "shop")
box("Victrola", "turntable", "", "Hi-Res Carbon||lm|599A\nStream Onyx|||699A\nStream Carbon|||899A\nStream Sapphire|||1299A", "shop")

# ---------------------------------------------------------------- headphones
box("Sennheiser", "headphone", "", "HD 600|||219A||||z=300\nHD 650|||228.99A||||z=300\nHD 660S2|||348.99A||||z=300\nHD 560S|||93.99A\nHD 599|||149A\nHD 620S|||195A\nHD 800 S|||1049A\nHD 820|||1299A", "shop")
MA = {"u": "https://www.moon-audio.com/sennheiser-hd-660s2-headphones.html", "d": D, "k": "shop"}
for n in ("hd-600", "hd-650", "hd-660s2"):
    i = ITEMS["sennheiser-" + n]
    i["src"].append(MA)
    i["f"]["znom"]["s"] = 1
box("Sennheiser", "dac", "", "HDV 820|||1494.99A", "shop")
box("Sennheiser", "soundbar", "", "AMBEO Soundbar Max|||1499A\nAMBEO Soundbar Plus|||798.99A", "shop")
sub("Sennheiser", "", "AMBEO Sub|||||399A", "shop")
HM = "https://store.hifiman.com/"
box("HiFiMAN", "headphone", "https://audio46.com/collections/hifiman/products/hifiman-edition-xs-stealth-magnets-planar-magnetic-headphones", "Edition XS|||||||z=18", "shop")
box("HiFiMAN", "headphone", "https://www.audioadvisor.com/collections/hifiman/products/hifiman-ananda-planar-magnetic-headphones", "Ananda Stealth|||||||z=25", "shop")
box("HiFiMAN", "headphone", "https://www.audioadvisor.com/collections/hifiman/products/hifiman-arya-stealth-planar-headphone", "Arya Stealth|||||||z=32", "shop")
box("HiFiMAN", "headphone", HM, "Sundara\nHE6 Remastered\nSvanar Wireless 2")
for n, p in (("Sundara", 199), ("HE6 Remastered", 1899), ("Svanar Wireless 2", 299)):
    usd("HiFiMAN " + n, p)
for n, p in (("Edition XS", 229), ("Ananda Stealth", 279)):
    i = ITEMS[sid("HiFiMAN " + n)]
    i["src"].append({"u": HM, "d": D, "k": "maker"})
    usd("HiFiMAN " + n, p, s=1)
BD = "https://north-america.beyerdynamic.com/p/{}"
box("Beyerdynamic", "headphone", BD, "DT 990 PRO 250 ohm||||dt-990-pro|||z=250\nDT 990 PRO 80 ohm||||dt-990-pro|||z=80\nDT 770 PRO 32 ohm||||dt-770-pro|||z=32\nDT 770 PRO 80 ohm||||dt-770-pro|||z=80\nDT 770 PRO 250 ohm||||dt-770-pro|||z=250\nDT 1990 PRO MKII||||dt-1990-pro|||z=30\nDT 1770 PRO MKII||||dt-1990-pro\nDT 900 PRO X||||dt-1990-pro")
for n, p in (("DT 990 PRO 250 ohm", 139.99), ("DT 990 PRO 80 ohm", 139.99), ("DT 1990 PRO MKII", 449.99), ("DT 1770 PRO MKII", 439.99), ("DT 900 PRO X", 249.99)):
    usd("Beyerdynamic " + n, p)
box("Beyerdynamic", "headphone", "", "T1 (3rd Gen)|||708.99A\nT5 (3rd Gen)|||699A", "shop")
box("Audeze", "headphone", "", "LCD-2 Classic|||749P\nLCD-2|||849P\nLCD-3|||1789P\nLCD-X|||989P\nLCD-XC|||1139P\nMM-100|||395P\nMM-500|||1299P\nCRBN|||4499P", "shop")

# ---------------------------------------------------------------- picture, players, measuring
box("TCL", "tv", "", "55C8L||eob|899P\n65C8L||eob|1299P\n75C8L||eob|1799P\n85C8L||eob|2499P\n65RM7L|||849P\n75P7L|||709P\n55A400M|||549P\n50C7K|||579P".replace("|eob|", "|EO|"), "shop") if False else None
OUT["E"] = "earc"
box("TCL", "tv", "", "55C8L||Eo|899P\n65C8L||Eo|1299P\n75C8L||Eo|1799P\n85C8L||Eo|2499P\n98C8L||Eo|2999P\n65RM7L|||849P\n75RM7L|||1199P\n75P7L|||709P\n85P7L|||999P\n55A400M|||549P\n65A400M|||649P\n50C7K|||579P".replace("75C8L||Eo|", "75C8L|||").replace("85C8L||Eo|", "85C8L|||").replace("98C8L||Eo|", "98C8L|||"), "shop")
box("Sony", "tv", "", "BRAVIA 8 55|||1199P\nBRAVIA 8 65|||1599P\nBRAVIA 8 II 55|||1699P\nBRAVIA 8 II 65|||2099P\nBRAVIA 3 50|||549P", "shop")
box("LG", "tv", "", "OLED55G6|||1799P", "shop")
box("Samsung", "tv", "", "QE98QN90F|||4499P", "shop")
box("Hisense", "soundbar", "", "HS214|||129P\nHS2000|||199P\nHS3100|||119P\nAX5140Q|||599P\nHT Saturn|||999P", "shop")
box("LG", "soundbar", "", "US90TY|||999P\nUS70TY|||599P", "shop")
box("Sony", "soundbar", "", "BRAVIA Theatre Bar 6|||299P\nBRAVIA Theatre Quad|||1699P\nBRAVIA Theatre System 6|||399P", "shop")
box("Hisense", "projector", "", "PX3-PRO|||1499A\nC2 Ultra|||1499A\nPT1|||1499A\nL9Q|||3498.99A", "shop")
box("Epson", "projector", "", "EH-LS9000|||2799A\nEH-LS11000W|||3599P\nEH-LS12000B|||3699P\nEH-LS800B|||3159A\nEH-QB1000B|||4499P\nEH-TW6250|||799P\nEH-TW7000|||899P\nEH-TW7100|||999P", "shop")
box("BenQ", "projector", "", "W2720i|||1998.99A\nW5700S|||2295A\nTH671ST|||739P\nTK700|||949P\nTK710|||1299P\nTK710STi|||1599P\nX500i|||1399P\nX3100i|||2099P", "shop")
box("Optoma", "projector", "", "UHZ58LV|||1995A\nUHZ68LV|||3495A\nH190X|||299P", "shop")
box("JVC", "projector", "", "LX-NZ30|||3795A\nDLA-NZ500|||7499A\nDLA-NZ700|||9498.99A\nDLA-NZ800|||18999A\nDLA-NZ900|||29999A", "shop")
box("Sony", "projector", "", "VPL-XW5000ES|||3798.99A\nBRAVIA Projector 7|||5999A\nBRAVIA Projector 8|||10995A\nBRAVIA Projector 9|||25995A", "shop")
box("NVIDIA", "player", "https://www.nvidia.com/en-gb/shield/{}", "SHIELD TV Pro||Hu||shield-tv-pro\nSHIELD TV||H||shield-tv".replace("|Hu|", "|H|"))
ITEMS["nvidia-shield-tv-pro"]["src"].append({"u": "https://www.walmart.com/ip/5220008174", "d": D, "k": "shop"})
usd("NVIDIA SHIELD TV Pro", 199.99, s=1)
CN = "https://www.cnx-software.com/2020/08/13/zidoo-z10-pro-z9x-realtek-rtd1619dr-4k-android-media-players-launched-for-229-and-up/"
box("Zidoo", "player", CN, "Z9X*||Hol\nZ10 PRO*||Hocl", "press")
box("Zidoo", "player", "https://stereonet.com/news/zidoo-unveils-updated-range-of-4k-media-players", "Z9X PRO||H\nZ20 PRO||H\nZ2000 PRO||H\nZ2600||H", "press")
ITEMS["zidoo-z20-pro"]["f"]["price_eu"] = {"v": 369, "u": "EUR", "c": "each", "m": "EU launch price", "s": 0}
box("Zidoo", "player", "https://www.jbhifi.com.au/products/zidoo-uhd5000-media-player-4k-dolby-vision-hdr10-plus-hifi-ess-dac-android-11.oembed", "UHD5000||Hlx", "shop")
box("Dune HD", "player", "https://manuals.plus/asin/B0BV7FS48D", "Homatics Box R 4K Plus||Ho", "press")
ITEMS["dune-hd-homatics-box-r-4k-plus"]["src"].append({"u": "https://www.test.de/tv-box-streaming-stick-vergleich-5114866-detail/IT24969-2!IT24969-0017-00/?origin=List", "d": D, "k": "lab"})
usd("Dune HD Homatics Box R 4K Plus", 179, s=1, f="price_eu")
box("Dune HD", "player", "https://www.dune-hd.com/products/{}", "Pro 4K*||Hol||dune-hd-pro-4k-1\nPro 4K Plus II*||H||dune-hd-pro-4k-plus-ii\nPro 8K||Ho||dune-hd-pro-8k")
SI = "https://www.soundimports.eu/en/brands/minidsp/"
for m, p, u in (("UMIK-1", 109.95, "mic"), ("UMIK-2", 279.95, "mic"), ("2x4 HD", 269.95, "dsp"), ("Flex Balanced", 749.95, "dsp"), ("Flex HT", 799.95, "dsp"), ("SHD", 1599.95, "dsp")):
    i = base("miniDSP", m, "calib", SI if m not in ("Flex HT", "SHD") else "https://www.soundimports.eu/en/minisharc-kit.html", "shop")
    i["f"]["use"] = {"v": u}
    usd("miniDSP " + m, p, f="price_eu")
i = base("REW", "Room EQ Wizard (free software)", "calib", "https://roomeqwizard.com")
i["f"]["use"] = {"v": "software"}

# ---------------------------------------------------------------- pound prices and missing siblings for models that were already here
UK = """audiolab-6000a-mkii 699P|audiolab-7000a 1099P|audiolab-9000a 1999P|anthem-mrx-540-8k 2495A|anthem-mrx-740-8k 3648.99A|anthem-mrx-1140-8k 4799A|bluesound-node-nano 299A|bluesound-node 498.99A|bluesound-node-icon 894A|bluesound-powernode 894.99A|bluesound-powernode-edge 599A
dali-rubikore-2 2598.99A|dali-rubikore-6 4998.99A|dali-rubikore-8 6999A|dali-rubikore-cinema 1937A
denon-pma-600ne 399P|denon-pma-900hne 689P|denon-pma-1700ne 1199P|denon-avr-x1800h 499P|denon-avr-x3800h 1099P|denon-avr-x4800h 1999P|denon-avr-x6800h 2799P|denon-avr-a1h 5999P|denon-avr-a10h 3499P|denon-dra-900h 499P
elac-debut-3-0-db53 299P|elac-debut-3-0-db63 379P|elac-debut-3-0-df53 649P|elac-debut-3-0-df63 699P|elac-debut-3-0-dc53 269P|elac-debut-3-0-dc63 349P|elac-debut-connex-dcb41 329P|elac-debut-reference-dfr52 1099P|elac-debut-reference-dcr52 399P|elac-varro-ds1000 2299P|elac-varro-ds1200 2499P|elac-varro-ps250 499P|elac-varro-ps350 749P|elac-vela-2-0-vbs-403-2 1899P|elac-vela-2-0-vfs-407-2 3799P
jbl-stage-240b 329A|jbl-stage-250b 399A|jbl-l100-classic-mkii 3894.99A
kef-q1-meta 449A|kef-q3-meta 588.99A|kef-q-concerto-meta 1098A|kef-q7-meta 1398.99A|kef-q11-meta 1749A|kef-q6-meta 579A|kef-r3-meta 1998.99A|kef-r7-meta 4199A|kef-r11-meta 5799A|kef-r2-meta 999A|kef-r6-meta 1599A|kef-ls50-meta 1299A|kef-ls50-wireless-ii 2199A|kef-lsx-ii 1248.99A|kef-lsx-ii-lt 798.99A|kef-ls60-wireless 4998.99A|kef-reference-1-meta 8999A|kef-reference-3-meta 12999A|kef-kc62 1548.99A|kef-kc92 2499A|kef-kube-8-mie 429A|kef-kube-10-mie 528.99A|kef-kube-12-mie 599A|kef-kube-15-mie 1029A
marantz-pm6007 379P|marantz-model-60n 1399P|marantz-model-50 1499P|marantz-stereo-70s 699P|marantz-model-m1 899P|marantz-cinema-30 3499P|marantz-cinema-40 2399P
monitor-audio-anthra-w10 1649P|monitor-audio-anthra-w12 1899P|monitor-audio-anthra-w15 2499P|monitor-audio-vestra-w10 469P|monitor-audio-vestra-w12 599P|monitor-audio-vestra-w15 719P|monitor-audio-bronze-50-7g 379P|monitor-audio-bronze-300-7g 679P|monitor-audio-bronze-centre-7g 299P|monitor-audio-gold-50-6g 1699P|monitor-audio-gold-100-6g 2999P|monitor-audio-gold-300-6g 3999P|monitor-audio-gold-500-6g 5499P|monitor-audio-gold-c250-6g 1699P|monitor-audio-silver-50-8g 679P|monitor-audio-silver-100-8g 1499P|monitor-audio-silver-300-8g 1999P|monitor-audio-silver-500-8g 2649P|monitor-audio-silver-centre-8g 799P
pro-ject-maia-s3 539A|pro-ject-stereo-box-s3-bt 329A
sonos-arc-ultra 799P|sonos-beam-gen-2 339P|sonos-ray 169P
sony-bravia-theater-bar-8-ht-a8000 789P|sony-bravia-theater-bar-9-ht-a9000 830P
svs-sb-1000-pro 599A|svs-pb-1000-pro 899A|svs-sb-2000-pro 798.99A|svs-pb-2000-pro 1128.99A|svs-ultra-evolution-bookshelf 1494.99A|svs-ultra-evolution-tower 3594.99A|svs-ultra-evolution-pinnacle 5898.99A|svs-ultra-evolution-center 999A
wharfedale-denton-85 549A|wharfedale-linton 1098A|wharfedale-super-denton 983.95A|wharfedale-dovedale 4998.99A|wharfedale-aura-1 1494.99A|wharfedale-aura-2 1995A|wharfedale-aura-3 2994.99A|wharfedale-sw-10 399A|wharfedale-sw-12 449A"""
spk("Monitor Audio", "", NC, T0, """
Silver 200 7G*|t|||||||699P
Silver 300 7G*|t||8||31|||999P
Studio 89|b||6|||||999P
Platinum 100 3G|b|||||||4500P
Platinum 200 3G|t||4||32|||8999P
Platinum 300 3G|t||4||25|||11500P
Platinum C250 3G|c|||||||3499P
Hyphn|t|||||||70000P""", kind="shop")
box("Monitor Audio", "streamer", "", "IMS-4|||1539P", "shop")
spk("DALI", "", NC, T0, "Opticon 1 MK2|b|||||||699A\nOpticon 2 MK2|b|||||||999A\nOpticon 6 MK2|t|||||||1599A\nOpticon 8 MK2|t|||||||3299A\nOpticon Vokal MK2|c|||||||648.99A", kind="shop")
sub("DALI", "", "SUB E-9 F|||||549A\nSUB E-12 F|||||749A\nSUB K-14 F|||||1299A", "shop")
spk("KEF", "", NC, T0, "Reference 5 Meta|t|||||||19998.99A\nReference 2 Meta|c|||||||5499A\nReference 4 Meta|c|||||||7548.99A\nBlade One Meta|t|||||||32999A\nBlade Two Meta|t|||||||24999A", kind="shop")
spk("ELAC", "", NC, T0, "Solano 2.0 BS283.2|b|||||||1499P\nSolano 2.0 FS287.2|t|||||||2699P\nSolano 2.0 CC281.2|c|||||||999P\nVela 2.0 BS404.2|b|||||||2999P\nVela 2.0 FS408.2|t|||||||4799P\nVela 2.0 FS409.2|t|||||||5799P\nVela 2.0 CC401.2|c|||||||1699P", kind="shop")
sub("ELAC", "", "Varro PS500|||||949P\nVarro RS500|||||1199P\nVarro RS700|||||1349P\nSub 2030|||||599P", "shop")
sub("SVS", "", "SB17-Ultra R|Evo".replace("R|Evo", "REvolution") + "|||||2999A\nPB17-Ultra REvolution|||||3498.99A\nSB-5000 REvolution|||||2499A\nPB-5000 REvolution|||||3149A", "shop")
spk("SVS", "", NC, T0, "Ultra Evolution Nano|b|||||||1098.99A\nUltra Evolution Titan|t|||||||4995A", kind="shop")
spk("JBL", "", NC, T0, "Stage 245C|c|||||||395A\nL52 Classic|b|||||||594.99A\nL82 Classic MkII|b|||||||1799A", kind="shop")
sub("JBL", "", "Stage 200P|||||438.99A\nStage 220P|||||539A", "shop")
spk("Wharfedale", "", NC, T0, "Diamond 10.1*|b|||||||159A\nAura 4|t|||||||3995A\nAura C|c|||||||1299A", kind="shop")
box("Wharfedale", "active", "", "Diamond A1|||495A\nDiamond A2|||995A", "shop")

if __name__ == "__main__":
    old = {i["id"]: i for i in json.loads((Path(__file__).with_name("catalog.json")).read_text(encoding="utf-8"))["items"]}
    out = []
    for k, i in ITEMS.items():
        if k in old:
            print("already here, not replaced:", k)
            continue
        out.append(i)
    for x in UK.replace("\n", "|").split("|"):
        k, p = x.split()
        i = old[k]
        unit = "each" if i["type"] not in ("speaker", "active") or i.get("role") == "center" else "pair"
        if i["type"] == "active" and i["brand"] == "x":
            unit = "each"
        if "price_uk" not in i["f"]:
            money(i, p, unit)
        out.append(i)
    print(update.apply(out))
