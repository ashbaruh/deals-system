"""Dollar rates for the Hebrew and Spanish sites, channels and bot: ECB reference rates, checked on every Deals run.
A fixed 3.70 made every Hebrew price about 12% too high, and a fixed 0.92 made Spanish ones 2% too low (found 24.12.2026).
Shekel: used at once. Euro: only after a move of 1% or more, and only from the next run. The Joom and ChicMe feeds are
in euros, are read by parallel jobs with the saved rate and stored in dollars, so the rate must not change inside a run."""
import json
import urllib.request

from .core import DATA, LANGS, today_iso

URL = "https://api.frankfurter.dev/v1/latest?base=USD&symbols=ILS,EUR,GBP"


def _sane(new: float, cur: float) -> bool:
    return abs(new / cur - 1) <= 0.15       # more than that in a day = a broken answer


def refresh() -> dict:
    ils, eur = LANGS["he"]["currency_rate_from_usd"], LANGS["es"]["currency_rate_from_usd"]
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "dealim.net"})
        with urllib.request.urlopen(req, timeout=20) as r:
            got = json.loads(r.read())["rates"]
        new_ils, new_eur = round(float(got["ILS"]), 3), round(float(got["EUR"]), 4)
    except Exception as e:  # noqa: BLE001 - keep the last good rates
        print(f"[fx] rates not refreshed: {type(e).__name__}, keeping {ils} / {eur}", flush=True)
        return {"ILS": ils, "EUR": eur}
    if not (_sane(new_ils, ils) and _sane(new_eur, eur)):
        print(f"[fx] ignored {new_ils} / {new_eur} (current {ils} / {eur})", flush=True)
        return {"ILS": ils, "EUR": eur}
    old = DATA / "fx.json"
    gbp = got.get("GBP") or (json.loads(old.read_text(encoding="utf-8")).get("GBP") if old.exists() else None)   # only the audio advisor's UK prices use it
    LANGS["he"]["currency_rate_from_usd"] = new_ils
    out = {"ILS": new_ils, "EUR": new_eur if abs(new_eur / eur - 1) >= 0.01 else eur, "day": today_iso(), **({"GBP": round(float(gbp), 4)} if gbp else {})}
    (DATA / "fx.json").write_text(json.dumps(out), encoding="utf-8")
    print(f"[fx] {out}", flush=True)
    return out
