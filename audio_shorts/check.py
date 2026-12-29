"""Checks of a finished short. Raises on a fault. It cannot judge how the voice sounds to a person."""
import json
import re
import subprocess
from pathlib import Path


def check(folder: Path, r: dict, caps: list) -> dict:
    f = folder / r["file"]
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)], capture_output=True, text=True, check=True).stdout)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    a = next(s for s in p["streams"] if s["codec_type"] == "audio")
    dur, err = float(p["format"]["duration"]), []
    if (v["width"], v["height"]) != (1080, 1920):
        err.append("frame size")
    if abs(float(v["duration"]) - float(a["duration"])) > .25:
        err.append("sound and picture differ in length")
    if not 12 <= dur <= 59:
        err.append(f"length {dur:.0f} s")
    x = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f), "-af", "loudnorm=print_format=json", "-vf", "blackdetect=d=0.2:pix_th=0.05,freezedetect=n=-60dB:d=2.5", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(re.search(r"\{[^{}]*input_i[^{}]*\}", x)[0])
    lufs, peak = float(j["input_i"]), float(j["input_tp"])
    if not -17.5 <= lufs <= -13 or peak > -.8:
        err.append(f"loudness {lufs} / peak {peak}")
    if "black_start" in x:
        err.append("black picture")
    if "freeze_start" in x:
        err.append("picture stands still for over 2.5 s")
    if any(c[0] < b[1] - .01 for b, c in zip(caps, caps[1:])) or max(len(c[2]) for c in caps) > 44:
        err.append("captions")
    if min(y - x for x, y, _ in caps) < .25:
        err.append("a caption shorter than a quarter second")
    if f.stat().st_size > 24_000_000:
        err.append("over 24 MB")
    if err:
        raise SystemExit(f"{r['id']}: " + "; ".join(err))
    return {"lufs": round(lufs, 1), "peak": round(peak, 1), "captions": len(caps), "mb": round(f.stat().st_size / 1e6, 1)}
