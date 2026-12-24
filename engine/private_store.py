"""Private bot data (chat ids, alert keywords, communities that added the bot).

This repo and its Actions cache are public, so the data is encrypted with a key derived from TELEGRAM_BOT_TOKEN and kept
as one file on the "bot-state" branch. Without the token nobody can read it. If the token is ever replaced, the old data
cannot be opened (load raises). Never print chat ids or titles: Actions logs are public.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import urllib.error
import urllib.request

REPO = os.environ.get("GITHUB_REPOSITORY", "ashbaruh/deals-system")
BRANCH, FILE = "bot-state", "state.enc"
EMPTY = {"offset": 0, "alerts": [], "groups": {}, "meta": ""}


def ready() -> bool:
    return bool(os.environ.get("GITHUB_TOKEN") and os.environ.get("TELEGRAM_BOT_TOKEN"))


def _box():
    from cryptography.fernet import Fernet
    seed = b"dealim-bot-state-v1:" + os.environ["TELEGRAM_BOT_TOKEN"].encode()
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(seed).digest()))


def _api(method: str, path: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/{path}", method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                                          "Accept": "application/vnd.github+json", "User-Agent": "dealim-bot"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"{}")


def load() -> tuple[dict, str | None]:
    """(state, sha of the stored file). A missing file is an empty state; any other error is raised."""
    try:
        f = _api("GET", f"contents/{FILE}?ref={BRANCH}")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return json.loads(json.dumps(EMPTY)), None
        raise
    return {**EMPTY, **json.loads(_box().decrypt(base64.b64decode(f["content"])))}, f["sha"]


def _ensure_branch():
    try:
        _api("GET", f"git/ref/heads/{BRANCH}")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        # an unrelated, almost empty branch: a copy of main would be large and would be built by Cloudflare Pages
        tree = _api("POST", "git/trees", {"tree": [{"path": "README.md", "mode": "100644", "type": "blob",
                    "content": "Encrypted bot state. Written by engine/private_store.py. Do not edit.\n"}]})["sha"]
        commit = _api("POST", "git/commits", {"message": "[CF-Pages-Skip] bot state", "tree": tree, "parents": []})["sha"]
        _api("POST", "git/refs", {"ref": f"refs/heads/{BRANCH}", "sha": commit})


def save(state: dict, sha: str | None) -> str:
    """Write the state, return the new sha. If someone else wrote meanwhile, their alert subscriptions are merged in."""
    _ensure_branch()
    for attempt in range(3):
        body = {"message": "[CF-Pages-Skip] bot state", "branch": BRANCH,
                "content": base64.b64encode(_box().encrypt(json.dumps(state, ensure_ascii=False).encode())).decode()}
        if sha:
            body["sha"] = sha
        try:
            return _api("PUT", f"contents/{FILE}", body)["content"]["sha"]
        except urllib.error.HTTPError as e:
            if e.code not in (409, 422) or attempt == 2:
                raise
            other, sha = load()
            have = {(a[0], a[2]) for a in state["alerts"]}
            state["alerts"] += [a for a in other["alerts"] if (a[0], a[2]) not in have]
    raise RuntimeError("bot state not saved")


# ------------------------------------------- what was already posted ----
# history.sqlite lives only in the Actions cache. If it is lost, the channels would get old deals, welcome posts and events again.
# The two small tables that prevent it are kept here too, encrypted (24.12.2026). Restored by tools/preflight.py --new-history.
MEMORY, TABLES = "memory.enc", {"posted": 3, "state": 2}


def backup_memory(db) -> int:
    if not ready():
        return 0
    _ensure_branch()
    data = {t: [list(r) for r in db.execute(f"SELECT * FROM {t}").fetchall()] for t in TABLES}
    if not data["posted"]:
        return 0                                                # never replace a good copy with an empty one
    try:
        sha = next((f["sha"] for f in _api("GET", f"contents/?ref={BRANCH}") if f["name"] == MEMORY), None)
    except urllib.error.HTTPError:
        sha = None
    body = {"message": "[CF-Pages-Skip] posting memory", "branch": BRANCH,
            "content": base64.b64encode(_box().encrypt(json.dumps(data, ensure_ascii=False).encode())).decode()}
    if sha:
        body["sha"] = sha
    _api("PUT", f"contents/{MEMORY}", body)
    return len(data["posted"])


def restore_memory(db) -> int:
    f = _api("GET", f"contents/{MEMORY}?ref={BRANCH}")
    raw = f.get("content") or _api("GET", f"git/blobs/{f['sha']}")["content"]        # over 1 MB the first answer has no content
    data = json.loads(_box().decrypt(base64.b64decode(raw)))
    for t, n in TABLES.items():
        db.executemany(f"INSERT OR REPLACE INTO {t} VALUES({','.join('?' * n)})", data[t])
    db.commit()
    return len(data["posted"])
