#!/usr/bin/env python3
"""Redeliver an archived issue's Telegram + Discord posts without regenerating.

Use when a run archived an issue but delivery was held (content validation or
QA hold) and Viron approves sending the existing artifacts. The Facebook
helper is NOT touched here (it is idempotent per issue on its own).

Usage:
    python vcph_redeliver_issue.py --issue-id ID     # specific archived issue
    python vcph_redeliver_issue.py                   # latest archived issue
"""
import argparse
import json
import os
import sqlite3
import sys

import ai_news_discord as m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--issue-id", default=None)
    ap.add_argument("--db", default=m.POSTED_DB_PATH)
    args = ap.parse_args()

    con = sqlite3.connect(args.db)
    if args.issue_id:
        row = con.execute(
            "SELECT id, issue_number, stories_json, voice_json, cover_image_path, discord_status "
            "FROM issues WHERE id=?", (args.issue_id,)).fetchone()
    else:
        row = con.execute(
            "SELECT id, issue_number, stories_json, voice_json, cover_image_path, discord_status "
            "FROM issues ORDER BY id DESC LIMIT 1").fetchone()
    if not row:
        print("no issue found")
        sys.exit(1)
    issue_id, issue_num, stories_json, voice_json, cover_path, prev_status = row
    stories = json.loads(stories_json or "[]")
    voice = json.loads(voice_json or "{}")
    image_ok = bool(cover_path and os.path.exists(cover_path))
    print(f"Redelivering issue #{issue_num} (id {issue_id}); image: {cover_path} (exists={image_ok}); prev discord_status={prev_status}")
    if not image_ok:
        print("[warn] cover image missing; text-only artifacts will be used")

    payload = m.build_embed(stories, voice=voice, include_image=True)
    telegram_md, telegram_img = m.write_telegram_artifacts(
        payload, cover_path if image_ok else None)
    with open(telegram_md, encoding="utf-8") as f:
        tg_text = f.read()
    print(f"Telegram artifact: {telegram_md}")
    try:
        sent = m._post_to_telegram_bot(tg_text, telegram_img)
        print("Telegram posted:", sent)
    except Exception as e:
        print(f"[warn] Telegram post failed: {e}")

    status = m.post_to_discord_with_named_attachment(payload, cover_path if image_ok else None)
    print(f"Discord status: {status} | success: {m.discord_delivery_succeeded(status)}")
    con.execute("UPDATE issues SET discord_status=? WHERE id=?", (str(status), issue_id))
    con.commit()
    con.close()
    print("done")


if __name__ == "__main__":
    main()
