"""Schema and sanity rules for gear/catalog.json. A record that fails is set aside (status quarantine), never guessed.  python -m gear.validate"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).parent
TYPES = {"speaker", "sub", "active", "soundbar", "tv", "avr", "amp", "dac", "streamer", "phono", "turntable", "headphone", "cartridge", "projector", "player", "calib"}
KINDS = {"maker", "distributor", "shop", "press", "lab"}
RANGE = {"sens": (78, 105), "znom": (2, 16), "zmin": (1.5, 16), "w8": (5, 2000), "w6": (5, 2500), "w4": (5, 4000), "rms": (20, 5000), "amps": (0, 17), "subs": (1, 4)}
MARKET = {"price": "USD", "price_eu": "EUR", "price_uk": "GBP"}
MONEY = {"commission", "affiliate", "rate", "epc", "margin"}      # never allowed near a spec record


def problems(i: dict) -> list:
    out = []
    if i.get("type") not in TYPES:
        out.append("type")
    if not i.get("src") or any(not s.get("u", "").startswith("http") or not s.get("d") or s.get("k") not in KINDS for s in i["src"]):
        out.append("source without address, date or kind")
    if i["type"] == "speaker" and not i.get("role"):
        out.append("speaker without a role")
    for k, f in i.get("f", {}).items():
        if MONEY & {k}:
            out.append(f"money field {k}")
        for one in [f, *f.get("alt", [])]:
            if "v" not in one:
                out.append(f"{k}: no value")
            if one.get("s", 0) >= len(i["src"]):
                out.append(f"{k}: points to a missing source")
            lo, hi = RANGE.get(k, (None, None))
            if k == "znom" and i["type"] == "headphone":
                hi = 1000
            if lo is not None and isinstance(one.get("v"), (int, float)) and not lo <= one["v"] <= hi:
                out.append(f"{k}: {one['v']} outside {lo}-{hi}")
        if k in ("sens", "w8", "w4", "w6") and not f.get("c"):
            out.append(f"{k}: no measuring condition")
        if k.startswith("price") and not all(f.get(x) for x in ("u", "c", "m")):
            out.append(f"{k}: needs currency, unit and market")
        if k in ("inputs", "outputs", "eq") and not f.get("v"):      # Ash, 29.12.2026: an empty list read as "has none"
            out.append(f"{k}: empty list; leave the field out when it is not known")
        if k == "full" and not set(f.get("v", [])) <= set(i["f"]) & {"inputs", "outputs"}:
            out.append("full: names a list that is not there")
        if k in MARKET and f.get("c") == "pair" and i["type"] not in ("speaker", "active"):
            out.append(f"{k}: a {i['type']} is not sold by the pair")
        if k in MARKET and f.get("u") != MARKET[k]:
            out.append(f"{k}: must be in {MARKET[k]}")
    z, m = i["f"].get("znom", {}).get("v"), i["f"].get("zmin", {}).get("v")
    if z and m and m > z + 0.5:      # makers do print 4 ohm nominal with a 4.3 ohm minimum
        out.append("minimum impedance above nominal")
    return out


def load() -> dict:
    return json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))


def ready(i: dict) -> bool:
    """Enough verified facts for the matching rules to say more than "unknown". Used by the catalogue page and the coverage list."""
    f, t, k = i["f"], i["type"], i.get("kind")
    if t == "speaker":
        return "sens" in f and bool({"znom", "zmin", "compat"} & set(f))
    if t == "amp":
        return "inputs" in f and (k in ("pre",) or bool({"w8", "w6", "w4"} & set(f)))
    if t == "avr":
        return "amps" in f and ("w8" in f or "w6" in f or k == "proc") or "w8" in f and "inputs" in f
    if t == "sub":
        return "inputs" in f or "fr" in f or "rms" in f
    if t in ("active", "soundbar", "phono"):
        return "inputs" in f
    if t in ("dac", "streamer"):
        return "inputs" in f and "outputs" in f
    if t in ("turntable", "tv", "player", "projector"):
        return "outputs" in f
    return bool({"headphone": "znom", "cartridge": "design", "calib": "use"}[t] in f)


def priced(i: dict) -> bool:
    return any(k in i["f"] for k in MARKET)


def plan() -> dict:
    return json.loads((ROOT / "coverage.json").read_text(encoding="utf-8"))


def brands(items: list) -> dict:
    """full / partial / missing for every brand we know or want, from the records themselves. Nothing here is typed by hand."""
    out = {b: {"n": 0, "ready": 0, "priced": 0} for b in plan()["wanted"]}
    for i in items:
        if i.get("status") == "quarantine":
            continue
        x = out.setdefault(i["brand"], {"n": 0, "ready": 0, "priced": 0})
        x["n"] += 1
        x["ready"] += ready(i)
        x["priced"] += priced(i)
    for x in out.values():
        x["state"] = "missing" if not x["n"] else "full" if x["ready"] == x["n"] else "partial"
    return dict(sorted(out.items(), key=lambda z: z[0].lower()))


def coverage(items: list) -> dict:
    live = [i for i in items if i.get("status") != "quarantine"]
    return dict(models=len(live), brands=len({i["brand"] for i in live}), fields=sum(len(i["f"]) for i in live), ready=sum(map(ready, live)), priced=sum(map(priced, live)), quarantine=len(items) - len(live), target_brands=plan()["target_brands"])


def main() -> int:
    c = load()
    ids = [i["id"] for i in c["items"]]
    bad = {i["id"]: p for i in c["items"] if i.get("status") != "quarantine" and (p := problems(i))}
    for k in {x for x in ids if ids.count(x) > 1}:
        bad[k] = ["duplicate id"]
    for i in c["items"]:
        for n in i.get("not", []):
            if n not in ids:
                bad.setdefault(i["id"], []).append(f"'not' names an unknown model {n}")
    print("\n".join(f"{k}: {', '.join(v)}" for k, v in bad.items()) or f"OK: {coverage(c['items'])}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
