"""No page may link to a page that was not built (28.12.2026, Ash: "this must never happen again").
A guide lost its third product, was not built, the deal pages still linked to it, and the gate froze the whole site for hours.
Last step of every build, for every guide, present and future, without the guide's own code having to remember anything:
1. A guide that was published once never answers 404: while it is not built, its address leads to its category (302, _redirects).
2. Links to a missing guide, deal or event page are taken out or pointed at the nearest page that exists.
3. What was repaired is written to data/link_repairs.json; tools/gate.py publishes the site and tells Ash once.
Only small gaps are repaired. A missing main page, or more than MAX_TARGETS missing pages, is a real fault: it stays, and the gate blocks it."""
import json
import re

MAX_TARGETS = 5
HREF = re.compile(r'href="(/[^/"][^"]*)"')
KIND = re.compile(r"^/(\w\w)/(guide|deal|event)/[^/]+$")
A = r'<a\b[^>]*href="{t}(?:[?#][^"]*)?"[^>]*>'


def exists(out, href: str) -> bool:
    p = out / re.split(r"[?#]", href)[0].strip("/")
    return p.is_file() or p.with_name(p.name + ".html").is_file() or (p / "index.html").is_file()


def _guides(out) -> dict:
    """{address: category page} of the guides in this build. The category is the tab that is lit on the guide."""
    found = {}
    for f in sorted(out.glob("*/guide/*.html")):
        if f.stem != "index":
            lang = f.parts[-3]
            m = re.search(r'<a class="on" href="(/\w\w/(?:niche/|talia)[^"?#]*)', f.read_text(encoding="utf-8"))
            found[f"/{lang}/guide/{f.stem}"] = m.group(1).removesuffix(".html") if m else f"/{lang}/"
    return found


def _fallback(out, target: str, known: dict) -> str:
    to = known.get(target.removesuffix(".html"), "")
    return to if to and exists(out, to) else f"/{target.split('/')[1]}/"


def _fix(out, page: str, target: str, known: dict) -> str:
    a = A.format(t=re.escape(target))
    kind = KIND.match(target).group(2)
    if kind == "deal":
        return re.sub(a + r"(.*?)</a>", r"<span>\1</span>", page, flags=re.S)
    if kind == "guide":                        # a line or a banner that only advertises the guide goes away with it
        page = re.sub(r"<p\b[^>]*>\s*" + a + r"(?:(?!</a>).)*</a>\s*</p>", "", page, flags=re.S)
        page = re.sub(r'<a\b(?=[^>]*display:block)[^>]*href="' + re.escape(target) + r'(?:[?#][^"]*)?"[^>]*>(?:(?!</a>).)*</a>', "", page, flags=re.S)
    return re.sub(r'href="' + re.escape(target) + r'(?:[?#][^"]*)?"', f'href="{_fallback(out, target, known)}"', page)


def finish(out, data) -> list:
    """-> the missing pages whose links were repaired."""
    reg = data / "guide_pages.json"
    known = json.loads(reg.read_text(encoding="utf-8")) if reg.exists() else {}
    now = _guides(out)
    merged = {**known, **now}
    if merged != known:
        reg.write_text(json.dumps(merged, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    away = [g for g in sorted(merged) if g not in now]
    if away:
        r = out / "_redirects"
        old = r.read_text(encoding="utf-8") if r.exists() else ""
        r.write_text(old + "".join(f"{g}{x} {_fallback(out, g, merged)} 302\n" for g in away for x in ("", ".html")), encoding="utf-8")

    where = {}
    for f in out.glob("**/*.html"):
        for h in set(HREF.findall(f.read_text(encoding="utf-8"))):
            if not exists(out, h):
                where.setdefault(re.split(r"[?#]", h)[0], []).append(f)
    fixable = sorted(t for t in where if KIND.match(t))
    if len(fixable) > MAX_TARGETS:
        fixable = []
    for t in fixable:
        for f in where[t]:
            f.write_text(_fix(out, f.read_text(encoding="utf-8"), t, merged), encoding="utf-8")
    log = data / "link_repairs.json"
    rows = sorted({t.removesuffix(".html") for t in fixable} | set(away))
    text = json.dumps(rows, ensure_ascii=False, indent=1)
    if not log.exists() or log.read_text(encoding="utf-8") != text:
        log.write_text(text, encoding="utf-8")
    return rows
