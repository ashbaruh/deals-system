"""Everything you hear, made here: Kokoro voice (Apache-2.0, runs on the computer), a small synthesised music bed, tap and swoosh sounds. No samples, no licences to ask for."""
import hashlib
import os
from pathlib import Path

import numpy as np

SR = 24000
VOICE = {"en": ("af_heart", "en-us", 1.08), "es": ("ef_dora", "es", 1.04)}
_k = None


def tts(text, lang):
    """One sentence. Kept in a folder by its own text, so that a second render of the same video does not speak again."""
    global _k
    v, l, sp = VOICE[lang]
    d = Path(os.environ.get("KOKORO_DIR", "/home/claude/tts"))
    c = d / "cache" / (hashlib.sha1(f"{v}{sp}{text}".encode()).hexdigest() + ".npy")
    if c.exists():
        return np.load(c)
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(str(d / "kokoro-v1.0.int8.onnx"), str(d / "voices-v1.0.bin"))
    a, sr = _k.create(text, voice=v, speed=sp, lang=l)
    assert sr == SR
    a = np.asarray(a, np.float32)
    on = np.flatnonzero(np.abs(a) > .01)
    a = a[max(0, on[0] - 300):on[-1] + 1500]
    a = a / float(np.sqrt(np.mean(a[np.abs(a) > .01] ** 2))) * .11            # every sentence equally loud
    c.parent.mkdir(exist_ok=True)
    tmp = c.with_suffix(f".{os.getpid()}.npy")
    np.save(tmp, a)
    tmp.replace(c)
    return a


def _env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def _put(o, x, at, g=1.0):
    i = int(at * SR)
    if 0 <= i < len(o):
        x = x[:len(o) - i]
        o[i:i + len(x)] += x * g


def _soft(x, n):
    return np.convolve(x, np.ones(n) / n, "same")


def music(sec, seed):
    """Four calm chords at 92 bpm: electric-piano-like tones, a round bass, a light kick and shaker."""
    r = np.random.default_rng(seed)
    n, beat = int(sec * SR) + 1, 60 / 92
    o, root = np.zeros(n), 220 * 2 ** (int(r.integers(-4, 4)) / 12)
    prog = [[(0, 3, 7, 10), (-4, 0, 3, 7), (-9, -5, -2, 3), (-2, 2, 5, 9)], [(0, 4, 7, 11), (-3, 0, 4, 7), (-7, -3, 0, 4), (-5, -1, 2, 5)]][int(r.integers(0, 2))]
    t = np.arange(int(2.4 * SR)) / SR
    for b in range(int(sec / beat) + 1):
        ch = prog[(b // 4) % 4]
        if b % 4 == 0 or b % 4 == 2:
            for k, s in enumerate(ch):
                f = root * 2 ** (s / 12)
                x = (np.sin(2 * np.pi * f * t + 1.2 * np.exp(-t / .25) * np.sin(2 * np.pi * f * t)) + .25 * np.sin(4 * np.pi * f * t)) * _env(len(t), .006, .55)
                _put(o, x, b * beat + k * .012, .10 if b % 4 == 0 else .06)
        f = root / 2 * 2 ** (ch[0] / 12) / (2 if root > 200 else 1)
        if b % 4 in (0, 1, 3):
            m = int(.42 * SR)
            _put(o, np.sin(2 * np.pi * f * t[:m]) * _env(m, .01, .22), b * beat, .20)
        if b % 2 == 0:
            m = int(.22 * SR)
            _put(o, np.sin(2 * np.pi * (48 * t[:m] + 9 * (1 - np.exp(-t[:m] / .03)))) * _env(m, .002, .09), b * beat, .30)
        for h in (.5, 1):
            m = int(.05 * SR)
            z = r.standard_normal(m)
            _put(o, (z - _soft(z, 6)) * _env(m, .002, .014), (b + h) * beat, .028)
    f = int(.5 * SR)
    o[-f:] *= np.linspace(1, 0, f)
    return o.astype(np.float32)


def tap():
    m = int(.07 * SR)
    t = np.arange(m) / SR
    return (np.sin(2 * np.pi * (1500 * t - 5200 * t * t)) * _env(m, .001, .013)).astype(np.float32)


def swoosh():
    m = int(.32 * SR)
    z = np.random.default_rng(5).standard_normal(m)
    z = _soft(z - _soft(z, 40), 5)
    return (z * np.sin(np.pi * np.arange(m) / m) ** 2).astype(np.float32)


def hit():
    m = int(.4 * SR)
    t = np.arange(m) / SR
    return (np.sin(2 * np.pi * (70 * t + 8 * (1 - np.exp(-t / .04)))) * _env(m, .002, .12)).astype(np.float32)


def mix(voice, sec, taps, cuts, seed, bed=True):
    n = int(sec * SR) + 1
    v = np.zeros(n, np.float32)
    v[:min(n, len(voice))] = voice[:n]
    o = v.copy()
    if bed:
        m = music(sec, seed)[:n]
        lv = _soft(np.abs(v), int(.25 * SR))
        o += m * (.42 - .22 * np.clip(lv / .03, 0, 1)).astype(np.float32)       # music steps back while someone speaks
    for x in taps:
        _put(o, tap(), x, .22)
    for x in cuts:
        _put(o, swoosh(), max(0, x - .14), .10)
    _put(o, hit(), .02, .30)
    return o.astype(np.float32)
