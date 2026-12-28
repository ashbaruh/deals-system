"""Checks of a finished video. Raises on a fault: a file that fails is never published. It cannot judge how the voice sounds to a person."""
import json
import re
import subprocess
from pathlib import Path


def _ff(*a):
    return subprocess.run(["ffmpeg", "-hide_banner", *a], capture_output=True, text=True).stderr


def check(folder: Path, r: dict) -> dict:
    f = folder / r["file"]
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(f)], capture_output=True, text=True, check=True).stdout)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    a = next(s for s in p["streams"] if s["codec_type"] == "audio")
    dur = float(p["format"]["duration"])
    err = []
    if (v["width"], v["height"]) != ((1920, 1080) if r["format"] == "long" else (1080, 1920)):
        err.append("frame size")
    if abs(float(v.get("duration", dur)) - float(a.get("duration", dur))) > 0.3 or abs(dur - r["seconds"]) > 0.4:
        err.append("length")
    if r["format"] == "long" and not 60 <= dur <= 95 or r["format"] == "short" and not 12 <= dur <= 59:
        err.append(f"duration {dur:.0f}")
    j = json.loads(re.search(r"\{[^{}]*input_i[^{}]*\}", _ff("-i", str(f), "-af", "loudnorm=print_format=json", "-f", "null", "-"))[0])
    lufs, peak = float(j["input_i"]), float(j["input_tp"])
    if not -20 <= lufs <= -14 or peak > -1:
        err.append(f"loudness {lufs} / peak {peak}")
    # captions: every line sits where there is sound, none overlap
    caps = re.findall(r"(\d+):(\d+):(\d+\.\d+) --> (\d+):(\d+):(\d+\.\d+)\n(.+)", (folder / r["vtt"]).read_text(encoding="utf-8"))
    sec = lambda h, m, s: int(h) * 3600 + int(m) * 60 + float(s)
    sil = [(float(x), float(y)) for x, y in re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)", _ff("-i", str(f), "-af", "silencedetect=n=-45dB:d=0.4", "-f", "null", "-"))]
    last = 0
    for c in caps:
        s, e = sec(*c[:3]), sec(*c[3:6])
        quiet = sum(max(0, min(e, y) - max(s, x)) for x, y in sil)
        if s < last - 0.01 or e > dur + .05 or quiet > (e - s) * .6:
            err.append(f"caption '{c[6][:30]}'")
        last = e
    if len(caps) < 5:
        err.append("captions missing")
    # QR read back from a real frame near the end
    import cv2
    png = folder / "_qr.png"
    _ff("-y", "-ss", f"{dur - 1:.2f}", "-i", str(f), "-frames:v", "1", str(png))
    got = cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(png)))[0]
    png.unlink(missing_ok=True)
    if got != r["url"]:
        err.append(f"QR reads '{got[:80]}'")
    if f.stat().st_size > 24_000_000:
        err.append("file over 24 MB")
    if err:
        raise SystemExit(f"{r['id']}: " + "; ".join(err))
    return {"lufs": round(lufs, 1), "peak": round(peak, 1), "captions": len(caps), "qr": True, "mb": round(f.stat().st_size / 1e6, 1)}
