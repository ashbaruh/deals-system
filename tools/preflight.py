"""Before a Deals run touches anything (24.12.2026).
1. Price history: it lives only in the GitHub Actions cache. If the cache did not come back, a run would start from zero, save that as
   the newest copy, and post old deals, welcome messages and events again. So the run stops and Ash gets a message; the site stays as it is.
   A one-time miss fixes itself on the next run. If it is really gone: run.yml with new_history=true (restores what was posted, prices start over).
2. Price buckets that did not arrive: the run goes on, but nothing is marked "gone from the feed" on partial data.
    python -m tools.preflight [--new-history] [--feeds]"""
import os
import pathlib
import re
import sqlite3
import sys

sys.path.insert(0, ".")
DB = pathlib.Path("data/history.sqlite")
MIN_BYTES = 300_000_000


def history_ok(path=DB, min_bytes=MIN_BYTES) -> str:
    if not path.exists():
        return "price history was not restored from the cache"
    if path.stat().st_size < min_bytes:
        return f"price history is only {path.stat().st_size // 1_000_000} MB"
    try:
        db = sqlite3.connect(path)
        if not db.execute("SELECT 1 FROM prices LIMIT 1").fetchone() or not db.execute("SELECT 1 FROM posted LIMIT 1").fetchone():
            return "price history is empty"
    except sqlite3.DatabaseError as e:
        return f"price history cannot be read: {e}"
    return ""


def missing_feeds(cache="cache", workflow=".github/workflows/run.yml") -> list:
    want = re.search(r"feed: \[([^\]]+)\]", pathlib.Path(workflow).read_text(encoding="utf-8"))[1].split(",")
    alias = {"joom": "24374", "chicme": "25178"}
    return [w.strip() for w in want if not pathlib.Path(cache, f"products_{alias.get(w.strip(), w.strip())}.json.gz").exists()]


def main(args) -> int:
    if "--new-history" in args:
        from engine.bot import _setup
        from engine.core import History
        from engine.private_store import restore_memory
        hist = History()
        _setup(hist)
        print("new price history; posts restored:", restore_memory(hist.db))
    else:
        why = history_ok()
        if why:
            print(f"RUN STOPPED: {why}. Nothing was posted or changed. If this repeats on the next run, tell Claude: run.yml with new_history=true.")
            return 1
    if "--feeds" in args:
        gone = missing_feeds()
        if gone:
            print(f"product files that did not arrive in this run: {', '.join(gone)} (the site was updated from the others)")
            if os.environ.get("GITHUB_ENV"):
                with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as f:
                    f.write(f"FEED_MISSING={' '.join(gone)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
