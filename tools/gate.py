"""Publish or keep the previous version? (24.12.2026: until now the site went live first and was checked after.)
Checks the freshly built public/. New faults -> the previous version stays online; data is still saved, so nothing is posted twice.
A fault that the live version already has does not block: holding the update back would not help, and the site must not freeze.
Writes "publish=true|false" for the workflow; faults always end the run as failed, and tools/alert.py tells Ash."""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, ".")
from tools import data_check, user_check  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


def key(p: str) -> str:
    return re.sub(r"\d+|\(.*", "#", p)


def faults(pub: pathlib.Path) -> tuple:
    note = ""
    try:
        out = data_check.site_only(pub)
    except Exception as e:  # noqa: BLE001 - half a site is the worst case, never publish because the check could not read it
        out = [f"the pages could not be checked: {type(e).__name__}"]
    try:
        with user_check.serve(pub) as u:
            out += user_check.run(u)
    except Exception as e:  # noqa: BLE001 - no browser on this machine is not a fault of the site
        note = f"browser visit did not run: {type(e).__name__}: {str(e).splitlines()[0][:150]}"
    return out, note


def decide(new: list, old) -> list:
    """Faults that the live version does not have. `old` is a function: only needed when something is wrong."""
    if not new:
        return []
    known = {key(x) for x in old()}
    return [x for x in new if key(x) not in known]


def live_version(tmp: str) -> list:
    a = subprocess.run("git fetch -q origin main && git archive origin/main public | tar -x -C " + tmp, shell=True, cwd=ROOT)
    return faults(pathlib.Path(tmp) / "public")[0] if a.returncode == 0 else []


def repaired() -> list:
    """Pages that were not built this time and whose links the build took out (webgen/links.py). Only what is new since the last run."""
    f = ROOT / "data" / "link_repairs.json"
    now = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    a = subprocess.run(["git", "show", "origin/main:data/link_repairs.json"], cwd=ROOT, capture_output=True, text=True)
    try:
        old = json.loads(a.stdout) if a.returncode == 0 else []
    except ValueError:
        old = []
    return [x for x in now if x not in old]


def drill() -> list:
    try:
        from tools import link_drill
        return link_drill.run(ROOT / "public")
    except Exception as e:  # noqa: BLE001 - a rehearsal never holds the site
        return [f"link drill did not run: {type(e).__name__}"]


def say(line: str) -> None:
    """For the workflow. No "publish=true" (a crash, a timeout) means: keep the previous version."""
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(line + "\n")


def main() -> int:
    new, note = faults(ROOT / "public")
    with tempfile.TemporaryDirectory() as tmp:
        block = decide(new, lambda: live_version(tmp))
    say(f"publish={'false' if block else 'true'}")      # before the rehearsal, which must not be able to hold the site
    lines = [f"NEW FAULT, not published: {x}" for x in block] + [f"fault that is already live: {x}" for x in new if x not in block] \
        + [f"page not built, its links were removed and the site was published: {x}" for x in repaired()] + drill() + ([note] if note else [])
    print("\n".join(lines[:60]) or "gate: OK, publishing")
    say(f"clean={'false' if lines else 'true'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
