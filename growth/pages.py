"""Audio growth pages (29.12.2026): six question pages, the scenario library, five small calculators as widgets, the embed page,
an audio sitemap with true dates. English and Spanish. Texts: growth/topics.py. Figures: growth/data.js, computed by the engine on every build.
One call from webgen/build.py (last step before the links check) and nothing else: the links from the other audio pages are added to the finished files.
Turning it off = removing that call.
Rules: no buy links, `?ref=` for other sites, `?slot=` inside ours, the widgets count nobody (no-transform keeps Cloudflare's beacon out of them)."""
import hashlib
import html
import json
import re
import subprocess
from datetime import date
from pathlib import Path

from webgen.audio_shell import TOOL
from growth.models import MODELS, T as MT
from growth.topics import AMP, CMP, D, EMB, HOW, KEF, TVT, LIB, PAGES, TAB, W

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://dealim.net"
LANGS = ("en", "es")
e = html.escape
WIDGETS = ("amp", "spl", "layout", "sub", "compare")
HEIGHT = {"amp": 780, "spl": 900, "layout": 940, "sub": 800, "compare": 960, "full": 760}      # between a phone and a wide page: a narrow frame scrolls a little inside, the automatic height fits both
AUTO = "<script>addEventListener('message',function(e){if(e.origin==='https://dealim.net'&&e.data&&e.data.gcH)document.querySelectorAll('iframe').forEach(function(f){if(f.contentWindow===e.source)f.style.height=e.data.gcH+'px'})})</script>"
FIRST = {"amp": "a=marantz-pm6007&sp=polk-audio-monitor-xt20&d=3", "spl": "w=50&s=87&d=3", "layout": "sofa=wall&sides=both&ceil=no", "sub": "sp=polk-audio-monitor-xt20&a=cambridge-audio-axa35&sb=elac-debut-3-0-ds103", "compare": "kind=speaker&x=polk-audio-monitor-xt20&y=mission-lx-1-mkii"}
CSS = """<style>.gc{border:1px solid var(--line);background:var(--card);border-radius:14px;padding:16px;margin:14px 0;min-height:var(--h,420px)}
.gcf{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:12px 16px;align-items:start}.gcl{min-width:0;position:relative}.gcl>label{display:block;font-weight:600;font-size:.92rem;margin-bottom:4px}
.gc input,.gc select,.gc button,.gk select,.gk button,.gk textarea,.gfi{font:inherit;color:inherit;background:var(--page);border:1px solid var(--line);border-radius:10px;padding:9px 11px;min-height:44px;width:100%;box-sizing:border-box}.gcr{display:flex;gap:8px}.gcr select{width:auto}
.gcs{position:absolute;z-index:5;inset-inline:0;background:var(--card);border:1px solid var(--line);border-radius:10px;box-shadow:0 8px 24px rgba(0,0,0,.18);max-height:300px;overflow:auto}.gcs[hidden]{display:none}.gcs button{border:0;border-radius:0;text-align:start;background:none;cursor:pointer}.gcs button:hover,.gcs button:focus{background:var(--page)}.gcs p{margin:0;padding:10px}
.gc details summary{cursor:pointer;font-size:.9rem;padding:10px 0;text-decoration:underline}.gc details .gcl{margin-bottom:8px}.gco{margin-top:14px;border-top:1px solid var(--line);padding-top:12px}.gch{margin:0 0 6px;font-size:1.08rem;border-inline-start:5px solid #69707d;padding-inline-start:10px}.gch.ok{border-color:#0c8a4a}.gch.cond,.gch.need{border-color:#c98500}.gch.no{border-color:#c4261b}
.gco ul{margin:6px 0;padding-inline-start:20px}.gco li{margin:4px 0}.gcw{overflow-x:auto}.gco table{border-collapse:collapse;width:100%;font-size:.93rem}.gco th,.gco td{border-bottom:1px solid var(--line);padding:7px 8px;text-align:start;vertical-align:top}.gcn{color:var(--muted);font-size:.88rem;margin:8px 0}.gco a{text-decoration:underline}
.gca{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:10px 0 0}.gca a{padding:10px 0;font-weight:600}.gca button{width:auto;cursor:pointer}.gk .gcf{margin:12px 0}.gk iframe{display:block}.gfi{max-width:420px;margin:6px 0 10px}
.gcy{list-style:none;padding:0!important}.gcy li{border-top:1px solid var(--line);padding:7px 0;margin:0!important}.gcy b{display:inline-block;min-width:3.4em}.gcy li.no{color:var(--muted)}.gk textarea{min-height:120px}
.gsc{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:14px}.gsc article{border:1px solid var(--line);background:var(--card);border-radius:14px;padding:14px 16px;scroll-margin-top:70px}.gsc h3{margin:0 0 6px;font-size:1.05rem}.gsc p{margin:6px 0}.gsc ul{margin:4px 0;padding-inline-start:18px}.gsc .m{font-size:.86rem;color:var(--muted)}.gsc .r{font-weight:700}
</style>"""
WCSS = """[hidden]{display:none!important}*{box-sizing:border-box}body{margin:0;background:var(--card);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}a{color:inherit}h1{font-size:1.1rem;margin:0;padding:14px 16px 0}.gc{border:0;margin:0;border-radius:0;min-height:0}.by{margin:0;padding:0 16px 14px;font-size:.86rem;color:var(--muted)}"""
FIND = "<script>document.querySelectorAll('.gfi').forEach(function(n){var r=n.parentNode.querySelectorAll('tbody tr');n.addEventListener('input',function(){var q=n.value.toLowerCase().split(/\\s+/);r.forEach(function(t){var s=t.firstChild.textContent.toLowerCase();t.hidden=!q.every(function(x){return s.indexOf(x)>-1})})})})</script>"
_D = _OFF = None


def data():
    global _D
    if _D is None:
        _D = json.loads(subprocess.run(["node", str(ROOT / "growth" / "data.js")], capture_output=True, text=True, timeout=60, check=True, encoding="utf-8").stdout)
        n = _D["n"]
        for k, s in (("88", 88), ("82", 82)):       # figures quoted in the text come from the same table: 3 m
            a, b = next(r for r in _D["tables"]["watts"] if r[0] == s)[2]
            n[f"w{k}a"], n[f"w{k}b"] = a, b
        p, x = _D["tables"]["power"], next((r for r in _D["tables"]["power"] if r[8] == "kef-ls50-meta"), _D["tables"]["power"][0])      # the worked example of the method, from the same table
        n.update(pwx=n["spk"] - n["pw"], pwt=len(_D["tables"]["powertop"]), pwlo=_D["tables"]["powertop"][0][2], pwhi=_D["tables"]["powertop"][-1][2], ex=x[0], exs=x[2], exa=x[4][1][0], exb=x[4][1][1])
    return _D


def ver():
    return hashlib.sha1(b"".join((ROOT / x).read_bytes() for x in ("gear/engine.js", "gear/i18n.js", "growth/calc.js", "gear/catalog.json"))).hexdigest()[:8]


def f(s):                                     # {name} from the counts; anything else stays as it is
    for k, v in data()["n"].items():
        s = s.replace("{" + k + "}", str(v))
    return s


def url(lang, key):
    return f"/{lang}/audio/{(LIB if key == 'lib' else PAGES[key])[lang]['slug']}"


def title(lang, key):
    return LIB[lang]["title"].format(n=len(data()["scenarios"])) if key == "lib" else f(PAGES[key][lang]["title"])


def ready():
    """The deals site must go out even when something here breaks: no data, no pages and no links to them."""
    global _OFF
    if _OFF is None:
        try:
            _OFF = not data()["scenarios"]
        except Exception as x:
            print("audio growth pages left out:", str(getattr(x, "stderr", "") or x)[-400:])
            _OFF = True
    return not _OFF


def keep_last(out, ref="HEAD"):
    """The figures could not be computed today: the pages, calculators and data of the last published build stay (Ash, 29.12.2026: these pages must not disappear in a deals run).
    public/ is committed, so the last version is always in git. Returns the number of files put back."""
    want = [f"{url(l, k)[1:]}.html" for l in LANGS for k in [*PAGES, "lib"]] + [f"{l}/audio/w/{k}.html" for l in LANGS for k in WIDGETS] + [f"ev/{l}-calc-{k}.html" for l in LANGS for k in WIDGETS] + ["en/audio/embed.html", "es/audio/insertar.html", "growth/calc.js", "growth/lite.json"]
    n = 0
    for p in want:
        r = subprocess.run(["git", "show", f"{ref}:public/{p}"], cwd=ROOT, capture_output=True)
        if r.returncode == 0 and r.stdout:
            (out / p).parent.mkdir(parents=True, exist_ok=True)
            (out / p).write_bytes(r.stdout)
            n += 1
    print(f"audio growth pages: kept the last published version, {n} of {len(want)} files")
    return n


def link_list(lang, skip=""):
    """Added to the list of common questions of every audio page: the internal way to these pages."""
    return "".join(f'<li><a href="{url(lang, k)}">{e(PAGES[k][lang]["h1"])}</a></li>' for k in PAGES if k != skip) + ("" if skip == "lib" or not ready() else f'<li><a href="{url(lang, "lib")}">{e(title(lang, "lib"))}</a></li>')


def scripts():
    v = ver()
    return f'<script src="/gear/engine.js?v={v}" defer></script><script src="/growth/calc.js?v={v}" defer></script>'


def calc(lang, kind, q="", h=0):
    return f'<div class="gc" data-calc="{kind}" data-lang="{lang}" data-q="{e(q)}" style="--h:{h or 480}px"><p class="gcn">{e(W[lang]["js"])}</p></div>'


def host(u, d):
    return f'<a href="{e(u)}" rel="noopener nofollow">{e(u.split("/")[2].removeprefix("www."))}</a>, {d}'


def table(lang, key):
    w, (h, cols, note) = W[lang], TAB[lang][key]
    rows, num = data()["tables"][key], (lambda x: str(x).replace(".", ",") if lang == "es" else str(x))
    yn = lambda x: w[x]
    if key == "watts":
        cols = [*cols, *(f"{m} m" + (f" ({round(m / .3048)} ft)" if lang == "en" else "") for m in (2, 3, 4, 5))]
        cells = [[f"{r[0]} dB", *(f"{a}–{b} W" if a != b else f"{a} W" for a, b in r[1:])] for r in rows]
    elif key in ("power", "powertop"):
        cells = [[r[0], *(f"{a}–{b}\u00a0W" if a != b else f"{a}\u00a0W" for a, b in r[4]), f"{num(r[2])} dB", f"{num(r[3])} Ω", f"{r[5][0]} W / {r[5][1]} Ω", (r[6], r[7])] for r in rows]
    elif key == "ohm4":
        cells = [[r[0], f"{num(r[2])} W" if r[2] else "–", f"{num(r[3])} W" if r[3] else "–", f"{num(r[4])} Ω" if r[4] else "–", (r[5], r[6])] for r in rows]
    elif key == "cross":
        cells = [[r[0], f"{num(r[2])} Hz", {"3": "±3 dB", "6": "−6 dB", "": w["ns"]}[r[3]], f"{r[4]} Hz", (r[5], r[6])] for r in rows]
    elif key == "min8":
        cells = [[r[0], f"{num(r[1])} Ω", f"{r[2]}\u00a0%" if lang == "es" else f"{r[2]}%", w["maker"] if r[3] else w["shop"], (r[4], r[5])] for r in rows]
    elif key == "min8bins":
        cells = [[w["under"].format(x=num(b)) if not a else w["over"].format(x=num(a)) if b > 9 else w["range"].format(a=num(a), b=num(b)), str(n)] for a, b, n in rows]
    elif key == "phono":
        cells = [[r[0], yn(r[2]), yn(r[3]), (r[4], r[5])] for r in rows]
    elif key == "subout":
        cells = [[r[0], yn(r[1]), yn(r[2]), (r[3], r[4])] for r in rows]
    elif key == "twosubs":
        cells = [[r[0], str(r[1]), {"own": w["yes"], "same": w["same"], "": w["nv"]}[r[2]], (r[3], r[4])] for r in rows]
    else:
        cells = [[r[0], (r[1], r[2])] for r in rows]
    body = "".join(f'<tr><th scope="row">{e(r[0])}</th>' + "".join(f"<td>{host(*c) if isinstance(c, tuple) else e(c)}</td>" for c in r[1:]) + "</tr>" for r in cells)
    t = f'<div class="gscr"><table class="gt"><thead><tr>{"".join(f"<th scope=col>{e(c)}</th>" for c in cols)}</tr></thead><tbody>{body}</tbody></table></div>'
    if len(cells) > 12 and key != "powertop":                       # long lists stay in the page for readers and crawlers, folded and searchable
        t = f'<details class="oldf"><summary>{e(w["show"].format(n=len(cells)))}</summary><input class="gfi" type="search" placeholder="{e(w["find"])}" aria-label="{e(w["find"])}">{t}</details>'
    return f'<h2>{e(f(h))}</h2>' + (f"<p>{e(f(note))}</p>" if note else "") + t


def model(lang, key):
    """The two tables of a speaker page: cases, and the amplifiers in them side by side. All from the engine."""
    from webgen import gear_pages as GP
    t, rows, num = MT[lang], data()["tables"]["models"][MODELS[key]["model"]][lang], (lambda x: str(x).replace(".", ",") if lang == "es" else str(x))
    big = lambda b: f"{b:,}" if lang == "en" else (f"{b:,}".replace(",", ".") if b > 9999 else str(b))
    pr = lambda y: ("≈ " if y["est"] else "") + (f"${big(y['price'])}" if lang == "en" else f"{big(y['price'])} €")
    a, seen = "", {}
    for r in rows:
        c = t["case"].format(b=big(r["b"]), d=r["d"], ft=round(r["d"] / .3048), v=t["v"][r["loud"]])
        li = "".join(f'<li><b>{e(y["name"])}</b>, {e(pr(y))}: ' + e(t["row"].format(t=y["fit"], c=t["conf"][y["conf"]], w="" if y["ok"] else t["cond"], lo=y["lo"], hi=y["hi"], need=y["need"], l=t["l"][y["level"]])) + "</li>" for y in r["picks"])
        a += f'<tr><th scope="row">{e(c)}<br><a href="{GP.url(lang, "route", "amp")}?{e(r["link"])}&amp;slot=art_{key}">{e(t["open"])}</a></th><td>{f"<ul>{li}</ul>" if li else e(t["none"])}</td></tr>'
        seen.update({y["id"]: y for y in r["picks"] if y["id"] not in seen})
    b = "".join(f'<tr><th scope="row">{e(y["name"])}</th><td>{num(y["w8"])} W</td><td>{num(y["w4"]) + " W" if y["w4"] else e(W[lang]["ns"])}</td><td>{e(t["load"][y["load"]])}</td><td>{host(*y["src"])}</td></tr>' for y in seen.values())
    th = lambda c: "".join(f"<th scope=col>{e(x)}</th>" for x in c)
    return (f'<h2>{e(t["h"])}</h2><p>{e(t["note"].format(day=min(y["day"] for r in rows for y in r["picks"])))}</p><div class="gscr"><table class="gt"><thead><tr>{th(t["cols"])}</tr></thead><tbody>{a}</tbody></table></div>'
            f'<h2>{e(t["h2"])}</h2><div class="gscr"><table class="gt"><thead><tr>{th(t["cols2"])}</tr></thead><tbody>{b}</tbody></table></div><p class="m">{e(t["hold"])}</p>')


def scn(i):
    return next((s for s in data()["scenarios"] if s["id"] == i), None)


def scn_url(lang, s):
    from webgen import gear_pages as GP
    return f'{GP.url(lang, "route", s["r"])}?{s["link"]}&slot=scn_{s["id"]}'


def page_body(lang, key):
    from webgen import gear_pages as GP
    p, w = PAGES[key], W[lang]
    v = p[lang]
    tool = GP.url(lang, "route", p["tool"][0]) + "?" + p["tool"][1] + f"&slot=art_{key}" if "tool" in p else ""
    top = f'<h2>{e(v["calc_h"])}</h2>' + calc(lang, p["calc"], p["q"]) if p["calc"] else f'<p><a class="gbtn" href="{e(tool)}">{e(v["cta"])}</a></p>'
    secs = "".join(f'<h2>{e(h)}</h2><ul>{"".join(f"<li>{e(f(x))}</li>" for x in xs)}</ul>' for h, xs in v["body"])
    rel = "".join(f'<li><a href="{url(lang, "lib")}#{i}">{e(scn(i)["out"][lang]["title"])}</a>: {e(scn(i)["out"][lang]["head"])}</li>' for i in p["scn"] if scn(i))
    tabs = [table(lang, t) for t in p["tables"]]
    if key in MODELS:                         # the table of cases answers the question, the checks explain it
        secs, tabs = model(lang, key) + secs, []
    if key == "watts":                        # the short table answers the question by itself, so it comes before the text
        how = "".join(f'<h2>{e(h)}</h2><ul>{"".join(f"<li>{e(f(x))}</li>" for x in xs)}</ul>' for h, xs in HOW[lang])
        secs, tabs = tabs[0] + tabs[1] + tabs[2] + how + secs, []
    if key == "min8":                         # the count is the answer: before the text. The list of models stays at the end
        secs, tabs = tabs[0] + secs, tabs[1:]
    return (GP.CSS + CSS + f'<article class="gp"><section class="gh"><h1>{e(f(v["h1"]))}</h1></section><p class="ga"><b>{e(w["ans"])}:</b> {e(f(v["short"]))}</p>{top}{secs}{"".join(tabs)}'
            f'<h2>{e(w["rel"])}</h2><ul>{rel}</ul><h2>{e(w["src"])}</h2><ul>{"".join(f"<li><a href={chr(34)}{e(u)}{chr(34)} rel=noopener>{e(n)}</a></li>" for n, u in p["src"])}</ul>'
            f'<p class="m">{e(w["upd"])}: {p.get("d", D)}. {e(GP.T[lang]["by"])}</p></article>' + GP._links(lang, key) + (scripts() if p["calc"] else "") + (FIND if tabs or key == "watts" else ""))


def card(lang, s):
    t, o = LIB[lang], s["out"][lang]
    x = f'<p class="r">{e(o.get("head", ""))}</p>'
    if s["r"] in ("build", "upgrade"):
        x += f'<p><b>{e(t["parts"])}:</b> {e(" + ".join(o["parts"]))}</p>'
    if o.get("why"):
        x += f'<p>{e(" ".join(o["why"]))}</p>'
    if o.get("notes"):
        x += "<ul>" + "".join(f"<li>{e(n)}</li>" for n in o["notes"][:3]) + "</ul>"
    if o.get("con"):
        x += f'<p><b>{e(t["con"])}:</b> {e(o["con"])}</p>'
    if o.get("free"):
        x += f'<p><b>{e(t["free"])}:</b> {e(o["free"][0])}</p>'
    if s["r"] == "build" and o.get("next"):
        x += f'<p>{e(o["next"])}</p>'
    if o.get("alt"):
        x += f'<p class="m"><b>{e(t["alt"])}:</b> {e(". ".join(o["alt"]))}</p>'
    src = " · ".join(f'<a href="{e(u)}" rel="noopener nofollow">{e(u.split("/")[2].removeprefix("www."))}</a>' for u in s["src"] if u)
    return (f'<article id="{s["id"]}"><h3>{e(o["title"])}</h3>{x}<p><b>{e(t["tip"])}:</b> {e(o["tip"])}</p>' + (f'<p class="m">{e(t["conf"])}: {e(o["conf"])}</p>' if o.get("conf") else "")
            + f'<p><a class="gbtn" style="padding:10px 16px" href="{e(scn_url(lang, s))}">{e(t["open"])}</a></p><p class="m">{e(t["src"])}: {src}</p></article>')


# Answers and worked examples inside the tool pages themselves (30.12.2026): the tool is drawn by a script, so without them a reader or a crawler without scripts saw only "Loading the tool…".
# (topics whose short answer is shown, scenarios of the library). Texts: gear/topics.py. Results: the engine, on every build. "" = /audio-setup.
SHOW = {"": (("ampmatch", "dialogue", "barstereo"), {"en": ("us-1000-both", "four-ohm-receiver", "more-watts"), "es": ("es-1000-films-open", "four-ohm-receiver", "more-watts")}),
        "build": (("barstereo", "sofa51"), {"en": ("us-1000-both", "us-1500-music", "us-2000-films"), "es": ("es-1000-films-open", "es-800-music-flat", "es-2000-films")}),
        "amp": ((), ("four-ohm-receiver", "more-watts")),
        "upgrade": (("boomy", "dialogue"), ("more-watts", "second-sub-sofa", "atmos-before-surround")),
        "check": (("ampmatch", "mains"), ("four-ohm-receiver", "turntable-no-phono", "active-on-amp")),
        "fix": (("dialogue", "boomy"), ()),
        "compare": ((), ("two-bookshelf", "sealed-or-ported-sub", "35-or-100-watts"))}
SHOW_T = {"en": ("Short answers", "Worked examples", "Calculated by the advisor from the sources listed in each example.", "Steps, sources and limits", "All {n} examples"),
          "es": ("Respuestas cortas", "Ejemplos resueltos", "Calculados por el asesor con las fuentes de cada ejemplo.", "Pasos, fuentes y límites", "Los {n} ejemplos")}


def shown(lang, r):
    from gear.topics import TOPICS
    from webgen import gear_pages as GP
    t, (topics, ids), out = SHOW_T[lang], SHOW[r], ""
    for k in topics:
        v = TOPICS[k][lang]
        src = " · ".join(f'<a href="{e(u)}" rel="noopener">{e(n)}</a>' for n, u in TOPICS[k]["src"][:2])
        steps = f'<ol>{"".join(f"<li><b>{e(a.rstrip('.'))}{"" if a.endswith("?") else "."}</b> {e(b)}</li>" for a, b in v["steps"])}</ol>' if r == "fix" else ""      # on the fixing page the steps are the example
        out += f'<h3>{e(v["h1"])}</h3><p>{e(v["short"])}</p>{steps}<p class="m"><a href="{GP.url(lang, "topic", k)}">{e(t[3])}</a>{" · " + src if src else ""}</p>'
    out = f"<h2>{e(t[0])}</h2>{out}" if out else ""
    if r == "amp":
        CONF = {"en": {"high": "high", "mid": "medium", "low": "low"}, "es": {"high": "alta", "mid": "media", "low": "baja"}}
        a, dec = AMP[lang], (lambda x: str(x).replace(".", ",") if lang == "es" else str(x))
        rows = "".join(f'<tr><th scope="row"><a href="{GP.url(lang, "route", "amp")}?sp={x[1]}">{e(x[0])}</a> <a href="{e(x[4])}" rel="noopener">↗</a></th><td>{e(", ".join(z for z in (a[8].format(z=x[2]["z"]), a[9].format(m=dec(x[2]["zm"])) if x[2].get("zm") else "", a[10].format(a=x[2]["w"], b=x[2]["wm"]) if x[2].get("w") else "") if z))}</td><td>'
                       + "<br>".join(e(f"{y[0]}: {a[6]} {y[1]}/100, {a[7]} {CONF[lang][y[2]]}{', ' + a[11] if y[5] != 'ok' else ''}") for y in x[3]) + "</td></tr>" for x in data()["tables"]["match"][lang] if x[3])
        out += f'<h2>{e(a[0])}</h2><p class="ga">{e(a[1])}</p><p>{e(a[2])}</p><h2>{e(a[3])}</h2><p>{e(a[4])}</p><div class="gscr"><table class="gt"><thead><tr>{"".join(f"<th scope=col>{e(c)}</th>" for c in a[5])}</tr></thead><tbody>{rows}</tbody></table></div><p><b>{e(MT[lang]["others"])}:</b> {" · ".join(f'<a href="{url(lang, k)}">{e(v[lang]["h1"])}</a>' for k, v in MODELS.items())}</p>'
    if r == "compare":
        h, p, h2, cols, rows = CMP[lang]
        src = " · ".join(f'<a href="{e(u)}" rel="noopener">{e(n)}</a>' for n, u in (KEF, TVT))
        out += (f'<h2>{e(h)}</h2><p>{e(f(p))}</p><h2>{e(h2)}</h2><div class="gscr"><table class="gt"><thead><tr>{"".join(f"<th scope=col>{e(c)}</th>" for c in cols)}</tr></thead><tbody>'
                + "".join(f'<tr><th scope="row">{e(x[0])}</th>' + "".join(f"<td>{e(c)}</td>" for c in x[1:]) + "</tr>" for x in rows) + f'</tbody></table></div><p class="m">{e(W[lang]["src"])}: {src}</p>')
    cards = [card(lang, s) for s in map(scn, ids[lang] if isinstance(ids, dict) else ids) if s]
    if cards:
        d = data()
        out += f'<h2>{e(t[1])}</h2><p class="m">{e(t[2])}{" " + e(LIB[lang]["price"].format(day=d["day"])) if r in ("", "build") else ""} <a href="{url(lang, "lib")}">{e(t[4].format(n=len(d["scenarios"])))}</a></p><div class="gsc">{"".join(cards)}</div>'
    css = "<style>" + next(x for x in CSS.split("\n") if x.startswith(".gsc")).replace("</style>", "") + "</style>"
    return f'{css}<section class="gp" id="answers">{out}</section>'


def lib_body(lang):
    from webgen import gear_pages as GP
    t, d = LIB[lang], data()
    out = "".join(f'<h2 id="{g}">{e(h)}</h2><div class="gsc">{"".join(card(lang, s) for s in d["scenarios"] if s["r"] == g)}</div>' for g, h in t["groups"].items())
    jump = " · ".join(f'<a href="#{g}">{e(h)}</a>' for g, h in t["groups"].items())
    return (GP.CSS + CSS + f'<div class="gp"><section class="gh"><h1>{e(t["h1"].format(n=len(d["scenarios"])))}</h1></section><p>{e(t["lead"])}</p><p>{jump}</p>{out}<p class="m">{e(t["price"].format(day=d["day"]))} {e(GP.T[lang]["by"])}</p></div>' + GP._links(lang, "lib"))


def code(lang, kind, fixed=False):
    n = EMB[lang]["w"][kind][0]
    return f'<iframe src="{BASE}/{lang}/audio/{"widget" if kind == "full" else "w/" + kind}" width="{480 if fixed else "100%"}" height="{HEIGHT[kind]}" style="border:0;max-width:100%" loading="lazy" title="{e(n)}"></iframe>'


def embed_body(lang):
    from webgen import gear_pages as GP
    t = EMB[lang]
    cfg = {l: {k: [EMB[l]["w"][k][0], EMB[l]["w"][k][1]] for k in EMB[l]["w"]} for l in LANGS}
    li = lambda xs: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
    js = ("(function(){var C=" + json.dumps(cfg, ensure_ascii=False).replace("<", "\\u003c") + ",H=" + json.dumps(HEIGHT) + ",g=function(i){return document.getElementById(i)},k=g('gek'),z=g('gez'),l=g('gel'),x=g('gec'),b=g('geb'),p=g('gep'),d=g('ged'),y=g('gey'),A=" + json.dumps(AUTO).replace("</", "<\\/") + ";"
          "function q(s){return s.replace(/&/g,'&amp;').replace(/\"/g,'&quot;')}"
          "function m(){var u='" + BASE + "/'+l.value+'/audio/'+(k.value==='full'?'widget':'w/'+k.value);x.value='<iframe src=\"'+u+'\" width=\"'+z.value+'\" height=\"'+H[k.value]+'\" style=\"border:0;max-width:100%\" loading=\"lazy\" title=\"'+q(C[l.value][k.value][0])+'\"></iframe>'+(y.value&&k.value!=='full'?'\\n'+A:'');"
          "d.textContent=C['" + lang + "'][k.value][1];b.textContent=b.getAttribute('data-a');var f=document.createElement('iframe');f.src=u.replace('" + BASE + "','');f.width=z.value;f.height=H[k.value];f.style.cssText='border:0;max-width:100%';f.title=C[l.value][k.value][0];p.textContent='';p.appendChild(f)}"
          "[k,z,l,y].forEach(function(n){n.addEventListener('change',m)});var h=location.hash.slice(1);if(H[h]){k.value=h;m()}"
          "b.addEventListener('click',function(){x.focus();x.select();var ok=function(){b.textContent=b.getAttribute('data-b')};if(navigator.clipboard)navigator.clipboard.writeText(x.value).then(ok,function(){});else{document.execCommand('copy');ok()}})})()")
    opt = "".join(f'<option value="{k}">{e(v[0])}</option>' for k, v in t["w"].items())
    kit = (f'<div class="gk"><div class="gcf"><div class="gcl"><label for="gek">{e(t["pick"])}</label><select id="gek">{opt}</select></div><div class="gcl"><label for="gez">{e(t["size"])}</label><select id="gez"><option value="100%">{e(t["sizes"][0])}</option><option value="480">{e(t["sizes"][1])}</option></select></div>'
           f'<div class="gcl"><label for="gey">{e(t["high"])}</label><select id="gey"><option value="">{e(t["highs"][0])}</option><option value="1">{e(t["highs"][1])}</option></select></div><div class="gcl"><label for="gel">{e(t["lang"])}</label><select id="gel">' + "".join(f'<option value="{l}"{" selected" if l == lang else ""}>{n}</option>' for l, n in (("en", "English"), ("es", "Español"))) + "</select></div></div>"
           f'<p id="ged" class="m">{e(t["w"]["amp"][1])}</p><div class="gcl"><label for="gec">{e(t["code"])}</label><textarea id="gec" rows="4" readonly style="font:14px/1.5 monospace">{e(code(lang, "amp"))}</textarea></div>'
           f'<p><button id="geb" class="gbtn" style="width:auto;background:#0b7a80;color:#fff" type="button" data-a="{e(t["copy"])}" data-b="{e(t["copied"])}">{e(t["copy"])}</button></p>'
           f'<h2>{e(t["prev"])}</h2><div id="gep" style="border:1px solid var(--line);border-radius:12px;overflow:hidden;min-height:{HEIGHT["amp"]}px">{code(lang, "amp").replace(BASE, "")}</div></div>')
    more = "Check the whole system" if lang == "en" else "Comprobar todo el equipo"
    lst = "".join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td></tr>' for a, b in t["w"].values())
    return (GP.CSS + CSS + f'<article class="gp"><section class="gh"><h1>{e(t["h1"])}</h1></section><p class="ga">{e(t["lead"])}</p>{kit}{li(t["facts"])}<div class="gscr"><table class="gt"><tbody>{lst}</tbody></table></div>'
            f'<h2>{e(t["how"])}</h2>{li(t["hows"])}<h2>{e(t["start"])}</h2><p>{e(t["starts"].replace("{more}", more))}</p><h2>{e(t["ex"])}</h2>{li(t["exs"])}<h2>{e(t["termh"])}</h2><p>{e(t["terms"])}</p></article>' + GP._links(lang, "embed") + f"<script>{js}</script>")


def widget(lang, kind):
    v, n = ver(), EMB[lang]["w"][kind]
    by = "Free tool by" if lang == "en" else "Herramienta gratis de"
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><meta name="referrer" content="no-referrer"><title>{e(n[0])}</title>{CSS}<style>{TOOL}{WCSS}</style></head>'
            f'<body><h1>{e(n[0])}</h1><div class="gc" data-calc="{kind}" data-lang="{lang}" data-embed="1" data-q="{e(FIRST[kind])}"></div><p class="by">{by} <a href="/{lang}/audio-setup?ref=aud_embed_{kind}" target="_blank" rel="noopener">Dealim Audio</a></p>'
            f'<script src="/gear/engine.js?v={v}" defer></script><script src="/growth/calc.js?v={v}" defer></script></body></html>')


def schema(lang, key):
    from webgen import gear_pages as GP
    u, home = BASE + url(lang, key), {"@type": "ListItem", "position": 1, "name": GP.T[lang]["h1"], "item": f"{BASE}/{lang}/audio-setup"}
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [home, {"@type": "ListItem", "position": 2, "name": LIB[lang]["h1"].format(n=len(data()["scenarios"])) if key == "lib" else PAGES[key][lang]["h1"], "item": u}]}
    if key == "lib":
        return [{"@context": "https://schema.org", "@type": "CollectionPage", "name": title(lang, key), "description": LIB[lang]["meta"], "inLanguage": lang, "url": u, "dateModified": D}, crumb]
    v = PAGES[key][lang]
    more = [{"@context": "https://schema.org", "@type": "Dataset", "name": f(v["data"]), "description": f(v["meta"]), "url": u, "inLanguage": lang, "isAccessibleForFree": True, "dateModified": PAGES[key].get("d", D), "creator": {"@type": "Organization", "name": "dealim.net", "url": BASE}, "variableMeasured": v["vars"]}] if "data" in v else []
    return more + [{"@context": "https://schema.org", "@type": "Article", "headline": v["h1"], "description": f(v["meta"]), "datePublished": PAGES[key].get("pub", D), "dateModified": PAGES[key].get("d", D), "inLanguage": lang, "author": {"@type": "Organization", "name": "dealim.net", "url": BASE}, "mainEntityOfPage": u, "image": f"{BASE}/{lang}/audio-setup.png", "citation": [x for _, x in PAGES[key]["src"]]}, crumb]


def sitemap(out):
    """Audio pages in a file of their own. lastmod = the day the content last changed, kept in data/audio_lastmod.json by fingerprint, so a daily build does not claim a daily change."""
    from webgen import gear_pages as GP
    reg = ROOT / "data" / "audio_lastmod.json"
    old = json.loads(reg.read_text(encoding="utf-8")) if reg.exists() else {}
    now, rows = {}, ""
    for lang in LANGS:
        for p, k in [(f"/{lang}/audio-setup", ("tool",)), *((GP.url(lang, "route", r), ("tool", r)) for r in GP.ROUTES), *((GP.url(lang, "topic", t), ("topic", t)) for t in GP.TOPICS), (GP.url(lang, "layouts"), ("layouts",)), (GP.url(lang, "catalog"), ("catalog",)), (GP.url(lang, "embed"), ("growth",)), *((url(lang, x), ("growth", x) if x != "lib" else ("catalog",)) for x in [*PAGES, "lib"])]:
            h, o = hashlib.sha1(source(*k).encode()).hexdigest()[:12], old.get(p, {})
            now[p] = o if o.get("h") == h else {"h": h, "d": date.today().isoformat()}
            rows += f'<url><loc>{BASE}{p}</loc><lastmod>{now[p]["d"]}</lastmod></url>'
    if now != old:
        reg.write_text(json.dumps(now, indent=0, sort_keys=True), encoding="utf-8")
    main = out / "sitemap.xml"                # the audio addresses that are in both files say the same true date in both
    if main.exists():
        t = main.read_text(encoding="utf-8")
        for p, o in now.items():
            t = re.sub(rf"(<loc>{re.escape(BASE + p)}</loc><lastmod>)[^<]*", rf"\g<1>{o['d']}", t)
        main.write_text(t, encoding="utf-8")
    (out / "sitemap-audio.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{rows}</urlset>', encoding="utf-8")
    return len(now)


def source(kind, key=""):
    """What one page is made of. Per page (30.12.2026): by file, a change to one guide gave all of them a new date and announced them all to IndexNow."""
    from webgen import gear_pages as GP
    r = lambda *x: "".join((ROOT / p).read_text(encoding="utf-8") for p in x)
    if kind == "topic":
        return str(GP.TOPICS[key])
    if kind == "layouts":
        return str(GP.LAY) + str([[GP.T[x][k] for k in ("l_h", "l_s", "l_n", "need", "rec")] for x in LANGS]) + str(GP.TOPICS["sofa51"]["src"])
    if kind == "catalog":
        return r("gear/catalog.json", "growth/scenarios.js")
    if kind == "growth":
        t = PAGES[key]["tables"] if key else []
        return str(PAGES[key] if key else EMB) + str([(TAB[x].get(k), data()["tables"][k]) for x in LANGS for k in t]) + (str(HOW) if key == "watts" else "") + (str(MT) + str(data()["tables"]["models"][MODELS[key]["model"]]) if key in MODELS else r("growth/calc.js"))
    return r("gear/app.js", "gear/engine.js", "gear/i18n.js") + str(SHOW.get(key)) + (str(CMP) if key == "compare" else str(AMP) if key == "amp" else "")


def llms():
    o = lambda k, h: f"- [{h}]({BASE}{url('en', k)}), [ES]({BASE}{url('es', k)})\n"
    return "## Audio answers with our own data\n" + "".join(o(k, v["en"]["h1"]) for k, v in PAGES.items()) + o("lib", title("en", "lib")) + f"- [Free calculators to embed]({BASE}/en/audio/embed), [ES]({BASE}/es/audio/insertar)\n\n"


def build(out, page):
    """Last step: everything the rest of the build wrote stays as it is, apart from the embed page, which gets the new kit at the same address."""
    from webgen import gear_pages as GP
    if ready():
        write(out, page)
    elif not keep_last(out):
        return
    finish(out)


def write(out, page):
    from webgen import gear_pages as GP
    d = data()
    for lang in LANGS:
        def put(path, t, desc, body, sch, alts):
            (out / path[1:]).with_suffix(".html").write_text(page(lang, path + ".html", t if len(t) > 48 else f"{t} | dealim.net", desc, body, alt_paths={**{l: a + ".html" for l, a in alts.items()}, "he": "/he/audio-setup.html"},
                                                                  active="audio", focus=("audio",), schema=sch, no_he=True, og_image=f"{BASE}/{lang}/audio-setup.png"), encoding="utf-8")
        for k in PAGES:
            put(url(lang, k), title(lang, k), f(PAGES[k][lang]["meta"]), page_body(lang, k), schema(lang, k), {l: url(l, k) for l in LANGS})
        put(url(lang, "lib"), title(lang, "lib"), LIB[lang]["meta"], lib_body(lang), schema(lang, "lib"), {l: url(l, "lib") for l in LANGS})
        put(GP.url(lang, "embed"), EMB[lang]["title"], EMB[lang]["meta"], embed_body(lang), None, {l: GP.url(l, "embed") for l in LANGS})
        w = out / lang / "audio" / "w"
        w.mkdir(exist_ok=True)
        for k in WIDGETS:
            (w / f"{k}.html").write_text(widget(lang, k), encoding="utf-8")
            (out / "ev" / f"{lang}-calc-{k}.html").write_text(f'<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>{lang} calc {k}</title>', encoding="utf-8")
    (out / "growth").mkdir(exist_ok=True)
    (out / "growth" / "calc.js").write_bytes((ROOT / "growth" / "calc.js").read_bytes())
    (out / "growth" / "lite.json").write_text(json.dumps(d["lite"], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def GP_url(lang, route):
    from webgen import gear_pages as GP
    return GP.url(lang, "route", route)


def finish(out):
    """Links from the other audio pages, headers, robots, sitemap: the same for a fresh build and for a kept one."""
    skip = {url(l, k) + ".html": k for l in LANGS for k in [*PAGES, "lib"]}
    for lang in LANGS:                        # every audio page ends with GP._links: our pages join its first list
        for p in [out / lang / "audio-setup.html", *(out / lang / "audio").glob("*.html")]:
            s = p.read_text(encoding="utf-8")
            a = s.find('<ul class="gl">')
            b = s.find("</ul>", a)
            if a > 0 and url(lang, "watts") not in s[a:b]:
                p.write_text(s[:b] + link_list(lang, skip.get("/" + p.relative_to(out).as_posix(), "")) + s[b:], encoding="utf-8")
        if ready():
            for k in SHOW:
                p = out / ((GP_url(lang, k) if k else f"/{lang}/audio-setup") + ".html")[1:]
                s = p.read_text(encoding="utf-8")
                mark = '<section class="gp" id="guides">'
                if 'id="answers"' not in s and s.count(mark) == 1:
                    p.write_text(s.replace(mark, shown(lang, k) + mark), encoding="utf-8")
    h = out / "_headers"
    h.write_text(h.read_text(encoding="utf-8") + "".join(f"/{l}/audio/w/*\n  Cache-Control: public, max-age=3600, no-transform\n  X-Robots-Tag: noindex\n" for l in LANGS) + "/growth/lite.json\n  X-Robots-Tag: noindex\n", encoding="utf-8")
    r = out / "robots.txt"
    r.write_text(r.read_text(encoding="utf-8") + f"Sitemap: {BASE}/sitemap-audio.xml\n", encoding="utf-8")
    t = out / "llms.txt"
    if ready():
        t.write_text(t.read_text(encoding="utf-8") + llms(), encoding="utf-8")
    print("audio growth:", 2 * (len(PAGES) + 2), "pages,", len(data()["scenarios"]) if ready() else "?", "scenarios,", sitemap(out), "urls in sitemap-audio.xml")
