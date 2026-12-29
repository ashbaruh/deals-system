"""Adds single facts to records that already exist. Used by every completion round (by hand or by the two-monthly AI task).

  python -m gear.facts gear/facts/2026-12-29.txt [--dry]

One line per page read:   id[,id2] | address | key=value@condition; key=value; ...
Keys: sens znom zmin fr f6 f3 ampw w8 w6 w4 w2 wmax ch minload rms peak pr(price_uk) us(price) eu(price_eu) in out box port mains psu dim kg drv amps proc pre subs eq role old spl cta trim disp dsp f(formats)
fr/f6/ampw take a-b. in/out take the letters of IO/OUT below; full=i, o or io says that the page counts those sockets, so a socket that is not listed is really absent (without it: only "not seen"). A value already on file is never overwritten: a different one is kept next to it (alt) and shown.
`!key=value` replaces (only when the older value was a misreading; say why in the file). '#' starts a note."""
import json
import sys
from datetime import date
from pathlib import Path

from gear import update

G = Path(__file__).resolve().parent
IO = {"e": "earc", "a": "arc", "o": "optical", "c": "coax", "u": "usb", "b": "bt", "n": "net", "l": "line", "p": "phono", "m": "phono_mc", "x": "xlr", "M": "main_in", "h": "hdmi", "S": "speaker", "L": "lfe"}
OUT = {"l": "line", "x": "xlr", "s": "sub", "r": "pre", "h": "headphone", "o": "optical", "c": "coax", "u": "usb", "H": "hdmi", "m": "phono_mm", "e": "earc", "a": "arc", "d": "rec", "C": "phono_mc"}
UNIT = {"sens": "dB", "znom": "ohm", "zmin": "ohm", "fr": "Hz", "f6": "Hz", "ampw": "W", "w8": "W", "w6": "W", "w4": "W", "w2": "W", "wmax": "W", "rms": "W", "peak": "W", "minload": "ohm", "spl": "dB", "kg": "kg", "drv": "in"}
PR = {"pr": ("price_uk", "GBP", "UK"), "us": ("price", "USD", "US"), "eu": ("price_eu", "EUR", "EU"), "es": ("price_eu", "EUR", "ES"), "de": ("price_eu", "EUR", "DE")}
KIND = {"petertyson.co.uk": "shop", "www.audioaffair.co.uk": "shop", "www.soundimports.eu": "shop"}


def num(x):
    f = float(x)
    return int(f) if f == int(f) else f


def value(k, v):
    if k in ("fr", "ampw", "disp"):
        return [num(x) for x in v.split("-")]
    if k == "full":
        return [{"i": "inputs", "o": "outputs"}[c] for c in v]
    if k == "in":
        return [IO[c] for c in v]
    if k == "out":
        return [OUT[c] for c in v]
    if k in ("eq", "fmt", "dim"):
        return [num(x) if k == "dim" else x.strip() for x in v.split(",")]
    if k in ("box", "port", "mains", "psu", "proc", "pre", "subout", "rear", "trim", "dsp", "place", "channels", "design", "use", "cta"):
        return v
    return num(v)


def run(path, dry=False):
    c = json.loads((G / "catalog.json").read_text(encoding="utf-8"))
    by = {i["id"]: i for i in c["items"]}
    out, bad, added = {}, [], 0
    day = Path(path).stem[:10]
    for n, ln in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        ln = ln.split(" #")[0].strip()
        if not ln or ln.startswith("#"):
            continue
        try:
            ids, url, facts = [x.strip() for x in ln.split("|", 2)]
        except ValueError:
            bad.append(f"{n}: not three parts")
            continue
        for one in ids.split(","):
            i = out.get(one.strip()) or (json.loads(json.dumps(by[one.strip()])) if one.strip() in by else None)
            if not i:
                bad.append(f"{n}: no record {one}")
                continue
            host = url.split("/")[2]
            if any(host == b or host.endswith("." + b) for b in update.BANNED):
                bad.append(f"{n}: {host} forbids reuse")
                continue
            s = next((k for k, x in enumerate(i["src"]) if x["u"] == url), None)
            if s is None:
                i["src"].append({"u": url, "d": day, "k": KIND.get(host, "maker")})
                s = len(i["src"]) - 1
            else:
                i["src"][s]["d"] = day
            for part in facts.split(";"):
                part = part.strip()
                if not part:
                    continue
                force = part.startswith("!")
                k, v = part.lstrip("!").split("=", 1)
                v, _, cond = v.partition("@")
                try:
                    if k in PR:
                        key, u, m = PR[k]
                        i["f"][key] = {"v": num(v), "u": u, "c": cond or i["f"].get(key, {}).get("c") or "each", "m": m, "s": s}
                        added += 1
                        continue
                    if k == "role":
                        i["role"] = v
                        continue
                    if k == "old":
                        i["old"] = True
                        continue
                    x = {"v": value(k, v), "s": s}
                except (ValueError, KeyError) as e:
                    bad.append(f"{n}: {part}: {e}")
                    continue
                k = {"in": "inputs", "out": "outputs"}.get(k, k)
                if k in UNIT:
                    x["u"] = UNIT[k]
                if cond:
                    x["c"] = cond
                old = i["f"].get(k)
                if old and not force:
                    if old["v"] == x["v"]:
                        if cond and not old.get("c") or "not " in old.get("c", "") and cond and "not " not in cond:
                            i["f"][k] = x                  # same number, now with its measuring condition
                    elif isinstance(x["v"], list) and k in ("inputs", "outputs", "eq"):
                        old["v"] = old["v"] + [z for z in x["v"] if z not in old["v"]]
                    elif k in ("sens", "znom", "zmin", "fr", "w8", "w4") and all(a["v"] != x["v"] for a in old.get("alt", [])):
                        x.setdefault("c", "condition not stated")
                        old.setdefault("alt", []).append(x)
                    continue
                i["f"][k] = x
                added += 1
            out[one.strip()] = i
    print(f"{len(out)} records, {added} new facts, {len(bad)} problems")
    print("\n".join(bad))
    if not dry and out:
        update.apply(list(out.values()))
    return not bad


if __name__ == "__main__":
    sys.exit(0 if run(sys.argv[1], "--dry" in sys.argv) else 1)
