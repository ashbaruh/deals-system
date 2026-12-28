"""Schema and sanity rules for gear/catalog.json. A record that fails is set aside (status quarantine), never guessed.  python -m gear.validate"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).parent
TYPES = {"speaker", "sub", "active", "soundbar", "tv", "avr", "amp", "dac", "streamer", "phono", "turntable"}
KINDS = {"maker", "distributor", "shop", "press", "lab"}
RANGE = {"sens": (78, 105), "znom": (2, 16), "zmin": (1.5, 16), "w8": (5, 1000), "w6": (5, 1200), "w4": (5, 1500), "rms": (20, 5000), "amps": (2, 17), "subs": (1, 4)}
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
            if lo and isinstance(one.get("v"), (int, float)) and not lo <= one["v"] <= hi:
                out.append(f"{k}: {one['v']} outside {lo}-{hi}")
        if k in ("sens", "w8", "w4", "w6") and not f.get("c"):
            out.append(f"{k}: no measuring condition")
        if k.startswith("price") and not all(f.get(x) for x in ("u", "c", "m")):
            out.append(f"{k}: needs currency, unit and market")
    z, m = i["f"].get("znom", {}).get("v"), i["f"].get("zmin", {}).get("v")
    if z and m and m > z + 0.5:      # makers do print 4 ohm nominal with a 4.3 ohm minimum
        out.append("minimum impedance above nominal")
    return out


def load() -> dict:
    return json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))


def coverage(items: list) -> dict:
    live = [i for i in items if i.get("status") != "quarantine"]
    return dict(models=len(live), brands=len({i["brand"] for i in live}), fields=sum(len(i["f"]) for i in live), quarantine=len(items) - len(live), target_models=200, target_brands=40)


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
