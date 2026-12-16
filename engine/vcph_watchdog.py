#!/usr/bin/env python3
"""VCPH Daily Drop watchdog: silent on success, Telegram alert on failure."""
from __future__ import annotations

import datetime as dt
import sqlite3
import urllib.error
import urllib.parse
import urllib.request

import vcph_env


def _alert(token: str, chat: str, message: str) -> None:
    if not token or not chat:
        return
    body = urllib.parse.urlencode({
        "chat_id": chat,
        "text": f"Daily Drop watchdog: {message}",
    }).encode()
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=body,
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            response.read()
    except Exception as exc:
        print(f"[watchdog] alert failed: {type(exc).__name__}: {exc}")


def _openai_status(api_key: str) -> int:
    request = urllib.request.Request(
        "https://api.openai.com/v1/models",
        headers={"Authorization": f"Bearer {api_key}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except Exception:
        return 0


def main() -> int:
    vcph_env.load_env()
    token = vcph_env.env_value("TELEGRAM_BOT_TOKEN") or ""
    chat = vcph_env.env_value("TELEGRAM_HOME_CHANNEL") or ""
    today = dt.date.today().isoformat()
    fails: list[str] = []

    try:
        con = sqlite3.connect(vcph_env.POSTED_DB_PATH)
        count, status = con.execute(
            "SELECT COUNT(*), MAX(discord_status) FROM issues WHERE issue_date = ?",
            (today,),
        ).fetchone()
        con.close()
    except Exception:
        count, status = "ERR", 0

    if count == "ERR":
        fails.append("db-unreadable")
    elif count == 0:
        fails.append("no-issue-today")
    elif str(status) not in {"200", "201", "202", "204"}:
        fails.append(f"delivery-held-status-{status}")

    if count in ("ERR", 0):
        log_file = vcph_env.LOG_DIR / "daily-drop.log"
        if not log_file.exists():
            fails.append("no-run-log")
        else:
            text = log_file.read_text(encoding="utf-8", errors="replace")[-200_000:]
            if any(marker in text for marker in (
                "qa hold", "timed out", "insufficient_quota", "no api key", "Traceback",
            )):
                fails.append("run-log-markers")

    api_key = vcph_env.env_value("OPENAI_API_KEY") or ""
    if api_key:
        code = _openai_status(api_key)
        if code != 200:
            fails.append(f"openai-key-{code}")

    if fails:
        message = ";".join(fails) + ";"
        print(f"[watchdog] {dt.datetime.now():%Y-%m-%d_%H:%M:%S} FAIL: {message}")
        _alert(token, chat, message)
        return 1
    print(
        f"[watchdog] {dt.datetime.now():%Y-%m-%d_%H:%M:%S} all clear "
        f"(issue {count} present, status {status}, logs clean)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
