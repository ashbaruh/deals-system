"""Audio-advisor short without the synthetic voice (Ash, 31.12.2026: no narration, no AI label on TikTok).
Keeps picture and burned-in captions, replaces the whole sound track with our own formula music.
  PYTHONPATH=<checkout with audio_shorts/> python3 video/audio_novoice.py <topic> <src.mp4> <captions.srt> <out.mp4>
Output is under 3.8 MB, the upload limit."""
import hashlib, re, subprocess, sys
import numpy as np
from audio_shorts import sound as s

key, src, srt, out = sys.argv[1:5]
sec = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True, check=True).stdout)
caps = [[int(h) * 3600 + int(m) * 60 + int(x) + int(y) / 1000 for h, m, x, y in re.findall(r"(\d+):(\d+):(\d+),(\d+)", l)] for l in open(srt, encoding="utf-8") if "-->" in l]
cuts = [b[0] for a, b in zip(caps, caps[1:]) if b[0] - a[1] > .3]          # a new scene starts after a longer pause
a = s.mix(np.zeros(1, np.float32), sec, [], cuts, int(hashlib.sha1(key.encode()).hexdigest()[:6], 16))
raw = np.clip(a, -1, 1).astype("<f4").tobytes()
rate = int(3.3e6 * 8 / sec / 1000) - 128
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-f", "f32le", "-ar", str(s.SR), "-ac", "1", "-i", "-", "-map", "0:v", "-map", "1:a",
                "-af", "loudnorm=I=-15:TP=-1.5,aresample=48000", "-ac", "2", "-c:v", "libx264", "-preset", "slow", "-b:v", f"{rate}k", "-maxrate", f"{rate * 3 // 2}k", "-bufsize", f"{rate * 3}k",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-t", f"{sec:.3f}", "-movflags", "+faststart", out], input=raw, check=True)
print(out, round(sec, 1), "s, cuts", cuts)
