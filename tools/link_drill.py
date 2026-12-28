"""Fire drill (28.12.2026): what happens to the real site when a page is not built? For every guide, one deal page and one event
page: take the page away from a copy of public/, run the repair of webgen/links.py, and check that nothing links to it.
Also checks the limit: a missing main page must NOT be hidden, the gate has to see it. Runs inside tools/gate.py on every Deals run
(a failure is reported, it does not hold the site) and by hand after a new guide: python3 -m tools.link_drill"""
import pathlib
import shutil
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools import data_check  # noqa: E402
from webgen import links  # noqa: E402


def broken(pub: pathlib.Path) -> list:
    keep, data_check.PUB = data_check.PUB, pub
    try:
        return data_check.broken_links()
    finally:
        data_check.PUB = keep


def run(src: pathlib.Path) -> list:
    out = []
    if broken(src):
        return []                              # the gate already reports this
    pages = [f for f in sorted(src.glob("*/guide/*.html")) if f.stem != "index"]
    for kind in ("deal", "event"):             # one that other pages really link to
        for f in sorted(src.glob(f"es/{kind}/*.html"))[:300]:
            if f'href="/es/{kind}/{f.stem}.html' in (src / "es" / "index.html").read_text(encoding="utf-8"):
                pages.append(f)
                break
    with tempfile.TemporaryDirectory() as tmp:
        pub, data = pathlib.Path(tmp) / "public", pathlib.Path(tmp) / "data"
        for f in [*pages, src / "es" / "coupons.html"]:
            rel = f.relative_to(src)
            shutil.rmtree(pub, ignore_errors=True)
            shutil.rmtree(data, ignore_errors=True)
            shutil.copytree(src, pub)
            data.mkdir()
            links.finish(pub, data)            # learns which guides exist
            (pub / rel).unlink()
            links.finish(pub, data)
            left = broken(pub)
            if rel.name == "coupons.html":
                if not left:
                    out.append("link drill: a missing main page was hidden from the gate")
            elif left:
                out.append(f"link drill: without /{rel} the site would freeze: {left[0]}")
            elif rel.parts[1] == "guide" and f"/{rel.with_suffix('')} " not in (pub / "_redirects").read_text(encoding="utf-8"):
                out.append(f"link drill: /{rel} would answer 404 instead of leading to its category")
    return out


def main() -> int:
    bad = run(ROOT / "public")
    print("\n".join(bad) or "OK: link drill")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
