"""First import of the gear catalog (28.12.2026). Every number was read on the page named in `src` on that day.
Run once:  python -m gear.import_2026_12  -> gear/catalog.json  (from then on catalog.json is the source; gear/update.py checks it).
Facts only, in our own fields: no texts, pictures, reviews or graphs were copied.
Not read, their terms forbid automated access: klipsch.com, onkyo.com (also Pioneer/Elite US), qacoustics.com, rel.net, fosiaudio.com, wiimhome.com.
"""
import json
import pathlib
import re

D, OUT = "2026-12-28", {}
SP = {"b": "bookshelf", "t": "tower", "c": "center", "s": "surround", "h": "height", "w": "onwall"}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("+", " plus ")).strip("-")


def add(brand, model, typ, src, f, kind="maker", role=None, **kw):
    i = slug(f"{brand} {model}")
    assert i not in OUT, i
    clean = {k: (v if isinstance(v, dict) else {"v": v}) for k, v in f.items() if v is not None}
    OUT[i] = dict(id=i, brand=brand, model=model, type=typ, **({"role": role} if role else {}), src=[dict(u=src, d=D, k=kind)], f=clean, **kw)
    return OUT[i]


def spk(brand, model, role, src, sens, sc, z, zmin=None, lo=None, hi=None, tol=None, amp=None, price=None, **kw):
    f = dict(sens={"v": sens, "u": "dB", "c": sc} if sens else None, znom={"v": z, "u": "ohm"} if z else None, zmin={"v": zmin, "u": "ohm"} if zmin else None,
             fr={"v": [lo, hi], "u": "Hz", "c": tol} if lo else None, ampw={"v": amp, "u": "W"} if amp else None, price=price)
    return add(brand, model, "speaker", src, f, role=SP[role], **kw)


def usd(v, unit):            # unit: pair | each. A shop price, read on D
    return {"v": v, "u": "USD", "c": unit, "m": "US"} if v else None


V283 = "2.83 V / 1 m"
# ---------------------------------------------------------------- KEF (us.kef.com, eu.kef.com for EUR)
K = "https://us.kef.com/products/"
for m, h, r, s, zmin, lo, hi, a, p, pu, eur in [
    ("LS50 Meta", "ls50-meta", "b", 85, 3.5, 79, 28000, [40, 100], 1199.99, "pair", 1499), ("Q1 Meta", "q1-meta", "b", 86, 3.2, 51, 20000, [10, 150], 399.99, "pair", 548),
    ("Q3 Meta", "q3-meta", "b", 87, 3.2, 49, 20000, [15, 150], 899.99, "pair", 698), ("Q Concerto Meta", "q-concerto-meta", "b", 85, 3.2, 48, 20000, [15, 180], 999.99, "pair", 1299),
    ("Q4 Meta", "q4-meta", "w", 86, 3.2, 65, 20000, [10, 150], 399.99, "each", None), ("Q6 Meta", "q6-meta", "c", 86, 3.2, 63, 20000, [15, 200], 849.99, "each", 779),
    ("Q7 Meta", "q7-meta", "t", 87, 3.2, 46, 20000, [15, 200], 999.99, "each", 1598), ("Q8 Meta", "q8-meta", "h", 86, None, 105, 20000, [10, 150], 899.99, "pair", 698),
    ("Q11 Meta", "q11-meta", "t", 89, 3.2, 44, 20000, [15, 225], 999.99, "each", 2250), ("R2 Meta", "r2-meta", "c", 87, 3.2, 67, 28000, [15, 200], 1599.99, "each", 1500),
    ("R3 Meta", "r3-meta", "b", 87, 3.2, 58, 28000, [15, 180], 2499.99, "pair", 1999), ("R6 Meta", "r6-meta", "c", 88, 3.2, 65, 28000, [15, 250], 2199.99, "each", 1900),
    ("R7 Meta", "r7-meta", "t", 88, 3.2, 48, 28000, [15, 250], 2999.99, "each", 5250), ("R8 Meta", "r8-meta", "h", 85, 3.2, 97, 17500, [25, 150], None, None, None),
    ("R11 Meta", "r11-meta", "t", 90, 3.2, 46, 28000, [15, 300], 3499.99, "each", 6800), ("Reference 1 Meta", "reference-1-bookshelf-speaker", "b", 85, None, 45, 35000, [50, 200], None, None, None),
    ("Reference 3 Meta", "reference-3-floorstanding-speaker", "t", 86, None, 43, 35000, [50, 300], None, None, None),
]:
    x = spk("KEF", m, r, K + h, s, V283, 8 if m == "LS50 Meta" else (None if m == "Q8 Meta" else 4), zmin, lo, hi, "±3 dB", a, usd(p, pu))
    if eur:
        x["src"].append(dict(u="https://eu.kef.com/collections/all", d=D, k="maker"))
        x["f"]["price_eu"] = {"v": eur, "u": "EUR", "c": "each" if r == "c" else "pair", "m": "EU", "s": 1}
spk("KEF", "LS50c Meta", "c", K + "ls50c-meta-center-channel", 85, "condition not stated on the page", 8, 3.5, 79, 28000, "±3 dB", [40, 100], usd(749.99, "each"))


def sub(brand, model, src, lo, hi, tol, rms, price=None, rc=None, inp=None, **kw):
    return add(brand, model, "sub", src, dict(fr={"v": [lo, hi], "u": "Hz", "c": tol} if lo else None, rms={"v": rms, "u": "W", "c": rc or "RMS"} if rms else None,
                                              inputs={"v": inp} if inp else None, price=price), **kw)


for m, h, lo, hi, tol, w, p, e in [("KC62", "kc62-subwoofer", 11, 200, "±3 dB", 1000, 1699.99, 1799), ("KC92", "kc92-subwoofer", 11, 200, "±3 dB", None, 2499.99, 2699),
                                   ("Kube 8 MIE", "kube-8-mie-subwoofer", 34, 140, "-6 dB", None, 499.99, 489), ("Kube 10 MIE", "kube-10-mie-subwoofer", 24, 140, "±3 dB", 300, 699.99, 599),
                                   ("Kube 12 MIE", "kube-12-mie-subwoofer", 22, 140, "±3 dB", None, 899.99, 679), ("Kube 15 MIE", "kube-15-mie-subwoofer", 20, 140, "±3 dB", None, 999.99, 899)]:
    x = sub("KEF", m, K + h, lo, hi, tol, w, usd(p, "each"), inp=["line", "speaker"])
    x["src"].append(dict(u="https://eu.kef.com/collections/all", d=D, k="maker"))
    x["f"]["price_eu"] = {"v": e, "u": "EUR", "c": "each", "m": "EU", "s": 1}


def active(brand, model, src, inp, fr=None, price=None, eur=None, **kw):
    x = add(brand, model, "active", src, dict(inputs={"v": inp}, fr={"v": fr[:2], "u": "Hz", "c": fr[2]} if fr else None, price=price), **kw)
    if eur:
        x["src"].append(dict(u="https://eu.kef.com/collections/all", d=D, k="maker"))
        x["f"]["price_eu"] = {"v": eur, "u": "EUR", "c": "pair", "m": "EU", "s": 1}
    return x


active("KEF", "LS60 Wireless", K + "ls60-wireless", ["earc", "optical", "coax", "line", "net"], (31, 24000, "±3 dB at 85 dB"), usd(5999.99, "pair"), 5499)["f"]["sub_out"] = {"v": 1}
active("KEF", "LS50 Wireless II", K + "ls50-wireless-2", ["earc", "optical", "coax", "aux", "net"], (45, 28000, "±3 dB at 85 dB"), usd(2199.99, "pair"), 2499)["f"]["sub_out"] = {"v": 1}
active("KEF", "LSX II", K + "lsx-2", ["arc", "optical", "usb", "aux", "net"], None, usd(1499.99, "pair"), 1450)["f"]["sub_out"] = {"v": 1}
active("KEF", "LSX II LT", K + "lsx-2-lt", ["arc", "optical", "usb", "net"], (54, 28000, "±3 dB at 85 dB"), usd(999.99, "pair"), 849)["f"]["sub_out"] = {"v": 1}

# ---------------------------------------------------------------- SVS
S, SC = "https://www.svsound.com/products/", "2.83 V / 1 m, full space, 300 Hz-3 kHz"
for m, h, r, s, z, lo, hi, a, p in [
    ("Prime Bookshelf", "prime-bookshelf", "b", 87, 8, 48, 25000, [20, 150], 349.99), ("Prime Satellite", "prime-satellite", "s", 85, 8, 69, 25000, [20, 150], 199.99),
    ("Prime Tower", "prime-tower", "t", 87, 8, 30, 25000, [20, 250], 699.99), ("Prime Pinnacle", "prime-pinnacle", "t", 88, 8, 29, 25000, [20, 300], 999.99),
    ("Prime Center", "prime-center", "c", 86, 8, 48, 25000, [20, 200], 449.99), ("Prime Elevation", "prime-elevation", "h", 87, 8, 55, 25000, [20, 150], 274.99),
    ("Ultra Bookshelf", "ultra-bookshelf", "b", 87, 8, 45, 32000, [20, 150], 399.99), ("Ultra Tower", "ultra-tower", "t", 88, 8, 28, 32000, [20, 300], 999.99),
    ("Ultra Center", "ultra-center", "c", 87, 8, 45, 32000, [20, 225], 699.99), ("Ultra Evolution Bookshelf", "ultra-evolution-bookshelf", "b", 87, 6, 40, 40000, [20, 150], 599.99),
    ("Ultra Evolution Tower", "ultra-evolution-tower", "t", 87, 6, 30, 40000, [20, 300], 1499.99), ("Ultra Evolution Pinnacle", "ultra-evolution-pinnacle", "t", 88, 6, 24, 40000, [20, 300], 2499.99),
    ("Ultra Evolution Center", "ultra-evolution-center", "c", 87, 6, 40, 40000, [20, 225], 799.99)]:
    spk("SVS", m, r, S + h, s, SC, z, None, lo, hi, "±3 dB", a, usd(p, "each"))
for m, h, lo, hi, tol, w, p, d in [("SB-1000 Pro", "sb-1000-pro-subwoofer", 20, 270, "±3 dB", 325, 599.99, None), ("PB-1000 Pro", "pb-1000-pro-subwoofer", 17, 260, "±3 dB", 325, 849.99, None),
                                ("SB-2000 Pro", "sb-2000-pro", 19, 240, "±3 dB", 550, 899.99, None), ("PB-2000 Pro", "pb-2000-pro", 16, None, "maker states extension to 16 Hz, tolerance not read", 550, 1199.99, None),
                                ("SB-3000", "sb-3000", 18, 270, "±3 dB", 800, 1099.99, None), ("PB-3000", "pb-3000", 16, 260, "±3 dB, standard mode", 800, 1499.99, None),
                                ("3000 Micro", "3000-micro-subwoofer", 23, 240, "±3 dB", 800, 699.99, None), ("SB-2000", "sb-2000", 19, 220, "±3 dB", 500, None, "prev"), ("PB-2000", "pb-2000", 17, 260, "±3 dB", None, None, "prev")]:
    sub("SVS", m, S + h, lo, hi, tol, None if w == 800 else w, usd(p, "each"), **({"old": True} if d else {}))
OUT["svs-pb-2000"]["not"], OUT["svs-pb-2000-pro"]["not"] = ["svs-pb-2000-pro"], ["svs-pb-2000"]
OUT["svs-sb-2000"]["not"], OUT["svs-sb-2000-pro"]["not"] = ["svs-sb-2000-pro"], ["svs-sb-2000"]

# ---------------------------------------------------------------- Polk
P = "https://www.polkaudio.com/en-us/product/home-speakers/"
ONE = "maker writes 1 W / 1 m, impedance not stated"
for m, h, r, s, sc, zmin, lo, hi, tol, a, p, pu in [
    ("Reserve R100", "bookshelf/reserve-r100/300028.html", "b", 86, V283, 3.6, 58, 39000, "-3 dB", [30, 150], 699, "pair"), ("Reserve R200", "bookshelf/reserve-r200/300029.html", "b", 86, V283, 3.8, 51, 38000, "-3 dB", [30, 200], 799, "pair"),
    ("Reserve R300", "center-channel/reserve-r300/300030.html", "c", 86.5, V283, 3.8, 65, 38000, "-3 dB", [30, 200], 499, "each"), ("Reserve R350", "center-channel/reserve-r350/300031.html", "c", 87, V283, 3.9, 75, 35000, "-3 dB", [25, 200], 649, "each"),
    ("Reserve R400", "center-channel/reserve-r400/300032.html", "c", 89, V283, 4.1, 48, 39000, "-3 dB", [20, 200], 699, "each"), ("Reserve R500", "floor-standing/reserve-r500/300033.html", "t", 87, V283, 3.9, 49, 36000, "-3 dB", [25, 200], 699, "each"),
    ("Reserve R600", "floor-standing/reserve-r600/300034.html", "t", 87.5, V283, 4.0, 43, 38000, "-3 dB", [25, 200], 899, "each"), ("Reserve R700", "floor-standing/reserve-r700/300035.html", "t", 88, V283, 3.6, 38, 38000, "-3 dB", [50, 300], 1199, "each"),
    ("Reserve R900", "height-modules/reserve-r900/300036.html", "h", 85.5, V283, 4.2, 70, 32000, "-3 dB", [45, 100], 599, "pair"),
    ("Signature Elite ES15", "bookshelf/signature-elite-es15/300363.html", "b", 85, V283, None, 44, 40000, "total range, tolerance not stated", [20, 100], 299, "pair"),
    ("Signature Elite ES20", "bookshelf/signature-elite-es20/300364.html", "b", 86, V283, None, 41, 40000, "total range, tolerance not stated", [20, 125], 399, "pair"),
    ("Signature Elite ES30", "center-channel/signature-elite-es30/300365.html", "c", 88, V283, None, 55, 40000, "total range, tolerance not stated", [20, 125], 299, "each"),
    ("Signature Elite ES35", "center-channel/signature-elite-es35/300366.html", "c", 89, V283, None, 68, 40000, "total range, tolerance not stated", None, 399, "each"),
    ("Signature Elite ES50", "floor-standing/signature-elite-es50/300367.html", "t", 88, V283, None, 38, 40000, "total range, tolerance not stated", None, 374, "each"),
    ("Signature Elite ES55", "floor-standing/signature-elite-es55/300368.html", "t", 89, V283, None, 33, 40000, "total range, tolerance not stated", [40, 200], 449, "each"),
    ("Signature Elite ES60", "floor-standing/signature-elite-es60/300369.html", "t", 90, V283, None, None, None, None, [50, 300], 599, "each"),
    ("Monitor XT15", "satellite-surround/monitor-xt15/300147.html", "s", 86, ONE, None, 48, 40000, "total range, tolerance not stated", None, 179, "pair"),
    ("Monitor XT20", "bookshelf/monitor-xt20/300151.html", "b", 87, ONE, None, 38, 40000, "total range, tolerance not stated", [30, 200], 279, "pair"),
    ("Monitor XT30", "center-channel/monitor-xt30/300150.html", "c", 89, ONE, None, 55, 40000, "total range, tolerance not stated", [30, 200], 179, "each"),
    ("Monitor XT60", "floor-standing/monitor-xt60/300146.html", "t", 86, ONE, None, 38, 40000, "total range, tolerance not stated", [25, 200], 229, "each"),
    ("Monitor XT70", "floor-standing/monitor-xt70/300145.html", "t", 89, ONE, None, 35, 40000, "total range, tolerance not stated", [25, 200], 349, "each"),
    ("Monitor XT90", "height-modules/monitor-xt90/300148.html", "h", 89, ONE, None, 94, 22000, "total range, tolerance not stated", [30, 100], 119, "pair"),
    ("T15", "bookshelf/t15/112508.html", "b", 89, ONE, None, 65, 20000, "-3 dB", [20, 100], 149, "pair")]:
    x = spk("Polk Audio", m, r, P + h, s, sc, None, zmin, lo, hi, tol, a, usd(p, pu))
    x["f"]["compat"] = {"v": [4, 8] if not m.startswith("Reserve") else [4, 6, 8], "u": "ohm", "c": "maker: works with amplifier outputs rated for these loads"}
for m, h, lo, tol, p in [("Signature Elite ES10", "signature-elite-es10/300884.html", 28, "-3 dB", 699), ("Signature Elite ES12", "signature-elite-es12/300885.html", 22, "-3 dB", 899),
                         ("PSW10", None, 40, "-3 dB", 249), ("Monitor XT12", "monitor-xt12/300414.html", None, None, 399)]:
    sub("Polk Audio", m, P + ("psw-10/112479.html" if m == "PSW10" else "subwoofers/" + h), lo, {"PSW10": 160}.get(m, 250) if lo else None, tol, None, usd(p, "each"))

# ---------------------------------------------------------------- ELAC
E = "https://elac.com/"
for m, h, r, s, z, zmin, lo, hi, tol, a in [
    ("Debut 3.0 DB53", "db53", "b", 86.5, 6, None, 48, 38000, "-6 dB", [20, 120]), ("Debut 3.0 DB63", "db63", "b", 87, 6, None, 42, 38000, "-6 dB", [20, 140]),
    ("Debut 3.0 DF53", "df53", "t", 87.5, 6, None, 38, 38000, "-6 dB", [30, 150]), ("Debut 3.0 DF63", "df63", "t", 87.5, 6, None, 31, 38000, "-6 dB", [30, 180]),
    ("Debut 3.0 DC53", "dc53", "c", 87.5, 6, None, 57, 38000, "-6 dB", None), ("Debut 3.0 DC63", "dc63", "c", 87.5, 6, None, 50, 38000, "-6 dB", [30, 140]),
    ("Debut 3.0 DA43", "da43", "h", 84, 6, 4.4, 73, 38000, None, [20, 120]), ("Debut 2.0 B5.2", "db52", "b", 86, 6, None, None, None, None, None), ("Debut 2.0 B6.2", "db62", "b", 87, 6, None, None, None, None, None),
    ("Debut 2.0 F5.2", "df52", "t", 86, 6, None, None, None, None, None), ("Debut 2.0 F6.2", "df62", "t", 87, 6, None, None, None, None, None),
    ("Debut 2.0 C5.2", "dc52", "c", 87, 8, None, None, None, None, None), ("Debut 2.0 C6.2", "dc62", "c", 88, 8, None, None, None, None, None), ("Debut 2.0 A4.2", "da42", "h", 85, 6, None, 180, 20000, None, None),
    ("Uni-Fi 2.0 UB52", "ub52", "b", 85, 6, None, 46, 35000, None, None), ("Uni-Fi 2.0 UF52", "uf52", "t", 85, 6, None, 42, 35000, None, None), ("Uni-Fi 2.0 UC52", "uc52", "c", 85, 6, None, 48, 35000, None, None),
    ("Debut Reference DBR62", "dbr62", "b", 86, 6, None, 44, 35000, None, None), ("Debut Reference DFR52", "dfr52", "t", 87, 6, None, 42, 35000, None, None), ("Debut Reference DCR52", "dcr52", "c", 87, 8, None, 55, 35000, None, None),
    ("Debut Reference 3.0 DBR63", "dbr63", "b", 86.5, 6, None, None, None, None, [20, 140]), ("Debut Reference 3.0 DFR53", "dfr53", "t", 87, 6, None, None, None, None, [30, 150]), ("Debut Reference 3.0 DCR53", "dcr53", "c", 87.5, 6, None, None, None, None, [30, 120]),
    ("Vela 2.0 VBS 403.2", "vbs403-2", "b", 86, 4, 3.2, 41, 50000, "IEC 268-5", [40, 200]), ("Vela 2.0 VFS 407.2", "vfs407-2", "t", 88, 4, 3.2, 30, 50000, "IEC 268-5", [40, 300]),
    ("Carina BS243.4", "bs2434", "b", 85, 6, 4.8, 46, 30000, "IEC 268-5", [30, 150]), ("Carina FS247.4", "fs2474", "t", 87, 6, 4.8, 34, 30000, "IEC 268-5", [30, 250])]:
    spk("ELAC", m, r, E + h, s, V283, z, zmin, lo, hi, tol or ("tolerance not stated" if lo else None), a)
for m, h, lo, hi, tol, w, inp in [("Debut 3.0 DS103", "ds103-bk", 31, 150, "-3 dB", 100, ["lfe", "line", "speaker"]), ("Debut 3.0 DS123", "ds123-bk", 28, 150, "-3 dB", 200, ["lfe", "line", "speaker"]), ("Debut 3.0 DS153", "ds153-bk", 31, 150, "-3 dB", 300, ["lfe", "line", "speaker"]),
                                  ("Varro PS250", "ps250", 27, 150, "anechoic", 250, ["line"]), ("Varro PS350", "ps350", 24, 150, "anechoic", 350, ["line"]), ("Varro DS1000", "ds1000", 18, 150, "anechoic", 1000, ["line"]), ("Varro DS1200", "ds1200", 17, 150, "anechoic", 1200, ["line"])]:
    sub("ELAC", m, E + h, lo, hi, tol, w, inp=inp)
active("ELAC", "Debut ConneX DCB41", E + "dcb41", ["arc", "phono", "line"], (66, 25000, "anechoic"))

# ---------------------------------------------------------------- Wharfedale: sens, znom, zmin, ±3 dB low, -6 dB low, amp
W = "https://www.wharfedale.co.uk/products/"
for m, h, r, s, z, zm, lo, lo6, a in [
    ("Diamond 12.0i", "diamond-12-0i", "b", 87, 8, 4.0, 70, 65, [20, 60]), ("Diamond 12.1i", "diamond-12-1i", "b", 88, 8, 4.0, 65, 60, [20, 100]), ("Diamond 12.2i", "diamond-12-2i", "b", 88, 8, 4.0, 50, 43, [20, 120]),
    ("Diamond 12.3i", "diamond-12-3i", "t", 89, 8, 5.0, 45, 40, [30, 150]), ("Diamond 12.4i", "diamond-12-4i", "t", 89, 8, 5.0, 40, 35, [30, 200]), ("Diamond 12.Ci", "diamond-12-ci", "c", 90, 8, 4.0, None, 80, None),
    ("Evo5.1", "evo-5-1", "b", 87, 4, 3.4, 56, 46, [25, 100]), ("Evo5.2", "evo-5-2", "b", 88, 4, 3.2, 44, 38, [25, 120]), ("Evo5.3", "evo-5-3", "t", 88, 4, 3.5, 46, 40, [25, 150]), ("Evo5.4", "evo-5-4", "t", 90, 4, 4.3, 42, 36, [30, 200]), ("Evo5.C", "evo-5-c", "c", 89, 4, 4.1, None, 49, None),
    ("Denton 85", "denton-85", "b", 88, None, 3.8, 45, 40, [20, 120]), ("Super Denton", "super-denton", "b", 87, 6, 3.4, 52, 40, [25, 120]), ("Linton", "linton", "b", 90, 6, 3.5, 40, 35, [25, 200]), ("Super Linton", "super-linton", "b", 90, 6, 3.9, 39, 32, [25, 200]),
    ("Aston", "aston", "b", 86, 4, 3.9, 55, 44, [25, 100]), ("Dovedale", "dovedale", "t", 89, 6, 3.6, 36, 25, [25, 250]), ("Heritage Centre", "heritage-centre", "c", 90, 6, 4.0, 54, 47, [25, 150]),
    ("Aura 1", "aura-1", "b", 86, 6, 4.1, 48, 44, [25, 100]), ("Aura 2", "aura-2", "b", 88, 6, 3.5, 42, 33, [25, 150]), ("Aura 3", "aura-3", "t", 88, 6, 3.1, 39, 28, [25, 150]),
    ("Elysian 1", "elysian-1", "b", 89, 4, 3.8, 49, 44, [25, 175]), ("Elysian 2", "elysian-2", "b", 89, 4, 3.6, 35, 28, [25, 250]), ("Elysian 4", "elysian-4", "t", 92, 4, 3.2, 30, 24, [15, 250]),
    ("Crystal 4.1", "crystal-4-1", "b", 86, 8, 4.3, 75, 70, [20, 60]), ("Crystal 4.2", "crystal-4-2", "b", 88, 8, 4.4, 60, 55, [20, 100]), ("Crystal 4.3", "crystal-4-3", "t", 88, 8, 3.7, 50, 45, [25, 120])]:
    x = spk("Wharfedale", m, r, W + h, s, "2.0 V / 1 m" if m in ("Linton", "Denton 85") else V283, z, zm, lo, None, "±3 dB", a)
    x["f"]["f6"] = {"v": lo6, "u": "Hz", "c": "-6 dB"}
    if m == "Crystal 4.2":
        x["f"]["znom"].update(st="typo", c="page prints 80 ohm; read as 8, like its sister models")
for m, h, lo, w in [("SW-10", "sw-10", 40, 200), ("SW-12", "sw-12", 35, 300), ("SW-15", "sw-15", 30, 400), ("WH-D10", "wh-d10", 35, 150), ("WH-S10E", "wh-s10e", 35, 150)]:
    sub("Wharfedale", m, W + h, lo, 150 if m == "WH-D10" else 120, "±3 dB", w, inp=["line"])

# ---------------------------------------------------------------- Monitor Audio
M = "https://www.monitoraudio.com/en/product-ranges/"
for m, h, r, s, z, zm, room, a in [
    ("Bronze 50 7G", "bronze-series-7g/bronze-50-7g/", "b", 86, 8, 4.0, 41, [50, 200]), ("Bronze 300 7G", "bronze-series-7g/bronze-300-7g/", "t", 88, 8, 4.4, 34, [75, 300]), ("Bronze Centre 7G", "bronze-series-7g/bronze-centre-7g/", "c", 88, 8, 4.3, 50, [60, 140]),
    ("Bronze On-Wall 7G", "bronze-series-7g/bronze-on-wall-7g/", "w", 88, 8, 4.7, 42, [50, 200]), ("Bronze AMS 7G", "bronze-series-7g/bronze-ams-7g/", "h", 86, 8, 3.7, 83, [30, 120]),
    ("Silver 50 8G", "silver-series-8g/silver-50-8g/", "b", 86.5, 8, 3.8, 43, [50, 200]), ("Silver 100 8G", "silver-series-8g/silver-100-8g/", "b", 87, 8, 3.7, 33, [100, 400]), ("Silver 300 8G", "silver-series-8g/silver-300-8g/", "t", 88, 8, 3.9, 30, [100, 400]),
    ("Silver 500 8G", "silver-series-8g/silver-500-8g/", "t", 90, 8, 3.6, 28, [125, 500]), ("Silver Centre 8G", "silver-series-8g/silver-centre-8g/", "c", 89, 8, 4.0, 66, [100, 400]), ("Silver AMS 8G", "silver-series-8g/silver-ams-8g/", "h", 85.5, 8, 3.5, 82, [30, 120]),
    ("Gold 50 6G", "gold-series-6g/gold-50-6g/", "b", 85, 4, 4.0, 44, [130, 300]), ("Gold 100 6G", "gold-series-6g/gold-100-6g/", "b", 86.5, 4, 3.9, 32, [130, 500]), ("Gold 300 6G", "gold-series-6g/gold-300-6g/", "t", 87, 4, 3.9, 28, [130, 500]),
    ("Gold 500 6G", "gold-series-6g/gold-500-6g/", "t", 88.5, 4, 4.0, 25, [130, 600]), ("Gold C250 6G", "gold-series-6g/gold-c250-6g/", "c", 87.5, 4, 3.9, 54, [130, 500])]:
    spk("Monitor Audio", m, r, M + h, s, "2.83 V / 1 m, free field", z, zm, room, 60000 if "6G" in m else 35000 if "8G" in m else 30000, "-6 dB, in-room", a)
for m, h, lo, w, tol in [("Vestra W10", "vestra-subwoofer-series/vestra-w10/", 19, 250, "-6 dB, in-room"), ("Vestra W12", "vestra-subwoofer-series/vestra-w12/", 17, 500, "-6 dB, in-room"), ("Vestra W15", "vestra-subwoofer-series/vestra-w15/", 17, 500, "-6 dB, in-room"),
                         ("Anthra W10", "anthra-subwoofer-series/anthra-w10/", 17, 450, "-6 dB"), ("Anthra W12", "anthra-subwoofer-series/anthra-w12/", 16, 1325, "-6 dB"), ("Anthra W15", "anthra-subwoofer-series/anthra-w15/", 16, 2500, "-6 dB")]:
    sub("Monitor Audio", m, M + h, lo, 200, tol, w, rc="maker's amplifier rating" if "Vestra" in m else "short-term rating", inp=["line"])

# ---------------------------------------------------------------- JBL
J = "https://www.jbl.com/"
for m, h, r, s, z, lo, hi, tol, a, p, eur in [
    ("Stage 240B", "Stage-240B.html", "b", 85, 6, 53, 25000, "±6 dB", [20, 125], 229.95, 375), ("Stage 250B", "Stage-250B.html", "b", 86, 6, 50, 25000, "±6 dB", [20, 150], 299.95, 475), ("Stage 260F", "Stage-260F.html", "t", 90, 6, 40, 25000, "±6 dB", [20, 225], 379.95, 599),
    ("Stage 280F", "Stage-280F.html", "t", 91, 6, 33, 25000, "±6 dB", [20, 225], 449.95, 699), ("Stage A130", "STAGE+A130.html", "b", 86, 6, 55, 40000, "tolerance not stated", [20, 125], None, None), ("Stage A170", "STAGE+A170.html", "t", 89, 6, 44, 40000, "tolerance not stated", [20, 200], None, None),
    ("Stage A180", "STAGE+A180.html", "t", 90, 6, 40, 40000, "tolerance not stated", [20, 225], None, None), ("Stage A190", "STAGE+A190.html", "t", 91, 6, 36, 40000, "tolerance not stated", [20, 225], None, None),
    ("Studio 620", "JBL+STUDIO+620.html", "b", 84, 6, 50, 40000, "tolerance not stated", None, None, None), ("Studio 630", "JBL+STUDIO+630.html", "b", 85, 6, 45, 40000, "tolerance not stated", None, None, None), ("Studio 698", "JBL+STUDIO+698.html", "t", 90, 6, 36, 40000, "tolerance not stated", None, None, None),
    ("Studio 625C", "JBL+STUDIO+625C.html", "c", 85, 6, 64, 40000, "tolerance not stated", None, None, None), ("Studio 665C", "JBL+STUDIO+665C.html", "c", 90, 6, 58, 40000, "tolerance not stated", None, None, None), ("L100 Classic MkII", "L100-MK2.html", "b", 90, 4, 40, 40000, "tolerance not stated", [25, 200], None, None)]:
    x = spk("JBL", m, r, J + h, s, V283, z, None, lo, hi, tol, a, {**usd(p, "not stated on the page")} if p else None)
    if eur:
        x["src"].append(dict(u="https://www.jbl.es/" + h, d=D, k="maker"))
        x["f"]["price_eu"] = {"v": eur, "u": "EUR", "c": "not stated on the page", "m": "ES", "s": 1}
sub("JBL", "Stage A100P", J + "STAGE+A100P.html", 35, 150, "tolerance not stated", 150)
sub("JBL", "Stage A120P", J + "STAGE+A120P.html", 32, 150, "tolerance not stated", 250)


def bar(brand, model, src, ch, inp, subw=None, price=None, kind="maker", eur=None, **kw):
    x = add(brand, model, "soundbar", src, dict(channels={"v": ch} if ch else None, inputs={"v": inp}, sub={"v": subw} if subw else None, price=price), kind=kind, **kw)
    if eur:
        x["src"].append(dict(u=src.replace("jbl.com", "jbl.es"), d=D, k="maker"))
        x["f"]["price_eu"] = {"v": eur, "u": "EUR", "c": "each", "m": "ES", "s": 1}
    return x


bar("JBL", "Bar 300MK2", J + "BAR-300MK2.html", None, ["earc", "hdmi"], "built-in", usd(427.45, "each"), eur=429.99)
bar("JBL", "Bar 700MK2", J + "BAR-700MK2.html", "7.1", ["earc", "hdmi", "optical", "bt"], "wireless", usd(699.95, "each"))
bar("JBL", "Bar 1000MK2", J + "BAR-1000MK2.html", "7.1.4", ["earc", "hdmi", "optical", "bt"], "wireless", usd(899.95, "each"), eur=1249.99)
bar("JBL", "Bar 1300XMK2", J + "BAR-1300XMK2.html", None, ["earc", "hdmi"], "wireless", usd(1349.95, "each"))
bar("JBL", "Bar 2.1 Deep Bass MK2", J + "Bar-2-1-Deep-Bass-MK2.html", "2.1", ["arc", "hdmi", "optical", "bt"], "wireless", usd(279.95, "each"))
bar("JBL", "Bar 2.0 All-in-One MK2", J + "BAR-2-0-ALL-IN-ONE-MK2.html", "2.0", ["arc", "optical", "bt"], None, usd(159.95, "each"), eur=199.99)
bar("JBL", "Cinema SB550", J + "SB550.html", "3.1", ["arc", "optical", "bt"], "wireless", usd(159.99, "each"))
SO = "https://support.sonos.com/s/article/1920"
bar("Sonos", "Beam (Gen 2)", "https://www.sonos.com/en-us/guides/beam", None, ["earc", "optical_adapter", "net"], None)
bar("Sonos", "Arc", SO, None, ["arc", "optical_adapter", "net"], None)
bar("Sonos", "Arc Ultra", SO, None, ["arc", "optical_adapter_sold_separately", "net"], None)
bar("Sonos", "Ray", SO, None, ["optical", "net"], None)
bar("Samsung", "HW-Q990D", "https://www.samsung.com/au/business/audio-devices/soundbar/q990d-black-hw-q990d-xy", "11.1.4", ["earc", "hdmi", "optical", "bt"], "wireless")
bar("Samsung", "HW-Q990B", "https://images.samsung.com/is/content/samsung/assets/au/audio-devices/soundbar-product-specs/Q990B-product-specs.pdf", "11.1.4", ["earc", "hdmi", "optical", "bt"], "wireless")
bar("Samsung", "HW-Q800D", "https://www.soundguys.com/product/samsung-hw-q800d/", None, ["earc", "hdmi", "optical", "bt"], None, kind="press")
bar("Sony", "HT-S2000", "https://helpguide.sony.net/ht/2079/v1/en/contents/TP1000843232.html", "3.1", ["earc", "optical", "bt"], "built-in")
bar("Sony", "BRAVIA Theater Bar 8 (HT-A8000)", "https://www.sony.ca/en/electronics/support/sound-bars-home-theater-systems-sound-bars-surround-speakers/ht-a8000/specifications", None, ["earc", "hdmi", "bt"], None)
bar("Sony", "BRAVIA Theater Bar 9 (HT-A9000)", "https://www.sony.com.tw/en/home-theatre-sound-bars/products/bravia-theatre-bar-9/spec", None, ["earc", "hdmi"], None)
bar("Sony", "HT-A7000", "https://www.sony.co.in/electronics/sound-bars/ht-a7000-series/specifications", None, ["earc", "hdmi", "optical", "aux", "bt"], "built-in")
bar("Bose", "Smart Ultra Soundbar", "https://www.bose.com/p/home-theater/bose-smart-ultra-soundbar/SUSB-SOUNDBAR.html", None, ["earc", "optical", "bt"], None, usd(699, "each"))


def tv(brand, model, src, out, kind="maker", **kw):
    return add(brand, model, "tv", src, dict(outputs={"v": out}), kind=kind, **kw)


tv("LG", "OLED C1 (2021)", "https://lg.com/us/tvs/lg-oled48c1pub-oled-4k-tv", ["earc", "optical", "headphone"], old=True)
tv("LG", "OLED C2 (2022)", "https://mobilecontent.costco.com/live/resource/img/static-us-pdf/9765032_Spec_Sheet.pdf", ["earc"], old=True)["note"] = "the source text was cut before the optical output line"
tv("LG", "OLED C4 (2024)", "https://www.lg.com/ca_en/tv-soundbars/oled/oled65c4pua/", ["earc", "optical"])

# ---------------------------------------------------------------- AV receivers
DN = "https://www.denon.com/en-us/product/"
C8, C6 = "8 ohm, 20 Hz-20 kHz, 2 channels driven", "6 ohm, 1 kHz, 0.7% THD, 2 channels driven"


def avr(brand, model, src, amps, w8, w6=None, proc=None, eq=None, pre=None, subs=None, inp=("earc", "phono", "line"), price=None, c8=None, **kw):
    return add(brand, model, "avr", src, dict(amps={"v": amps} if amps else None, w8={"v": w8, "u": "W", "c": c8 or C8} if w8 else None, w6={"v": w6, "u": "W", "c": C6} if w6 else None, proc={"v": proc} if proc else None,
                                              eq={"v": eq} if eq else None, pre={"v": pre} if pre else None, subs={"v": subs} if subs else None, inputs={"v": list(inp)}, price=price), **kw)


XT32, XT, MQ = ["Audyssey MultEQ XT32"], ["Audyssey MultEQ XT"], ["Audyssey MultEQ"]
DP = ["Dirac Live (paid upgrade)"]
I = ("earc", "phono", "optical", "line")
avr("Denon", "AVR-X4700H", DN + "archive-av-receivers/avrx4700h/300019-01-00-101.html", 9, 125, 165, "11.2", XT32, "11.2", 2, I, None, old=True)
avr("Denon", "AVR-X3800H", DN + "av-receivers/avr-x3800h/300609.html", 9, 105, 135, "11.4", XT32 + DP, "11.4", 4, I, usd(1399, "each"))
avr("Denon", "AVR-X3900H", DN + "x-series-av-receivers/avr-x3900h/301129.html", 9, 105, None, "11.4", DP, None, 4, I, usd(1599, "each"), c8="maker's headline figure")
avr("Denon", "AVR-X4800H", DN + "av-receivers/avr-x4800h/300608.html", 9, 125, 165, "11.4", XT32 + DP, "11.4", 4, I, usd(2519, "each"))
avr("Denon", "AVR-X6800H", DN + "av-receivers/avr-x6800h/300794.html", 11, 140, 175, None, XT32 + DP, "13.4", 4, I, usd(3799, "each"))
avr("Denon", "AVR-A10H", DN + "av-receivers/avr-a10h/300996.html", 13, 150, None, None, XT32 + DP, None, 4, I, usd(5199, "each"), c8="maker's headline figure")
avr("Denon", "AVR-A1H", DN + "av-receivers/avr-a1h/300585.html", 15, 150, 190, "15.4", XT32 + DP, "17.4", 4, I, usd(7199, "each"))
avr("Denon", "AVR-X2800H", DN + "av-receivers/avr-x2800h/300610.html", 7, 95, 125, "7.1", XT, "0.2", 2, I, usd(899, "each"))
avr("Denon", "AVR-X2900H", DN + "x-series-av-receivers/avr-x2900h/301131.html", 7, 95, None, "7.1", XT + DP, None, 2, I, usd(1349, "each"), c8="maker's headline figure")
avr("Denon", "AVR-X1800H", DN + "av-receivers/avr-x1800h/300773.html", 7, 80, 120, None, XT, "0.2", 2, I, usd(849, "each"))["f"]["pre"].update(st="derived", c="two subwoofer outputs listed; no speaker pre-outs listed")
avr("Denon", "AVR-S980H", DN + "av-receivers/avr-s980h/301130.html", 7, 90, 125, "7.1", MQ, "0.2", 2, I, usd(799, "each"))
avr("Denon", "AVR-S970H", DN + "av-receivers/avr-s970h/300612.html", 7, 90, 125, "7.1", MQ, "0.2", 2, I, usd(949, "each"))
avr("Denon", "AVR-S770H", DN + "av-receivers/avr-s770h/300777.html", 7, 75, 110, None, MQ, None, 2, I, usd(749, "each"))
avr("Denon", "AVR-S760H", DN + "av-receivers/avr-s760h/300392.html", 7, 75, 110, "7.1", None, "0.2", 2, I, None, old=True)
avr("Denon", "AVR-S670H", DN + "av-receivers/avr-s670h/300778.html", 5, 75, 100, None, MQ, None, 2, I, usd(649, "each"))
avr("Denon", "AVR-S570BT", DN + "av-receivers/avr-s570bt/300614.html", 5, 70, 90, "5.1", None, "0.2", 2, ("earc", "line"), usd(449, "each"))
MZ = "https://www.marantz.com/en-us/product/"
for m, h, a, w, pr, eq, sb, p, w6 in [("Cinema 30", "av-receivers/cinema-30/300796.html", None, 140, "13.4", XT32 + DP, 4, 4800, None), ("Cinema 40", "av-receivers/cinema-40/300615.html", None, 125, "11.4", XT32 + DP, 4, 3800, None),
                                  ("Cinema 50", "av-receivers/cinema-50/300616.html", None, 110, "11.4", XT32 + DP, 4, 2499, None), ("Cinema 50 Series 2", "av-receivers/cinema-50-s2/301132.html", 9, 110, "11.4", XT32 + DP, 4, 3000, None),
                                  ("Cinema 60", "av-receivers/cinema-60/300617.html", None, 100, "7.1", MQ, 2, 1399, 140), ("Cinema 60 Series 2", "av-receivers/cinema-60-s2/301133.html", 7, 100, "7.1", MQ, 2, 2000, None),
                                  ("Cinema 70s", "av-receivers/cinema-70s/300619.html", None, 50, "7.1", MQ, 2, 999, 70), ("Cinema 70s Series 2", "av-receivers/cinema-70s-s2/301134.html", 7, 50, "7.1", MQ, 2, 1500, None), ("NR1510", "av-receivers/nr1510/137270.html", None, 50, "5.1", MQ, 2, 700, None)]:
    x = avr("Marantz", m, MZ + h, a, w, w6, pr, eq, None, sb, I if m != "NR1510" else ("arc", "phono", "optical", "line"), usd(p, "each"), c8=C8 if w6 else "maker's rated output, condition not read")
YA = "https://usa.yamaha.com/audio/home-audio/products/av-receivers-amps/"
Y8 = "8 ohm, 20 Hz-20 kHz, 0.06% THD, 2 channels driven"
for m, a, w, c, pre, sb in [("RX-A8A", 11, 150, Y8, "11.2", 2), ("RX-A6A", 9, 150, Y8, "11.2", 2), ("RX-A4A", 7, 110, Y8, "7.2", 2), ("RX-A2A", 7, 100, Y8, "2.2", 2), ("RX-V6A", 7, 100, Y8, "2.2", 2), ("RX-V4A", 5, None, None, "0.2", 2), ("RX-V385", 5, None, None, "0.1", 1)]:
    x = avr("Yamaha", m, YA + m.lower() + "/specs.html", a, w, None, None, ["YPAO"], pre, sb, I if m not in ("RX-V4A", "RX-V385") else ("earc", "optical", "line"), c8=c)
    if not w:
        x["f"]["w6"] = {"v": 80 if m == "RX-V4A" else 100, "u": "W", "c": "6 ohm, 20 Hz-20 kHz, 0.06% THD, 2 channels driven" if m == "RX-V4A" else "6 ohm, 1 kHz, 0.9% THD, ONE channel driven"}
AN = "https://www.anthemav.com/"
for m, h, a, w, pr in [("MRX 540 8K", "mrx-540-8k", 5, 100, "7.2"), ("MRX 740 8K", "mrx-740-8k", 7, 140, "11.2"), ("MRX 1140 8K", "mrx-1140-8k", 11, 140, "15.2")]:
    avr("Anthem", m, AN + h, a, w, None, pr, ["ARC Genesis"], pr, None, ("earc", "line"), c8="8 ohm, maker's headline figure")
avr("Pioneer", "Elite VSX-LX305", "https://www.henleyaudio.co.uk/Media/downloads/products/PIOHVSXLX305/PIOHVSXLX305_Product%20Info%20Sheet.pdf", 9, 100, None, None, ["MCACC", "Dirac Live"], "0.2", 2, ("earc", "phono", "optical", "line"), c8="8 ohm, 20 Hz-20 kHz, 0.08% THD, 2 channels driven", kind="distributor")
avr("Pioneer", "Elite VSX-LX505", "https://soundandvision.com/content/pioneer-vsx-lx505-elite-92-channel-av-receiver-review", 9, 120, None, "11.2", ["MCACC", "Dirac Live"], None, None, ("earc", "line"), c8="8 ohm, 20 Hz-20 kHz, 0.08% THD, 2 channels driven", kind="press")

# ---------------------------------------------------------------- stereo amplifiers


def amp(brand, model, src, w8, w4, inp, out=(), price=None, c=None, kind="maker", d=None, **kw):
    x = add(brand, model, "amp", src, dict(w8={"v": w8, "u": "W", "c": c or "8 ohm, maker's rating"} if w8 else None, w4={"v": w4, "u": "W", "c": (c or "4 ohm, maker's rating").replace("8 ohm", "4 ohm")} if w4 else None,
                                           inputs={"v": list(inp)}, outputs={"v": list(out)}, price=price), kind=kind, **kw)
    if d:
        x["src"][0]["d"] = d
    return x


VT = "https://www.vincent-tac.de/en/product-types/integrated-amplifiers/"
R = "8 ohm, RMS"
amp("Vincent", "SV-237MK", "https://www.vincent-tac.de/en/product-lines/tubeline/sv-237mk.html", 150, 250, ["line", "optical", "coax", "bt"], ["pre", "rec"], c=R, old=True)["f"]["classa"] = {"v": 10, "u": "W", "c": "class A, 8 ohm"}
amp("Vincent", "SV-237MKII", VT + "sv-237mkii.html", 150, 250, ["line", "optical", "coax", "bt"], ["pre", "rec"], c=R)
OUT["vincent-sv-237mk"]["note"] = "the maker's SV-237MK page prints the same table as the MKII page and links the MKII manual"
OUT["vincent-sv-237mk"]["not"], OUT["vincent-sv-237mkii"]["not"] = ["vincent-sv-237mkii"], ["vincent-sv-237mk"]
amp("Vincent", "SV-500MK", VT + "sv-500mk.html", 50, 80, ["line", "optical", "coax", "bt", "arc"], ["pre", "rec"], c=R)
amp("Vincent", "SV-737MK", VT + "sv-737mk.html", 180, 300, ["line", "optical", "coax", "bt", "arc", "main_in"], ["pre", "rec"], c=R)
amp("Vincent", "SV-228", VT + "sv-228.html", 100, 180, ["line", "optical", "coax", "bt", "main_in"], ["pre", "rec"], c=R)
amp("Vincent", "SV-200", VT + "sv-200.html", 25, 35, ["line", "optical", "coax"], ["pre", "rec"], c=R)
N = "https://nadelectronics.com/products/"
F = "8 ohm, 20 Hz-20 kHz, both channels driven"
amp("NAD", "C 3050", N + "c-3050-stereophonic-amplifier", 100, 100, ["line", "phono"], ["pre"], c=F)
amp("NAD", "C 700", N + "c-700-bluos-streaming-amplifier", 80, 80, ["line", "net"], ["sub"], c=F)
amp("NAD", "C 379", N + "c-379-hybrid-digital-dac-amplifier", 80, None, ["line", "phono", "earc"], ["pre"], c=F)
amp("NAD", "C 389", N + "c-389-hybrid-digital-dac-amplifier", 130, 130, ["line", "phono", "earc"], ["pre"], c=F)
amp("NAD", "C 399", N + "c-399-hybrid-digital-dac-amplifier", 180, 180, ["line", "phono", "earc"], [], c=F)
amp("NAD", "D 3045", N + "d-3045-hybrid-digital-dac-amplifier", 60, 60, ["line"], ["pre"], c=F)
amp("NAD", "M10 V2", N + "m10-v2-bluos-streaming-amplifier", 100, 100, ["line", "net"], [], c=F)
amp("NAD", "M33", N + "m33-bluos-streaming-dac-amplifier", 200, 380, ["line", "net"], [], c="8 ohm, maker's rating")["f"]["eq"] = {"v": ["Dirac Live"]}
RO = "https://www.rotel.com/product/"
for m, h, w8, w4 in [("A10", "a10", 40, None), ("A10MKII", "a10mkii", None, 60), ("A12", "a12", 60, None), ("A12MKII", "a12mkii", 60, None), ("A14", "a14", 80, None), ("A14MKII", "a14mkii", 80, None), ("RA-1572MKII", "ra-1572mkii", 120, None), ("RA-1592MKII", "ra-1592mkii", 200, None), ("DX-5", "DX-5", 25, None)]:
    amp("Rotel", m, RO + h, w8, w4, ["line"] + ([] if m == "DX-5" else ["phono"]), ["sub"] if m == "DX-5" else [], c="8 ohm, continuous")
CA = "https://www.cambridgeaudio.com/usa/en/products/hi-fi/"
amp("Cambridge Audio", "AXA25", CA + "ax/axa25", 25, None, ["line"], [])
amp("Cambridge Audio", "AXA35", CA + "ax/axa35", 35, None, ["line", "phono"], [])
amp("Cambridge Audio", "AXR100", CA + "ax/axr100", 100, None, ["line"], [])
amp("Cambridge Audio", "CXA81 Mk II", CA + "cx/cxa81-mkii", 80, 120, ["line", "xlr", "optical"], [], c=R)
amp("Cambridge Audio", "EXA100", CA + "ex/exa100", 100, 155, ["line", "xlr", "optical", "coax"], [], c=R)
amp("Cambridge Audio", "Evo 75", CA + "evo/evo-75", 75, None, ["line", "net"], ["pre", "sub"])
amp("Cambridge Audio", "Evo 150", CA + "evo/evo-150", 150, None, ["line", "xlr", "phono", "optical", "coax", "arc", "net"], ["pre", "sub"])["f"]["outputs"].update(c="outputs read on the Evo 150 SE page", st="derived")
amp("Cambridge Audio", "Evo 150 SE", CA + "evo/evo-150-se", 150, None, ["line", "xlr", "phono", "optical", "net"], ["pre", "sub"])
AL = "https://www.audiolab.co.uk/products/"
T1 = "8 ohm, THD below 1%"
amp("Audiolab", "3000A", AL + "3000a", 35, 55, ["line"], ["pre"], c=T1)
amp("Audiolab", "6000A", AL + "6000a", 50, 75, ["line", "phono"], [], c=T1)
amp("Audiolab", "6000A MkII", AL + "6000a-mkii", 50, 75, ["line", "phono", "arc", "bt"], [], c=T1)
amp("Audiolab", "6000A Play", AL + "6000a-play", 50, 75, ["line", "phono", "optical", "bt", "main_in"], ["pre"], c=T1)
amp("Audiolab", "7000A", AL + "7000a", 70, 110, ["line", "phono", "arc"], [], c=T1)
amp("Audiolab", "8300A", AL + "8300a", 75, 115, ["line", "phono", "xlr"], [], c="8 ohm, RMS")
amp("Audiolab", "9000A", AL + "9000a", 100, 160, ["line", "phono", "optical"], [], c=T1)
amp("Audiolab", "Omnia", AL + "omnia", 50, 75, ["line", "phono", "net"], [], c=T1)
amp("Denon", "PMA-600NE", DN + "amplifiers/pma-600ne/137281.html", 45, None, ["line", "phono"], ["sub"], usd(599, "each"))["f"].pop("outputs")
amp("Denon", "PMA-900HNE", DN + "amplifiers/pma-900hne/300513.html", 50, None, ["line", "phono", "optical", "coax", "net"], ["sub"], usd(1049, "each"))["f"].pop("outputs")
amp("Denon", "PMA-1700NE", DN + "amplifiers/pma-1700ne/300597.html", 70, None, ["line", "phono", "usb"], [], usd(2299, "each"))
amp("Denon", "DRA-900H", DN + "av-receivers/dra-900h/300788.html", 100, None, ["line", "phono", "optical", "earc", "net"], ["pre", "sub"], usd(799, "each"), c="8 ohm, 20 Hz-20 kHz, 0.08% THD")
amp("Marantz", "PM6007", MZ + "amplifiers/pm6007/300022.html", 45, None, ["line", "phono"], [])
amp("Marantz", "Stereo 70s", MZ + "amplifiers/stereo-70s/300789.html", 75, None, ["line", "phono", "arc", "net"], ["sub"], usd(1200, "each"))
amp("Marantz", "Model 50", MZ + "amplifiers/model50/300855.html", 70, None, ["line", "phono", "main_in"], ["pre", "sub"], usd(2000, "each"))
amp("Marantz", "Model 60n", MZ + "amplifiers/model-60n/301009.html", 60, None, ["line", "phono", "arc", "net"], [], usd(1600, "each"))
amp("Marantz", "Model M1", MZ + "amplifiers/model-m1/300836.html", 100, 125, ["line", "earc", "net"], ["sub"], usd(1000, "each"))
BL = "https://www.bluesound.com/products/"
amp("Bluesound", "POWERNODE", BL + "powernode", 100, None, ["earc", "net"], ["sub"])
amp("Bluesound", "POWERNODE EDGE", BL + "powernode-edge", 40, None, ["earc", "net"], ["sub"])["f"]["outputs"].update(st="derived", c="page describes adding a subwoofer; connector not read")
PJ = "https://www.project-audio.com/en/product/"
amp("Pro-Ject", "MaiA S3", PJ + "maia-s3/", 23, 40, ["line", "phono"], [], c="8 ohm, 1% THD")
amp("Pro-Ject", "Stereo Box S3 BT", PJ + "stereo-box-s3-bt/", 21, 40, ["line", "bt"], [], c="8 ohm, 1% THD")
# inputs of these were checked on maker/shop pages on 22.12.2026 for the cable finder (webgen/audio_setup.py); prices: AliExpress shop, 24.12.2026
Q = "https://www.aliexpress.com/item/{}.html"


def ali(f, pid, p):
    f["f"]["price"] = {"v": p, "u": "USD", "c": "each", "m": "AliExpress"}
    f["src"][0]["d"] = "2026-12-24"
    return f


for b, m, i, p, inp in [("Fosi Audio", "V3", "1005005605031795", 73.69, ["line"]), ("Fosi Audio", "ZA3", "1005006345602998", 151.99, ["line", "xlr"]), ("AIYIMA", "A07 Pro", "1005008652004939", 84.0, ["line", "bt"]), ("AIYIMA", "A07 MAX", "1005006082895467", 82.73, ["line"]),
                        ("Nobsound", "NS-01G MAX", "1005009147083668", 36.39, ["aux", "bt"]), ("Nobsound", "NS-10G PRO", "32908878529", 30.09, ["aux", "bt"]), ("Topping", "Mini 300", "1005010292424889", 147.09, ["line", "trs"])]:
    ali(amp(b, m, Q.format(i), None, None, inp, [], kind="shop"), i, p)


def dac(brand, model, src, inp, out, kind="maker", typ="dac", **kw):
    return add(brand, model, typ, src, dict(inputs={"v": inp}, outputs={"v": out}), kind=kind, **kw)


for b, m, i, p, inp, out in [("Fosi Audio", "K5 Pro", "1005004727685206", 56.51, ["usb", "optical"], ["line", "hp35"]), ("Fosi Audio", "ZH3", "1005010016597390", 189.99, ["usb", "optical", "line"], ["hp63", "hp44", "line"]), ("SMSL", "SU-1", "1005005438434497", 64.86, ["usb", "optical"], ["line"]),
                             ("Topping", "DX1 II", "1005012303471280", 119.0, ["usb", "optical"], ["line", "hp35", "hp44"]), ("Topping", "DX5 II", "1005009227635103", 312.49, ["usb", "optical", "bt"], ["line", "hp63", "hp44"]), ("Topping", "E50 II", "1005010524142461", 208.09, ["usb", "optical", "bt"], ["line", "trs"]),
                             ("HiBy", "FC4", "1005009094595686", 56.89, ["usb"], ["hp35", "hp44"]), ("HiBy", "W4", "1005010652027558", 93.6, ["usb", "bt"], ["hp35", "hp44"]), ("iBasso", "Jr. Macaron", "1005012129626510", 36.79, ["usb"], ["hp35", "hp44"])]:
    ali(dac(b, m, Q.format(i), inp, out, "shop"), i, p)
for b, m, i, p in [("Fosi Audio", "Box X4", "1005003008890205", 40.62), ("Nobsound", "P7", "1005009605153631", 97.99)]:
    ali(dac(b, m, Q.format(i), ["phono_mm"], ["line"], "shop", "phono"), i, p)
dac("Pro-Ject", "Phono Box E", PJ + "phono-box-e/", ["phono_mm"], ["line"], typ="phono")
dac("Cambridge Audio", "Alva Solo", CA + "alva/alva-solo", ["phono_mm"], ["line"], typ="phono")
dac("Cambridge Audio", "Alva Duo", CA + "alva/alva-duo", ["phono_mm", "phono_mc"], ["line"], typ="phono")
dac("Pro-Ject", "E1 Phono", PJ + "e1-phono/", [], ["line", "phono_mm"], typ="turntable")["note"] = "switchable built-in phono preamp"
dac("Bluesound", "NODE ICON", BL + "node-icon", ["earc", "optical", "net"], ["line"], typ="streamer")
dac("Bluesound", "NODE", BL + "node", ["earc", "optical", "net"], ["line"], typ="streamer")
dac("Bluesound", "NODE NANO", BL + "node-nano", ["net"], ["line", "optical", "coax", "usb"], typ="streamer")
dac("Cambridge Audio", "MXN10", CA + "mx/mxn10", ["net", "bt"], ["line"], typ="streamer")
dac("Cambridge Audio", "CXN100", CA + "cx/cxn100", ["net", "bt", "optical", "coax"], ["line", "xlr", "optical", "coax"], typ="streamer")

# ---------------------------------------------------------------- DALI, RSL, GoldenEar, Neat
DA = "https://www.dali-speakers.com/en/products/"
for m, h, r, s, z, lo, hi, a in [("Rubikore 2", "rubikore/rubikore-2/", "b", 87, 4, 50, 26000, [40, 150]), ("Rubikore 6", "rubikore/rubikore-6/", "t", 88.5, 4, 38, 34000, [40, 200]), ("Rubikore 8", "rubikore/rubikore-8/", "t", 90.5, 4, 38, 34000, [40, 250]),
                                 ("Rubikore Cinema", "rubikore/rubikore-cinema/", "c", 89, 4, 49, 34000, [40, 200]), ("Rubikore On-Wall", "rubikore/rubikore-on-wall/", "w", 88.5, 4, 59, 34000, [20, 150]), ("Epikore 3", "epikore/epikore-3/", "b", 85, 6, 42, None, [40, 250]), ("Epikore 7", "epikore/epikore-7/", "t", 88, 6, 35, None, [40, 400])]:
    spk("DALI", m, r, DA + h, s, V283, z, None, lo, hi, "±3 dB", a)
RS = "https://rslspeakers.com/products/"
sub("RSL", "Speedwoofer 10E", RS + "rsl-speedwoofer-10e", 26, 200, "±3 dB, anechoic", 300)
sub("RSL", "Speedwoofer 10S MKII", RS + "rsl-speedwoofer-10s-mkii", 22, 200, "±3 dB, anechoic, LFE mode", 400)
sub("RSL", "Speedwoofer 12S", RS + "rsl-speedwoofer-12s", None, None, None, 400)
spk("RSL", "C34E MKII", "h", RS + "c34emkii-edgless-in-ceiling-speaker", 89, "condition not read", 8, None, 75, 20000, "tolerance not read")
G = "https://www.goldenear.com/"
GE = "1 W / 1 m at 4 ohm (maker's note)"
for m, h, r, s, lo, a in [("BRX", "bookshelf-speakers/brx-bookshelf-reference-x", "b", 88, 42, None), ("Aon 3", "bookshelf-speakers/aon-3", "b", 88, 40, None), ("T66", "full-range-tower-speakers/t-series/t66", "t", 91, 29, None),
                          ("Triton Five", "full-range-tower-speakers/triton-series/triton-five", "t", 90, 40, None), ("Triton Seven", "full-range-tower-speakers/triton-series/triton-seven", "t", 89, 40, None), ("Triton Reference", "full-range-tower-speakers/triton-series/triton-reference", "t", 93, 26, None),
                          ("SuperCenter X", "center-channel-speakers/super-center-series/super-center-x-center-channel", "c", 90, 39, None)]:
    spk("GoldenEar", m, r, G + h, s, GE, 4, None, lo, 25000, "-6 dB, typical", a)
for m, h, lo, hi in [("ForceField 30", "forcefield-30", 26, 170), ("ForceField 40", "forcefield-40", 24, 170)]:
    sub("GoldenEar", m, G + "subwoofers/forcefield-series/" + h, lo, hi, "-6 dB, on axis, anechoic", None, inp=["lfe", "speaker"])
x = sub("GoldenEar", "ForceField 5", "https://www.quebecacoustic.com/wp-content/uploads/2016/03/GoldenEar-Forcefield-subwoofer-specification-sheet.pdf", 12, 200, "maker's range, tolerance not stated", None, kind="distributor", old=True,
        inp=["lfe", "speaker"])
x["f"]["peak"] = {"v": 1500, "u": "W", "c": "peak figure; continuous power not published in the sources read"}
x["f"]["fr"]["alt"] = [{"v": [12, 250], "u": "Hz", "c": "other listings of the same model", "s": 1}]
x["src"].append(dict(u="https://hometheaterhifi.com/reviews/speaker/subwoofers/goldenear-forcefield-5-subwoofer-review/", d=D, k="press"))
NE = "https://www.neatacoustics.com/products/"
for m, h, r, z, zm, lo, hi, tol, a in [("Momentum JS", "neat-momentum-js-bookshelf-speakers", "b", 8, 5, 25, 45000, "AIRR, -6 dB", [25, 200]), ("Momentum J6", "neat-momentum-j6-floorstanding-speakers", "t", 8, 5, 22, 45000, "AIRR, -6 dB", [25, 200]), ("Petite Classic", "neat-petite-classic-speakers", "b", 6, 4, 35, 22000, "tolerance not stated", [25, 150]),
                                       ("Elite Classic", "neat-elite-classic-speakers", "t", 8, 5, 25, 22000, "tolerance not stated", [25, 150]), ("Mystique Classic", "neat-mystique-classic-speakers", "t", 8, 5, 30, 22000, "tolerance not stated", [25, 100]), ("Iota II", "iota", "b", 6, None, 33, 22000, "tolerance not stated", [25, 100]),
                                       ("Iota Alpha II", "alpha", "t", 4, None, 33, 22000, "tolerance not stated", [25, 100]), ("Orkestra", "neat-orkestra-floorstanding-speaker", "t", 8, None, 20, 40000, "tolerance not stated", [25, 150])]:
    spk("Neat Acoustics", m, r, NE + h, None, None, z, zm, lo, hi, tol, a)
x = spk("Neat Acoustics", "Momentum SX3i", "b", "http://neatacoustics.com/wordpress/wp-content/uploads/2016/02/MomentumSX3i.pdf", 86.5, "manual: 2.83 V / 1 m, 86.5 dB / 1 watt", 6, 4, None, None, None, [25, 150], old=True)
x["src"] += [dict(u="https://neatacoustics.com/momentum-sx3i/", d=D, k="maker"), dict(u="https://neatacoustics.com/wordpress/wp-content/uploads/2017/03/MomentumSX3i_HiFiCritic_-2015.pdf", d=D, k="lab")]
x["f"]["sens"]["alt"] = [{"v": 87, "u": "dB", "c": "product page: 87 dB / 1 watt (may be a rounding of 86.5)", "s": 1}, {"v": 85.5, "u": "dB", "c": "independent measurement, HiFi Critic, 2.83 V / 1 m", "s": 2}]

if __name__ == "__main__":
    f = pathlib.Path(__file__).with_name("catalog.json")
    items = sorted(OUT.values(), key=lambda x: x["id"])
    f.write_text('{"schema":1,"imported":"%s","items":[\n' % D + ",\n".join(json.dumps(i, ensure_ascii=False, separators=(",", ":")) for i in items) + "\n]}\n", encoding="utf-8")
    print(len(items), "models", len({i["brand"] for i in items}), "brands")
