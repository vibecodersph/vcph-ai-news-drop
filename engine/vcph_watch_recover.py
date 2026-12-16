#!/usr/bin/env python3
"""Watch for DeepSeek API recovery, then re-run today's held VCPH Daily Drop (Option A).

- Probes api.deepseek.com every 10 min until a real completion comes back.
- On recovery: runs the SAME command the Task Scheduler task uses (vcph_daily.bat),
  up to 3 attempts, 15 min apart.
- Verifies a fresh issue file + delivery markers, writes a receipt, exits.
- Gives up at 18:00 local (tomorrow's 09:00 run resumes the cadence anyway).
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import time
from pathlib import Path

import vcph_env

ENV = vcph_env.ENV_PATH
WATCH_LOG = vcph_env.LOG_DIR / "recovery-watch.log"
DROP_LOG = vcph_env.LOG_DIR / "daily-drop.log"
ISSUES = vcph_env.ISSUES_DIR
BAT = vcph_env.PROJECT_ROOT / "engine" / "vcph_daily.bat"
RECEIPT = vcph_env.STATE_DIR / "vcph_recovery_watch_receipt.json"
LOCK = vcph_env.STATE_DIR / "vcph_recovery_watch.lock"

POLL_SECONDS = 600
MAX_RUN_ATTEMPTS = 3
RUN_TIMEOUT = 1800
GIVE_UP_HOUR = 18


def log(msg: str) -> None:
    line = f"[recovery-watch] {dt.datetime.now().isoformat(timespec='seconds')} {msg}"
    print(line, flush=True)
    try:
        with WATCH_LOG.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def deepseek_key() -> str:
    for raw in ENV.read_text(encoding="utf-8", errors="replace").splitlines():
        raw = raw.strip()
        for prefix in ("VCPH_DEEPSEEK_API_KEY=", "DEEPSEEK_API_KEY="):
            if raw.startswith(prefix):
                val = raw.split("=", 1)[1].strip().strip('"').strip("'")
                if val:
                    return val
    return ""


def probe() -> tuple[bool, str]:
    key = deepseek_key()
    payload = json.dumps(
        {
            "model": "deepseek-flash",
            "messages": [{"role": "user", "content": "ping"}],
            "max_tokens": 4,
            "stream": False,
        }
    )
    proc = subprocess.run(
        [
            "curl", "-sS", "--http1.1", "--max-time", "40", "-X", "POST",
            "https://api.deepseek.com/v1/chat/completions",
            "-H", "Content-Type: application/json",
            "-H", f"Authorization: Bearer {key}",
            "-d", payload,
        ],
        capture_output=True, text=True,
    )
    body = proc.stdout or ""
    return ('"choices"' in body), body[:140].replace("\n", " ")


def issue_today() -> Path | None:
    today = dt.date.today()
    newest = None
    for f in ISSUES.glob("*.jpg"):
        if dt.date.fromtimestamp(f.stat().st_mtime) == today:
            if newest is None or f.stat().st_mtime > newest.stat().st_mtime:
                newest = f
    return newest


def drop_log_size() -> int:
    try:
        return DROP_LOG.stat().st_size
    except OSError:
        return 0


def tail_from(offset: int) -> str:
    try:
        with DROP_LOG.open("rb") as fh:
            fh.seek(max(0, offset))
            return fh.read().decode("utf-8", errors="replace")
    except OSError:
        return ""


def run_drop(attempt: int) -> dict:
    offset = drop_log_size()
    log(f"attempt {attempt}: launching vcph_daily.bat")
    t0 = time.time()
    try:
        subprocess.run(["cmd", "/c", str(BAT)], timeout=RUN_TIMEOUT, capture_output=True)
    except subprocess.TimeoutExpired:
        log(f"attempt {attempt}: run timeout after {RUN_TIMEOUT}s")
    dur = round(time.time() - t0, 1)
    chunk = tail_from(offset)
    summary = ""
    for line in chunk.splitlines():
        if line.startswith("SUMMARY:") or "[qa hold]" in line or "[error]" in line:
            summary = line.strip()
    issued = issue_today()
    markers = {
        "discord": "Posted to Discord" in chunk or "Posted poster to Discord" in chunk,
        "telegram": "Posted poster to Telegram" in chunk,
        "facebook": "facebook" in chunk.lower() and "post_id" in chunk.lower(),
    }
    log(f"attempt {attempt}: {dur}s issue_file={issued} markers={markers} last={summary[:160]!r}")
    return {"attempt": attempt, "duration_s": dur, "issue_file": str(issued) if issued else None,
            "markers": markers, "summary": summary}


def main() -> int:
    if LOCK.exists():
        log(f"lock present ({LOCK}); another watcher may be running - exiting")
        return 3
    LOCK.write_text(str(dt.datetime.now().isoformat()), encoding="utf-8")
    log("watcher armed (Option A: poll DeepSeek, then re-run today's held drop)")

    existing = issue_today()
    if existing:
        log(f"today's issue already on disk ({existing.name}); nothing to do")
        LOCK.unlink(missing_ok=True)
        return 0

    deadline = dt.datetime.combine(dt.date.today(), dt.time(GIVE_UP_HOUR, 0))
    attempts: list[dict] = []

    while dt.datetime.now() < deadline:
        ok, head = probe()
        log(f"probe ok={ok} head={head!r}")
        if ok:
            for attempt in range(1, MAX_RUN_ATTEMPTS + 1):
                result = run_drop(attempt)
                attempts.append(result)
                if result["issue_file"]:
                    RECEIPT.write_text(
                        json.dumps({"status": "recovered_and_posted", "finished_at": dt.datetime.now().isoformat(),
                                    "attempts": attempts}, indent=2),
                        encoding="utf-8",
                    )
                    log("SUCCESS: today's issue produced; receipt written")
                    LOCK.unlink(missing_ok=True)
                    return 0
                if attempt < MAX_RUN_ATTEMPTS:
                    log("run produced no issue; sleeping 15 min before retry")
                    time.sleep(900)
            RECEIPT.write_text(
                json.dumps({"status": "recovered_but_run_failed", "finished_at": dt.datetime.now().isoformat(),
                            "attempts": attempts}, indent=2),
                encoding="utf-8",
            )
            log("recovered but all run attempts failed; exiting for manual review")
            LOCK.unlink(missing_ok=True)
            return 1
        time.sleep(POLL_SECONDS)

    RECEIPT.write_text(
        json.dumps({"status": "gave_up_not_recovered", "finished_at": dt.datetime.now().isoformat(),
                    "attempts": attempts}, indent=2),
        encoding="utf-8",
    )
    log(f"DeepSeek still degraded at {GIVE_UP_HOUR}:00; giving up (tomorrow 09:00 resumes)")
    LOCK.unlink(missing_ok=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
