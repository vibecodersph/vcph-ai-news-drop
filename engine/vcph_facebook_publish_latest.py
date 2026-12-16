#!/usr/bin/env python3
"""Publish the latest VCPH Daily Drop image post to Facebook, then add a links comment.

This is VPS-native and mirrors carousel-app's Facebook posting rail:
- upload image unpublished via /{page}/photos
- create one feed post with attached_media and the Facebook caption
- post the source links as the first comment via /{post_id}/comments

Secrets are loaded from environment or var/.env, but never printed.
Live publishing requires --publish. Default mode is --dry-run.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import secrets
import sqlite3
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import vcph_env

GRAPH_ROOT = "https://graph.facebook.com"
DEFAULT_GRAPH_VERSION = "v23.0"
TOKEN_ENV_KEYS = (
    "META_SYSTEM_USER_ACCESS_TOKEN_VIBECODERSPH",
    "FACEBOOK_SYSTEM_USER_ACCESS_TOKEN",
    "META_SYSTEM_USER_ACCESS_TOKEN",
    "FACEBOOK_ACCESS_TOKEN",
)
PAGE_TOKEN_ENV_KEYS = (
    "FACEBOOK_PAGE_ACCESS_TOKEN",
    "FB_PAGE_ACCESS_TOKEN",
)
PAGE_ID_ENV_KEYS = (
    "FACEBOOK_PAGE_ID",
    "VCPH_FACEBOOK_PAGE_ID",
)


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text(errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def first_env(keys: tuple[str, ...]) -> str:
    for key in keys:
        val = os.environ.get(key, "").strip()
        if val:
            return val
    return ""


def graph_version() -> str:
    return os.environ.get("FACEBOOK_GRAPH_API_VERSION", DEFAULT_GRAPH_VERSION).strip() or DEFAULT_GRAPH_VERSION


def graph_url(path: str) -> str:
    return GRAPH_ROOT + "/" + graph_version().strip("/") + "/" + path.lstrip("/")


def request_json(req: urllib.request.Request, timeout: int = 120) -> dict[str, Any]:
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", "replace")
            return json.loads(body) if body.strip() else {}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        raise RuntimeError(f"Graph request failed ({exc.code}): {detail[:500]}") from exc


def graph_get(path: str, token_value: str, params: dict[str, str] | None = None) -> dict[str, Any]:
    q = dict(params or {})
    q["access_token"] = token_value
    url = graph_url(path) + "?" + urllib.parse.urlencode(q)
    req = urllib.request.Request(url, headers={"User-Agent": "vcph-daily-drop/1.0"})
    return request_json(req, timeout=90)


def graph_post_form(path: str, token_value: str, params: dict[str, str], timeout: int = 120) -> dict[str, Any]:
    payload = dict(params)
    payload["access_token"] = token_value
    data = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request(
        graph_url(path),
        data=data,
        method="POST",
        headers={"User-Agent": "vcph-daily-drop/1.0"},
    )
    return request_json(req, timeout=timeout)


def graph_post_multipart(path: str, token_value: str, params: dict[str, str], file_field: str, file_path: Path) -> dict[str, Any]:
    boundary = "----vcphdaily" + secrets.token_hex(12)
    body = bytearray()
    payload = dict(params)
    payload["access_token"] = token_value
    for key, value in payload.items():
        body += ("--" + boundary + "\r\n").encode()
        body += ("Content-Disposition: form-data; name=\"" + key + "\"\r\n\r\n").encode()
        body += str(value).encode("utf-8") + b"\r\n"
    ctype = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    body += ("--" + boundary + "\r\n").encode()
    body += ("Content-Disposition: form-data; name=\"" + file_field + "\"; filename=\"" + file_path.name + "\"\r\n").encode()
    body += ("Content-Type: " + ctype + "\r\n\r\n").encode()
    body += file_path.read_bytes()
    body += ("\r\n--" + boundary + "--\r\n").encode()
    req = urllib.request.Request(
        graph_url(path),
        data=bytes(body),
        method="POST",
        headers={
            "User-Agent": "vcph-daily-drop/1.0",
            "Content-Type": "multipart/form-data; boundary=" + boundary,
        },
    )
    return request_json(req, timeout=600)


def resolve_page() -> tuple[str, str, str]:
    page_id_hint = first_env(PAGE_ID_ENV_KEYS)
    direct_page_token = first_env(PAGE_TOKEN_ENV_KEYS)
    if direct_page_token and page_id_hint:
        return page_id_hint, "configured page", direct_page_token

    system_token = first_env(TOKEN_ENV_KEYS)
    if not system_token:
        raise RuntimeError("Facebook token not configured on this host")

    data = graph_get("me/accounts", system_token, {"fields": "id,name,access_token"})
    pages = data.get("data") or []
    if not pages:
        raise RuntimeError("Facebook token has no managed pages")
    if page_id_hint:
        for page in pages:
            if str(page.get("id")) == page_id_hint:
                return str(page["id"]), str(page.get("name") or "configured page"), str(page["access_token"])
        raise RuntimeError("Configured Facebook page ID was not found among managed pages")
    if len(pages) > 1:
        raise RuntimeError("Multiple Facebook pages found. Set FACEBOOK_PAGE_ID on the VPS")
    page = pages[0]
    return str(page["id"]), str(page.get("name") or "configured page"), str(page["access_token"])


def latest_issue_from_db(db_path: Path) -> dict[str, Any]:
    if not db_path.exists():
        raise RuntimeError("Daily Drop SQLite DB not found: " + str(db_path))
    con = sqlite3.connect(str(db_path))
    con.row_factory = sqlite3.Row
    row = con.execute(
        """
        select id, issue_number, issue_date, posted_at, cover_image_path
        from issues
        order by posted_at desc
        limit 1
        """
    ).fetchone()
    if not row:
        raise RuntimeError("No issues found in Daily Drop DB")
    return dict(row)


def issue_from_db(db_path: Path, issue_id: str) -> dict[str, Any]:
    con = sqlite3.connect(str(db_path))
    con.row_factory = sqlite3.Row
    row = con.execute(
        """
        select id, issue_number, issue_date, posted_at, cover_image_path
        from issues
        where id = ?
        limit 1
        """,
        (issue_id,),
    ).fetchone()
    if not row:
        raise RuntimeError("Issue not found in Daily Drop DB: " + issue_id)
    return dict(row)


def parse_facebook_pack(path: Path) -> tuple[str, str]:
    if not path.exists():
        raise RuntimeError("Facebook copy pack not found: " + str(path))
    text = path.read_text(errors="replace").strip()
    caption_marker = "Caption:"
    comment_marker = "First comment for links:"
    if caption_marker not in text or comment_marker not in text:
        raise RuntimeError("Facebook copy pack is missing required caption/comment markers")
    after_caption = text.split(caption_marker, 1)[1]
    caption, comment = after_caption.split(comment_marker, 1)
    caption = caption.strip()
    comment = comment.strip()
    if not caption:
        raise RuntimeError("Facebook caption is empty")
    if not comment:
        raise RuntimeError("Facebook first comment is empty")
    hazards = []
    combined = caption + "\n" + comment
    if "<script" in combined.lower() or "</html" in combined.lower():
        hazards.append("html_or_script")
    if combined.lstrip().startswith("{") or "```" in combined:
        hazards.append("json_or_fence")
    if "access_token" in combined.lower():
        hazards.append("secret_like_text")
    if hazards:
        raise RuntimeError("Unsafe Facebook copy pack: " + ",".join(hazards))
    if len(caption) > 12000:
        raise RuntimeError("Facebook caption is unexpectedly long")
    if len(comment) > 12000:
        raise RuntimeError("Facebook first comment is unexpectedly long")
    return caption, comment


def report_path_for(issue: dict[str, Any], image_path: Path, explicit: Path | None) -> Path:
    if explicit:
        return explicit
    issue_id = str(issue.get("id") or "latest")
    return image_path.parent / (issue_id + ".facebook_publish.json")


def publish_image_with_comment(page_id: str, page_token: str, image_path: Path, caption: str, comment: str) -> dict[str, Any]:
    upload = graph_post_multipart(
        page_id + "/photos",
        page_token,
        {"published": "false"},
        "source",
        image_path,
    )
    media_id = str(upload.get("id") or "")
    if not media_id:
        raise RuntimeError("Facebook photo upload returned no media id")
    feed = graph_post_form(
        page_id + "/feed",
        page_token,
        {
            "message": caption,
            "attached_media[0]": json.dumps({"media_fbid": media_id}),
        },
    )
    post_id = str(feed.get("id") or "")
    if not post_id:
        raise RuntimeError("Facebook feed publish returned no post id")
    comment_result = graph_post_form(
        post_id + "/comments",
        page_token,
        {"message": comment},
    )
    comment_id = str(comment_result.get("id") or "")
    if not comment_id:
        raise RuntimeError("Facebook comment publish returned no comment id")
    return {"media_id": media_id, "post_id": post_id, "comment_id": comment_id}


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--issue-id", default="", help="Issue id to publish. Defaults to latest issue.")
    ap.add_argument("--db", type=Path, default=vcph_env.POSTED_DB_PATH)
    ap.add_argument("--pack", type=Path, default=vcph_env.STATE_DIR / "vcph_last_daily_drop_facebook_pack.md")
    ap.add_argument("--image", type=Path, default=None)
    ap.add_argument("--report", type=Path, default=None)
    ap.add_argument("--dry-run", action="store_true", help="Validate inputs without posting. This is the default without --publish.")
    ap.add_argument("--publish", action="store_true", help="Actually publish to Facebook and add the first comment.")
    ap.add_argument("--force", action="store_true", help="Publish even when a report already has a post_id.")
    return ap


def main() -> int:
    args = build_parser().parse_args()
    load_env_file(vcph_env.ENV_PATH)

    if args.issue_id:
        try:
            issue = issue_from_db(args.db, args.issue_id)
        except Exception:
            if not args.image:
                raise
            issue = {"id": args.issue_id, "issue_number": None, "cover_image_path": str(args.image)}
    else:
        issue = latest_issue_from_db(args.db)
    image_path = args.image or Path(str(issue.get("cover_image_path") or ""))
    if not image_path.exists():
        raise RuntimeError("Facebook image file not found: " + str(image_path))
    caption, comment = parse_facebook_pack(args.pack)
    report_path = report_path_for(issue, image_path, args.report)

    existing_report: dict[str, Any] = {}
    existing_post_id = ""
    if report_path.exists() and not args.force:
        try:
            existing_report = json.loads(report_path.read_text(errors="replace"))
        except Exception:
            existing_report = {}
        existing_post_id = str(existing_report.get("post_id") or "")
        if existing_post_id and existing_report.get("comment_id"):
            print(json.dumps({
                "status": "skipped_already_posted",
                "issue_id": issue.get("id"),
                "post_id": existing_report.get("post_id"),
                "comment_id": existing_report.get("comment_id"),
                "report_path": str(report_path),
            }, indent=2))
            return 0

    dry_run = args.dry_run or not args.publish
    credential_present = bool(first_env(TOKEN_ENV_KEYS) or (first_env(PAGE_TOKEN_ENV_KEYS) and first_env(PAGE_ID_ENV_KEYS)))
    if dry_run:
        print(json.dumps({
            "status": "dry_run_ok",
            "issue_id": issue.get("id"),
            "issue_number": issue.get("issue_number"),
            "image_path": str(image_path),
            "image_bytes": image_path.stat().st_size,
            "pack_path": str(args.pack),
            "caption_chars": len(caption),
            "comment_chars": len(comment),
            "report_path": str(report_path),
            "facebook_credentials_present": credential_present,
            "would_post_comment": True,
        }, indent=2))
        return 0

    page_id, page_name, page_token = resolve_page()
    report_path.parent.mkdir(parents=True, exist_ok=True)
    base_report = {
        "status": "post_published_comment_pending",
        "published_at": existing_report.get("published_at") or utc_now(),
        "issue_id": issue.get("id"),
        "issue_number": issue.get("issue_number"),
        "page_id": page_id,
        "page_name": page_name,
        "image_path": str(image_path),
        "caption_chars": len(caption),
        "comment_chars": len(comment),
    }

    if existing_post_id:
        post_id = existing_post_id
        media_id = str(existing_report.get("media_id") or "")
        base_report.update(existing_report)
        base_report["status"] = "resuming_comment"
        base_report["comment_attempted_at"] = utc_now()
        report_path.write_text(json.dumps(base_report, indent=2) + "\n")
    else:
        upload = graph_post_multipart(
            page_id + "/photos",
            page_token,
            {"published": "false"},
            "source",
            image_path,
        )
        media_id = str(upload.get("id") or "")
        if not media_id:
            raise RuntimeError("Facebook photo upload returned no media id")
        feed = graph_post_form(
            page_id + "/feed",
            page_token,
            {
                "message": caption,
                "attached_media[0]": json.dumps({"media_fbid": media_id}),
            },
        )
        post_id = str(feed.get("id") or "")
        if not post_id:
            raise RuntimeError("Facebook feed publish returned no post id")
        base_report.update({"media_id": media_id, "post_id": post_id})
        report_path.write_text(json.dumps(base_report, indent=2) + "\n")

    comment_result = graph_post_form(
        post_id + "/comments",
        page_token,
        {"message": comment},
    )
    comment_id = str(comment_result.get("id") or "")
    if not comment_id:
        raise RuntimeError("Facebook comment publish returned no comment id")
    report = dict(base_report)
    report.update({
        "status": "published",
        "comment_id": comment_id,
        "commented_at": utc_now(),
        "media_id": media_id,
        "post_id": post_id,
    })
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, indent=2), file=sys.stderr)
        raise SystemExit(2)
