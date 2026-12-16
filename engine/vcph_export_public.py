#!/usr/bin/env python3
"""Export the published Daily Drop archive for agents and readers.

Writes public/feed.xml, public/index.json, public/issues/issue-N.md,
public/images/issue-N.jpg, and public/latest.*.

The public files never include QA notes, local file paths, delivery receipts
or secrets. Only archived, delivered issues are exported.
"""
from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
import sqlite3
from pathlib import Path
from xml.sax.saxutils import escape

import vcph_env

REPO_SLUG = "vibecodersph/vcph-ai-news-drop"
BRANCH = "main"
HUMAN_BASE = (vcph_env.env_value("VCPH_PUBLIC_BASE_URL")
              or f"https://github.com/{REPO_SLUG}/blob/{BRANCH}/public").rstrip("/")
RAW_BASE = (vcph_env.env_value("VCPH_PUBLIC_RAW_BASE_URL")
            or f"https://raw.githubusercontent.com/{REPO_SLUG}/{BRANCH}/public").rstrip("/")
PUBLIC_DIR = vcph_env.PROJECT_ROOT / "public"
ISSUES_DIR = PUBLIC_DIR / "issues"
IMAGES_DIR = PUBLIC_DIR / "images"
DELIVERED_STATUSES = {"200", "201", "202", "203", "204"}


def clean(value: object) -> str:
    return html.unescape(str(value or "")).strip()


def parse_utc(value: str) -> dt.datetime | None:
    if not value:
        return None
    try:
        parsed = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        try:
            parsed = dt.datetime.strptime(str(value)[:10], "%Y-%m-%d")
        except ValueError:
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return parsed.astimezone(dt.timezone.utc)


def rfc822(value: str) -> str:
    parsed = parse_utc(value) or dt.datetime.now(dt.timezone.utc)
    return email.utils.format_datetime(parsed, usegmt=True)


def load_issue_payload(row: sqlite3.Row) -> dict | None:
    try:
        stories_raw = json.loads(row["stories_json"] or "[]")
        voice = json.loads(row["voice_json"] or "{}")
    except (TypeError, ValueError, json.JSONDecodeError):
        return None
    if not isinstance(stories_raw, list):
        return None
    voice_by_n = {
        item.get("n"): item
        for item in (voice.get("stories") or [])
        if isinstance(item, dict)
    }
    stories = []
    for index, story in enumerate(stories_raw, start=1):
        if not isinstance(story, dict):
            continue
        voiced = voice_by_n.get(index, {})
        stories.append({
            "n": index,
            "headline": clean(voiced.get("headline") or story.get("title")),
            "blurb": clean(voiced.get("blurb") or story.get("desc")),
            "title": clean(story.get("title")),
            "source": clean(story.get("source")),
            "link": clean(story.get("link")),
            "published_at": clean(story.get("date")),
        })
    number = row["issue_number"]
    issue_id = row["id"]
    image_name = f"issue-{number}.jpg"
    source_image = Path(row["cover_image_path"] or "")
    if not source_image.is_file():
        source_image = vcph_env.ISSUES_DIR / f"{issue_id}.jpg"
    issue = {
        "issue": number,
        "id": issue_id,
        "date": clean(row["issue_date"]),
        "posted_at": clean(row["posted_at"]),
        "hero": {
            "title": clean(row["hero_title"]),
            "source": clean(row["hero_source"]),
            "cover_line": clean(row["hero_cover_line"]),
            "blurb": clean(row["hero_blurb"]),
        },
        "stories": stories,
        "caption": clean(voice.get("facebook_caption")),
        "sources_intro": clean(voice.get("facebook_links_comment_intro")),
        "image": {
            "file": f"images/{image_name}",
            "url": f"{RAW_BASE}/images/{image_name}",
        } if source_image.is_file() else None,
        "permalink": f"{HUMAN_BASE}/issues/issue-{number}.md",
        "_source_image": source_image,
    }
    return issue


def format_issue_markdown(issue: dict) -> str:
    lines = []
    hero = issue["hero"]
    title = hero.get("cover_line") or hero.get("title") or f"Issue {issue['issue']}"
    lines.append(f"# Issue {issue['issue']}: {title}")
    lines.append("")
    lines.append(f"Published {issue['date']}. {hero.get('title', '')}")
    if hero.get("source"):
        lines.append(f"Hero source: {hero['source']}.")
    lines.append("")
    if issue.get("image"):
        lines.append(f"![Issue {issue['issue']} poster](../{issue['image']['file']})")
        lines.append("")
    if hero.get("blurb"):
        lines.append(hero["blurb"])
        lines.append("")
    if issue["stories"]:
        lines.append("## Stories")
        lines.append("")
        for story in issue["stories"]:
            brief = f" - {story['blurb']}" if story.get("blurb") else ""
            source = f" ({story['source']})" if story.get("source") else ""
            link = f" [source]({story['link']})" if story.get("link") else ""
            lines.append(f"{story['n']}. **{story['headline']}**{brief}{source}{link}")
        lines.append("")
    if issue.get("caption"):
        lines.append("## Caption")
        lines.append("")
        lines.append(issue["caption"])
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def resize_poster(source: Path, destination: Path) -> bool:
    if not source.is_file():
        return False
    if destination.exists() and destination.stat().st_mtime >= source.stat().st_mtime:
        return True
    try:
        from PIL import Image

        with Image.open(source) as image:
            image = image.convert("RGB")
            if image.width > 1080:
                height = round(image.height * 1080 / image.width)
                image = image.resize((1080, height), Image.Resampling.LANCZOS)
            destination.parent.mkdir(parents=True, exist_ok=True)
            image.save(destination, "JPEG", quality=85, optimize=True, progressive=True)
        return True
    except Exception as exc:
        print(f"  [warn] could not resize {source.name}: {type(exc).__name__}: {exc}")
        return False


def write_rss(issues: list[dict]) -> None:
    latest = issues[0] if issues else None
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/">',
        "<channel>",
        "  <title>VCPH AI News Drop</title>",
        f"  <link>https://github.com/{REPO_SLUG}</link>",
        "  <description>Vibe Coders PH's daily AI and builder news drop, with sources and posters.</description>",
        "  <language>en-PH</language>",
        f"  <lastBuildDate>{rfc822(latest['posted_at'] if latest else '')}</lastBuildDate>",
        f'  <atom:link href="{RAW_BASE}/feed.xml" rel="self" type="application/rss+xml" />',
    ]
    for issue in issues:
        hero = issue["hero"]
        title = hero.get("cover_line") or hero.get("title") or f"Issue {issue['issue']}"
        story_items = "".join(
            f"<li><a href=\"{escape(story['link'])}\">{escape(story['headline'])}</a></li>"
            for story in issue["stories"] if story.get("link")
        )
        description = (
            f"<p>{escape(hero.get('blurb', ''))}</p>"
            + (f"<ul>{story_items}</ul>" if story_items else "")
        )
        item_title = f"Issue {issue['issue']}: {title}"
        lines.extend([
            "  <item>",
            f"    <title>{escape(item_title)}</title>",
            f"    <link>{escape(issue['permalink'])}</link>",
            f"    <guid isPermaLink=\"false\">vcph-ai-news-drop-issue-{issue['issue']}</guid>",
            f"    <pubDate>{rfc822(issue['posted_at'])}</pubDate>",
            f"    <description>{escape(description)}</description>",
        ])
        if issue.get("image"):
            lines.append(
                f"    <media:content url=\"{escape(issue['image']['url'])}\" "
                'medium="image" type="image/jpeg" />'
            )
        lines.append("  </item>")
    lines.extend(["</channel>", "</rss>", ""])
    (PUBLIC_DIR / "feed.xml").write_text("\n".join(lines), encoding="utf-8")


def write_index_markdown(issues: list[dict]) -> None:
    lines = [
        "# VCPH AI News Drop public archive",
        "",
        "Machine-readable: [feed.xml](feed.xml), [index.json](index.json), [latest.json](latest.json).",
        "",
        "| Issue | Date | Hero |",
        "|---|---|---|",
    ]
    for issue in issues:
        hero = issue["hero"].get("cover_line") or issue["hero"].get("title")
        lines.append(
            f"| [#{issue['issue']}](issues/issue-{issue['issue']}.md) | "
            f"{issue['date']} | {hero} |"
        )
    lines.append("")
    (PUBLIC_DIR / "index.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    if not vcph_env.POSTED_DB_PATH.exists():
        print(f"[public] database not found: {vcph_env.POSTED_DB_PATH}")
        return 1
    vcph_env.load_env()
    ISSUES_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    con = sqlite3.connect(vcph_env.POSTED_DB_PATH)
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "SELECT id, issue_number, issue_date, posted_at, hero_title, hero_source, "
        "hero_cover_line, hero_blurb, cover_image_path, stories_json, voice_json, discord_status "
        "FROM issues WHERE issue_number IS NOT NULL ORDER BY issue_number DESC"
    ).fetchall()
    con.close()

    issues: list[dict] = []
    for row in rows:
        if str(row["discord_status"]) not in DELIVERED_STATUSES:
            continue
        issue = load_issue_payload(row)
        if issue:
            issues.append(issue)
    if not issues:
        print("[public] no delivered issues found")
        return 1

    for issue in issues:
        source_image = issue.pop("_source_image")
        image_name = Path(issue["image"]["file"]).name if issue.get("image") else None
        if image_name and resize_poster(source_image, IMAGES_DIR / image_name):
            issue["image"]["url"] = f"{RAW_BASE}/images/{image_name}"
        elif image_name:
            issue["image"] = None
        (ISSUES_DIR / f"issue-{issue['issue']}.md").write_text(
            format_issue_markdown(issue), encoding="utf-8"
        )

    latest = dict(issues[0])
    (PUBLIC_DIR / "latest.json").write_text(
        json.dumps(latest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (PUBLIC_DIR / "latest.md").write_text(
        format_issue_markdown(latest), encoding="utf-8"
    )
    (PUBLIC_DIR / "index.json").write_text(
        json.dumps({
            "title": "VCPH AI News Drop",
            "description": "Vibe Coders PH's daily AI and builder news drop.",
            "repo": f"https://github.com/{REPO_SLUG}",
            "feed_url": f"{RAW_BASE}/feed.xml",
            "last_updated": latest["date"],
            "issue_count": len(issues),
            "issues": issues,
        }, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    write_rss(issues)
    write_index_markdown(issues)
    print(f"[public] exported {len(issues)} issues to {PUBLIC_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
