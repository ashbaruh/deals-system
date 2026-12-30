"""IndexNow for the audio pages (30.12.2026): tells Bing and the other IndexNow engines which audio pages changed in this run. A step of the existing Deals run, no schedule of its own.
Cloudflare's Crawler Hints is on, but Bing Webmaster showed no IndexNow submission for the site, and its sitemap copy was three days old.
Changed = the fingerprint in data/audio_lastmod.json differs from the previous commit, so a run without a content change sends nothing. KEY is public by design (the protocol checks it at /<KEY>.txt).
By hand: python -m tools.indexnow --since 2026-12-29 (everything changed from that day)."""
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

BASE, KEY = "https://dealim.net", "5944367c6fc99b1b105bb3658fab1a5b"
REG = "data/audio_lastmod.json"
UA = {"User-Agent": "dealim-indexnow/1.0"}


def changed(since=""):
    now = json.loads(open(REG, encoding="utf-8").read())
    if since:
        return [u for u, o in now.items() if o["d"] >= since]
    r = subprocess.run(["git", "show", f"HEAD~1:{REG}"], capture_output=True, text=True, encoding="utf-8")
    old = json.loads(r.stdout) if r.returncode == 0 else now
    if subprocess.run(["git", "cat-file", "-e", f"HEAD~1:public/{KEY}.txt"], capture_output=True).returncode:      # first run with a key: the pages of the last days were never announced
        return [u for u, o in now.items() if o["d"] >= "2026-12-29"]
    return [u for u, o in now.items() if old.get(u, {}).get("h") != o["h"]]


def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def live(want, tries=16):
    """An engine may fetch at once, so wait until the new version and the key are really on the site."""
    for _ in range(tries):
        try:
            if get(f"{BASE}/{KEY}.txt").strip() == KEY and want in re.sub(r"\s", "", get(f"{BASE}/sitemap-audio.xml?t={int(time.time())}")):
                return True
        except (urllib.error.URLError, OSError):
            pass
        time.sleep(15)
    return False


def main():
    a = sys.argv[1:]
    urls = changed(a[a.index("--since") + 1] if "--since" in a else "")
    if not urls:
        print("indexnow: no audio page changed")
        return
    d = json.loads(open(REG, encoding="utf-8").read())[urls[0]]["d"]
    if not live(f"<loc>{BASE}{urls[0]}</loc><lastmod>{d}</lastmod>"):
        print("indexnow: the new version is not live yet, nothing sent")
        return
    body = json.dumps({"host": "dealim.net", "key": KEY, "keyLocation": f"{BASE}/{KEY}.txt", "urlList": [BASE + u for u in urls]}).encode()
    for ep in ("https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"):
        try:
            with urllib.request.urlopen(urllib.request.Request(ep, data=body, headers={**UA, "Content-Type": "application/json; charset=utf-8"}), timeout=30) as r:
                print(f"indexnow: {len(urls)} audio pages sent, {ep.split('/')[2]} answered {r.status}")
                return                       # the engines share what they receive: one accepted answer is enough
        except urllib.error.HTTPError as x:
            print(f"indexnow: {ep.split('/')[2]} answered {x.code}", x.read()[:200])
        except (urllib.error.URLError, OSError) as x:
            print("indexnow:", x)


if __name__ == "__main__":
    main()
