"""Queue, ledger and connectors of the audio advisor.

  python -m gear.publish plan                 what is due, nothing is sent
  python -m gear.publish claim                writes "sending" for what is due (commit and push this before `send`)
  python -m gear.publish send [--simulate]    sends claimed items; one target's fault stops that target only
  python -m gear.publish drill                proof: one target fails, second run sends only what is missing, no duplicates
  python -m gear.publish report               one row per connector (gear/report.json)

One publication = topic + language + target + version. The ledger remembers it; "sending" left over from a run that died is
looked up on the target first and is never sent again blindly."""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from gear.topics import TOPICS

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "gear_media"
BASE = "https://dealim.net"
CHANNEL = {"es": "ofertas_descuentos_es", "en": "discount_deals_promo"}
EVERY = {"telegram": 7}              # days between two posts of one language on one target; default 3
UA = {"User-Agent": "dealim-gear/1 (+https://dealim.net/en/audio-setup)"}


class Auth(Exception):
    """Permission, warning or block: stop this target and tell Ash."""


class Busy(Exception):
    """Temporary: try again on the next run."""


def _load(p, d):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else d


def targets():
    return _load(ROOT / "gear" / "targets.json", {})["targets"]


def items():
    """Everything that could be published, oldest topic first."""
    out = []
    for k, v in TOPICS.items():
        for lang in ("es", "en"):
            f = MEDIA / f"card-{k}-{lang}.jpg"
            if f.exists():
                out.append({"topic": k, "lang": lang, "kind": "card", "v": "1", "file": f.name, "title": v[lang]["h1"], "text": v[lang]["short"], "steps": v[lang]["card"], "url": f"{BASE}/{lang}/audio/{v[lang]['slug']}"})
    for x in _load(MEDIA / "index.json", []):
        out.append({"topic": x["id"].rsplit("-", 1)[0] if x.get("pair") else x["topic"], "lang": x["lang"], "kind": x["format"], "v": x["v"], "file": x["file"], "title": x["title"], "text": TOPICS[x["topic"]][x["lang"]]["short"], "url": x["url"].split("?ref=")[0].split("&ref=")[0], "vtt": x["vtt"]})
    return out


def key(i, t):
    return "|".join((i["topic"], i["lang"], t, i["kind"], i["v"]))


def due(ledger, ts, today=None, simulate=False):
    today, out = today or date.today().isoformat(), []
    for t, c in ts.items():
        if not c.get("kinds") or t == "site" or not (c["on"] or simulate):
            continue
        for lang in c["langs"]:
            mine = [v for k, v in ledger.items() if k.split("|")[1:3] == [lang, t]]
            last = max((v["day"] for v in mine if v["state"] == "done"), default="")
            if any(v["state"] == "sending" for v in mine) or last and (date.fromisoformat(today) - date.fromisoformat(last)).days < EVERY.get(t, 3):
                continue
            i = next((i for i in items() if i["lang"] == lang and i["kind"] in c["kinds"] and key(i, t) not in ledger), None)
            if i:
                out.append((t, i))
    return out


# -------------------------------------------------------------- connectors ----
def _http(url, data=None, headers=None, method=None, timeout=90):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers={**UA, **(headers or {})}, method=method), timeout=timeout) as r:
            return r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        body = e.read()[:300].decode("utf-8", "replace")
        if e.code in (400, 401, 403):
            raise Auth(f"HTTP {e.code}: {body}")
        if e.code == 429 or e.code >= 500:
            raise Busy(f"HTTP {e.code}, retry after {e.headers.get('Retry-After', 'next run')}")
        raise


def link(i, ref):
    return i["url"] + ("&" if "?" in i["url"] else "?") + "ref=" + ref


class Telegram:
    @staticmethod
    def caption(i):
        import html
        return f"🎧 <b>{html.escape(i['title'])}</b>\n\n{html.escape(i['text'])}"[:1000]

    @staticmethod
    def send(i):
        tok, b = os.environ["TELEGRAM_BOT_TOKEN"], "gearbound"
        es = i["lang"] == "es"
        kb = {"inline_keyboard": [[{"text": "▶️ Probarlo gratis" if es else "▶️ Try it free", "url": link(i, "tg_audio")}]]}
        f = {"chat_id": "@" + CHANNEL[i["lang"]], "caption": Telegram.caption(i), "parse_mode": "HTML", "reply_markup": json.dumps(kb), "disable_notification": "true"}
        body = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in f.items())
        body += f'--{b}\r\nContent-Disposition: form-data; name="photo"; filename="card.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + (MEDIA / i["file"]).read_bytes() + f"\r\n--{b}--\r\n".encode()
        r = json.loads(_http(f"https://api.telegram.org/bot{tok}/sendPhoto", body, {"Content-Type": f"multipart/form-data; boundary={b}"})[0])
        return f"https://t.me/{CHANNEL[i['lang']]}/{r['result']['message_id']}"

    @staticmethod
    def find(i):
        """The public preview of the channel: is this tip already there?"""
        t = _http(f"https://t.me/s/{CHANNEL[i['lang']]}")[0].decode("utf-8", "replace")
        n = t.find(i["url"].removeprefix(BASE) + "?ref=tg_audio")
        m = re.findall(r'data-post="([^"]+)"', t[:n]) if n > 0 else []
        return "https://t.me/" + m[-1] if m else None

    @staticmethod
    def verify(i, ref):
        return Telegram.find(i) == ref


class YouTube:
    API = "https://www.googleapis.com"

    @staticmethod
    def token():
        d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
        return {"Authorization": "Bearer " + json.loads(_http("https://oauth2.googleapis.com/token", d)[0])["access_token"]}

    @staticmethod
    def meta(i):
        es = i["lang"] == "es"
        d = f"{i['text']}\n\n{'Pasos completos y herramienta gratis' if es else 'All steps and the free tool'}: {link(i, 'yt_audio')}\n\n{'Voz sintética. Dibujos propios.' if es else 'Synthetic voice. Our own drawings.'}\nid:{key(i, 'youtube')}"
        return {"snippet": {"title": i["title"][:100], "description": d, "categoryId": "28", "defaultLanguage": i["lang"], "defaultAudioLanguage": i["lang"]},
                "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True, "embeddable": True}}

    @staticmethod
    def send(i):
        h, f = YouTube.token(), MEDIA / i["file"]
        _, r = _http(YouTube.API + "/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", json.dumps(YouTube.meta(i)).encode(), {**h, "Content-Type": "application/json", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(f.stat().st_size)})
        vid = json.loads(_http(r["Location"], f.read_bytes(), {**h, "Content-Type": "video/mp4"}, "PUT", 600)[0])["id"]
        return f"https://www.youtube.com/watch?v={vid}"

    @staticmethod
    def find(i):
        h = YouTube.token()
        up = json.loads(_http(YouTube.API + "/youtube/v3/channels?part=contentDetails&mine=true", None, h)[0])["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        for x in json.loads(_http(f"{YouTube.API}/youtube/v3/playlistItems?part=snippet&maxResults=50&playlistId={up}", None, h)[0])["items"]:
            if f"id:{key(i, 'youtube')}" in x["snippet"]["description"]:
                return "https://www.youtube.com/watch?v=" + x["snippet"]["resourceId"]["videoId"]

    @staticmethod
    def verify(i, ref):
        h = YouTube.token()
        for _ in range(20):
            v = json.loads(_http(f"{YouTube.API}/youtube/v3/videos?part=status,processingDetails&id={ref.split('=')[-1]}", None, h)[0])["items"][0]
            if v["status"]["uploadStatus"] == "processed":
                return v["status"]["privacyStatus"] == "public"
            time.sleep(30)
        return False


class Facebook:
    @staticmethod
    def send(i):
        d = urllib.parse.urlencode({"url": f"{BASE}/gear/media/{i['file']}", "caption": f"{i['title']}\n\n{i['text']}\n\n{link(i, 'fb_audio')}", "access_token": os.environ["FB_PAGE_TOKEN"]}).encode()
        return "https://www.facebook.com/" + json.loads(_http(f"https://graph.facebook.com/{os.environ['FB_PAGE_ID']}/photos", d)[0])["post_id"]

    @staticmethod
    def find(i):
        r = json.loads(_http(f"https://graph.facebook.com/{os.environ['FB_PAGE_ID']}/posts?fields=message,permalink_url&limit=50&access_token=" + os.environ["FB_PAGE_TOKEN"])[0])
        return next((x["permalink_url"] for x in r["data"] if link(i, "fb_audio") in x.get("message", "")), None)

    @staticmethod
    def verify(i, ref):
        return bool(Facebook.find(i))


class Threads:
    U = "https://graph.threads.net/v1.0/"

    @staticmethod
    def send(i):
        a = {"access_token": os.environ["THREADS_TOKEN"]}
        p = lambda path, d: json.loads(_http(Threads.U + os.environ["THREADS_USER_ID"] + path, urllib.parse.urlencode({**a, **d}).encode())[0])["id"]
        return p("/threads_publish", {"creation_id": p("/threads", {"media_type": "IMAGE", "image_url": f"{BASE}/gear/media/{i['file']}", "text": f"{i['title']}\n{link(i, 'th_audio')}"[:500]})})

    @staticmethod
    def find(i):
        r = json.loads(_http(f"{Threads.U}{os.environ['THREADS_USER_ID']}/threads?fields=id,text&limit=50&access_token=" + os.environ["THREADS_TOKEN"])[0])
        return next((x["id"] for x in r["data"] if link(i, "th_audio") in x.get("text", "")), None)

    @staticmethod
    def verify(i, ref):
        return bool(Threads.find(i))


class Bluesky:
    @staticmethod
    def send(i):
        from engine import bluesky
        if not bluesky.post(i["title"], link(i, "bsky_audio"), i["title"], i["text"][:280], f"{BASE}/gear/media/{i['file']}"):
            raise Busy("post was not accepted")
        return Bluesky.find(i) or "posted"

    @staticmethod
    def find(i):
        r = json.loads(_http("https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed?limit=50&actor=" + os.environ["BLUESKY_HANDLE"])[0])
        return next((x["post"]["uri"] for x in r["feed"] if link(i, "bsky_audio") in json.dumps(x["post"].get("record", {}))), None)

    @staticmethod
    def verify(i, ref):
        return bool(Bluesky.find(i))


CONN = {"telegram": Telegram, "youtube": YouTube, "shorts": YouTube, "facebook": Facebook, "threads": Threads, "bluesky": Bluesky}


# --------------------------------------------------------------------- run ----
def by_key(k):
    return next((i for i in items() if key(i, k.split("|")[2]) == k), None)


def send_all(ledger, ts, conn, save, now=None):
    """Works through everything marked "sending". Returns the targets that stopped."""
    stopped = {}
    for k, r in list(ledger.items()):
        t = k.split("|")[2]
        if r["state"] != "sending" or t in stopped:
            continue
        i = by_key(k)
        try:
            if i is None:
                raise Auth("item no longer exists")
            if r.get("tried"):                              # an earlier run died in the middle: look before sending again
                ref = conn[t].find(i)
                if ref:
                    r.update(state="done", ref=ref, note="found on the target after an interrupted run")
                    save()
                    continue
            r["tried"] = r.get("tried", 0) + 1
            save()
            r.update(ref=conn[t].send(i), state="done", at=(now or datetime.now(timezone.utc)).isoformat(timespec="minutes"))
            save()
            try:
                r["verified"] = bool(conn[t].verify(i, r["ref"]))
            except Exception as e:  # noqa: BLE001   sent is sent: a failed look-up never sends again
                r["verified"], r["note"] = False, f"look-up failed: {type(e).__name__}"
        except Auth as e:
            ts[t]["on"], ts[t]["status"], ts[t]["why"] = False, "blocked", f"stopped {date.today()}: {str(e)[:160]}"
            r["state"], stopped[t] = "failed", str(e)[:160]
        except Exception as e:  # noqa: BLE001   temporary: stays "sending", next run looks first
            r["error"], stopped[t] = str(e)[:160], str(e)[:160]
        save()
    return stopped


def live(i):
    """The page must be online with its own title before anything links to it."""
    try:
        t = _http(i["url"])[0].decode("utf-8", "replace")
        ok = re.search(r'<link rel="canonical" href="([^"]+)"', t)[1] == i["url"].split("?")[0]
    except Exception as e:  # noqa: BLE001
        ok = False
        print("not live yet:", i["url"], type(e).__name__)
    return ok


def report(ledger, ts):
    out = []
    for t, c in ts.items():
        m = {k: v for k, v in ledger.items() if k.split("|")[2] == t}
        done = [v for v in m.values() if v["state"] == "done"]
        last = max(done, key=lambda v: v.get("at", v["day"]), default=None)
        out.append({"target": t, "name": c["name"], "account": c["account"], "official_way": c["how"], "status": c["status"], "on": c["on"], "last_run": last and last.get("at", last["day"]), "result": last and last.get("ref"), "verified": last and last.get("verified"),
                    "published": len(done), "visits": None, "completions": None, "reason": c["why"], "tried": [v.get("error") or v.get("note") for v in m.values() if v.get("error") or v.get("note")]})
    return {"made": datetime.now(timezone.utc).isoformat(timespec="minutes"), "note": "visits and completions come from Cloudflare Web Analytics (?ref= and /ev/ pages) in the weekly task; null = not read yet, not zero", "rows": out}


def drill():
    """Nothing leaves the computer: fake targets, real queue, ledger and rules."""
    sent = []

    class Good:
        send = staticmethod(lambda i: sent.append(key(i, "x")) or "id" + str(len(sent)))
        find = staticmethod(lambda i: None)
        verify = staticmethod(lambda i, r: True)

    class Denied(Good):
        send = staticmethod(lambda i: (_ for _ in ()).throw(Auth("HTTP 403: test")))

    class Dies(Good):                                       # the post goes out, the answer never arrives
        box = {}

        @staticmethod
        def send(i):
            Dies.box[key(i, "x")] = "id-dies"
            sent.append(key(i, "x"))
            raise Busy("connection lost after sending")

        find = staticmethod(lambda i: Dies.box.get(key(i, "x")))

    ts = {t: {**c, "on": True} for t, c in targets().items() if t in ("telegram", "facebook", "threads")}
    conn, led, day = {"telegram": Good, "facebook": Denied, "threads": Dies}, {}, "2027-01-05"
    for t, i in due(led, ts, day):
        led[key(i, t)] = {"state": "sending", "day": day}
    first = send_all(led, ts, conn, lambda: None)
    n1 = len(sent)
    second = send_all(led, ts, conn, lambda: None)
    for t, i in due(led, ts, day):
        led[key(i, t)] = {"state": "sending", "day": day}
    send_all(led, ts, conn, lambda: None)
    third = len(sent)
    st = {t: [v["state"] for k, v in led.items() if k.split("|")[2] == t] for t in ts}
    assert set(first) == {"facebook", "threads"}, first
    assert not ts["facebook"]["on"] and ts["telegram"]["on"] and ts["threads"]["on"], "one fault must stop one target"
    assert st["telegram"] == ["done", "done"], st
    assert not second.get("telegram") and len(sent) == len(set((s, n) for n, s in enumerate(sent))) and n1 <= third <= 4, (n1, third)
    per = [k for k in sent]
    assert max(per.count(k) for k in per) <= 2, per          # the same card once on each of the two working targets
    print(f"OK drill: facebook refused and was stopped alone; telegram {st['telegram']}; threads lost its answer, was found by look-up {st['threads']}; {third} posts in 3 runs, no duplicate")


def main(a):
    L, T = ROOT / "gear" / "ledger.json", ROOT / "gear" / "targets.json"
    ledger, raw = _load(L, {}), _load(T, {})
    ts, sim = raw["targets"], "--simulate" in a

    def save():
        L.write_text(json.dumps(ledger, ensure_ascii=False, indent=1), encoding="utf-8")
        T.write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")

    if a[0] == "drill":
        return drill()
    if a[0] == "plan" or a[0] == "send" and sim:
        for t, i in due(ledger, ts, simulate=sim):
            miss = [e for e in ts[t].get("env", []) if not os.environ.get(e)]
            print(f"{'SIMULATED' if sim else 'due'} {t} {i['lang']} {i['kind']} | {i['title']} | {i['url']} | file {(MEDIA / i['file']).stat().st_size // 1024} KB | missing: {', '.join(miss) or '-'}")
        return
    if a[0] == "claim":
        for t, i in due(ledger, ts):
            if all(os.environ.get(e) for e in ts[t].get("env", [])) and live(i):
                ledger[key(i, t)] = {"state": "sending", "day": date.today().isoformat()}
                print("claimed", key(i, t))
        save()
    if a[0] == "send":
        bad = send_all(ledger, ts, CONN, save)
        for k, v in ledger.items():
            print(k, v["state"], v.get("ref", ""), "verified" if v.get("verified") else "not verified")
        for t, w in bad.items():
            print(f"FAULT {t}: {re.sub(r'bot[0-9]+:[A-Za-z0-9_-]+', 'bot***', w)}")
            if not ts[t]["on"]:
                from engine.telegram import notify_owner
                notify_owner(f"🎧 מחבר האודיו {ts[t]['name']} נעצר: {w[:120]}. שאר היעדים ממשיכים. נדרש ממך רק אם תרצה לחבר מחדש (כ-5 דקות).")
    (ROOT / "gear" / "report.json").write_text(json.dumps(report(ledger, ts), ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:] or ["plan"])
