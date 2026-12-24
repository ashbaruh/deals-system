"""Tell Ash that a run found a fault. GitHub's own failure emails never reached him (checked in his Gmail, 24.12.2026).
A private Telegram message from the deals bot; if that cannot be delivered, a GitHub issue assigned to him (those do arrive by email).
    python -m tools.alert <file with the check's output>     |     python -m tools.alert --test"""
import os
import pathlib
import subprocess
import sys

sys.path.insert(0, ".")
from engine import bot  # noqa: E402
from engine.telegram import _call  # noqa: E402

HEAD = "⚠️ dealim: בדיקה אוטומטית מצאה תקלה.\nאם התקלה חדשה, הגרסה הקודמת של האתר נשארה באוויר. אפשר להעביר את ההודעה ל-Claude."


def telegram(text: str) -> bool:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    try:
        bot.ensure_owner()
        chat = os.environ.get("TELEGRAM_OWNER_CHAT_ID")
        return bool(token and chat and _call(token, "sendMessage", {"chat_id": chat, "text": text, "disable_web_page_preview": "true"}).get("ok"))
    except Exception as e:  # noqa: BLE001
        print("telegram alert:", type(e).__name__)
        return False


def issue(text: str) -> bool:
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    owner = repo.split("/")[0]
    r = subprocess.run(["gh", "issue", "create", "-R", repo, "-t", "dealim: בדיקה אוטומטית מצאה תקלה", "-b", text, "-a", owner], capture_output=True, text=True)
    return r.returncode == 0


def main() -> int:
    if sys.argv[1:] == ["--test"]:
        text = "✅ dealim: הודעת בדיקה. מעכשיו תקלות באתר יגיעו לכאן."
    else:
        f = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
        rows = f.read_text(encoding="utf-8").splitlines() if f and f.exists() else []
        rows = [r for r in rows if r.strip() and not r.startswith(("OK", "gate: OK", "site pages", "self-heal: nothing", "market rates: not", "telegram ", "check.json", "202"))]
        text = HEAD + "\n\n" + ("\n".join(rows)[:2500] or "אין פירוט: שלב בריצה נכשל.")
    run = os.environ.get("GITHUB_RUN_ID")
    if run:
        text += f"\n\nhttps://github.com/{os.environ.get('GITHUB_REPOSITORY', '')}/actions/runs/{run}"
    how = "telegram" if telegram(text) else "issue" if issue(text) else ""
    print("alert sent by", how or "NOTHING")
    return 0 if how else 1


if __name__ == "__main__":
    sys.exit(main())
