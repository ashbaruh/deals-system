"""Dollar-to-shekel rate for the Hebrew site, channel and bot: ECB reference rate, refreshed on every Deals run.
A fixed 3.70 made every Hebrew price about 12% too high (found 24.12.2026). The euro stays fixed: the Joom and ChicMe
feeds are in euros and are converted both ways with the same number."""
import json
import urllib.request

from .core import DATA, LANGS, today_iso

URL = "https://api.frankfurter.dev/v1/latest?base=USD&symbols=ILS"


def refresh() -> float:
    cur = LANGS["he"]["currency_rate_from_usd"]
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "dealim.net"})
        with urllib.request.urlopen(req, timeout=20) as r:
            new = round(float(json.loads(r.read())["rates"]["ILS"]), 3)
    except Exception as e:  # noqa: BLE001 - keep the last good rate
        print(f"[fx] rate not refreshed: {type(e).__name__}, keeping {cur}", flush=True)
        return cur
    if abs(new / cur - 1) > 0.15:      # not a believable daily move: a broken answer
        print(f"[fx] ignored {new} (current {cur})", flush=True)
        return cur
    LANGS["he"]["currency_rate_from_usd"] = new
    (DATA / "fx.json").write_text(json.dumps({"ILS": new, "day": today_iso()}), encoding="utf-8")
    print(f"[fx] USD/ILS {new}", flush=True)
    return new
