#!/usr/bin/env python3
"""Read-only health audit of every RSS source in vcph_source_registry.json.

For each feed it reports HTTP/parse failures, item count, newest item age, and
flags DEAD / STALE / DUPLICATE sources so the registry can be pruned and
refreshed without guessing. It never posts, never generates, never writes
secrets, and never touches the posted-content DB.

    python vcph_feed_audit.py                        # human table
    python vcph_feed_audit.py --json out.json        # machine-readable
    python vcph_feed_audit.py --md docs/audit.md     # markdown report
    python vcph_feed_audit.py --strict               # exit 1 when any feed is DEAD

Suggested cadence: weekly (or before adding/removing a source). Feed rot is the
slow failure mode behind a weak PH candidate pool.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import ai_news_discord as m  # noqa: E402
import vcph_env  # noqa: E402

REGISTRY = ROOT / "vcph_source_registry.json"
DEFAULT_JSON = vcph_env.STATE_DIR / "vcph_feed_audit.json"


def audit_feed(entry: dict, max_age_hours: float) -> dict:
    name = entry.get("name") or "?"
    url = entry.get("url") or ""
    kind = entry.get("kind") or "rss"
    row = {
        "name": name,
        "group": entry.get("input_group"),
        "bucket": entry.get("bucket"),
        "kind": kind,
        "url": url,
        "items": None,
        "newest": None,
        "age_hours": None,
        "status": "skipped(non-rss)",
        "warning": "",
    }
    if kind != "rss" or not url:
        return row

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        items = m.fetch_feed(name, url)
    warning = buf.getvalue().strip()

    dates = []
    for title, link, pub, desc, source in items:
        dt = m.parse_date(pub)
        if dt:
            dates.append(dt)
    newest = max(dates) if dates else None
    age_hours = None
    if newest:
        age_hours = round((datetime.now(timezone.utc) - newest).total_seconds() / 3600, 1)

    row.update(items=len(items), warning=warning[:160])
    if newest:
        row["newest"] = newest.isoformat()
        row["age_hours"] = age_hours

    if not items:
        row["status"] = "DEAD"
    elif age_hours is not None and age_hours > max_age_hours:
        row["status"] = "STALE"
    else:
        row["status"] = "OK"
    return row


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-age-hours", type=float, default=120.0)
    ap.add_argument("--json", dest="json_path", default=str(DEFAULT_JSON))
    ap.add_argument("--md", dest="md_path", default="")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    sources = registry.get("sources") or []

    rows = [audit_feed(entry, args.max_age_hours) for entry in sources]

    # Duplicate URLs (same feed registered twice is double work and double noise).
    seen: dict[str, list[str]] = {}
    for row in rows:
        if row.get("url"):
            seen.setdefault(row["url"].rstrip("/"), []).append(row["name"])
    for row in rows:
        names = seen.get((row.get("url") or "").rstrip("/"), [])
        if row.get("url") and len(names) > 1:
            row["duplicate_of"] = [n for n in names if n != row["name"]]

    counts = {status: sum(1 for r in rows if r["status"] == status)
              for status in ("OK", "DEAD", "STALE", "skipped(non-rss)")}

    print(f"\nVCPH feed audit - {datetime.now():%Y-%m-%d %H:%M} (max age {args.max_age_hours:g}h)")
    print(f"registry v{registry.get('version')} - {len(sources)} sources")
    print(f"{'GROUP':<20} {'NAME':<30} {'ITEMS':>5} {'AGE_H':>8}  STATUS")
    for row in sorted(rows, key=lambda r: (str(r.get("group")), str(r.get("name")).lower())):
        age = "" if row.get("age_hours") is None else f"{row['age_hours']:g}"
        items = "" if row.get("items") is None else str(row["items"])
        flag = row["status"]
        if row.get("duplicate_of"):
            flag += " DUP:" + ",".join(row["duplicate_of"])
        print(f"{str(row.get('group')):<20} {str(row.get('name'))[:30]:<30} {items:>5} {age:>8}  {flag}")
        if row.get("warning"):
            print(f"{'':<20} {row['warning'][:150]}")

    print(f"\nSUMMARY: " + " | ".join(f"{k}={v}" for k, v in counts.items()))

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "registry_version": registry.get("version"),
        "max_age_hours": args.max_age_hours,
        "counts": counts,
        "sources": rows,
    }
    json_path = Path(args.json_path)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {json_path}")

    if args.md_path:
        lines = [
            f"# VCPH feed audit - {datetime.now():%Y-%m-%d %H:%M}",
            "",
            f"Registry v{registry.get('version')} - {len(sources)} sources - max age {args.max_age_hours:g}h",
            "",
            "| Group | Source | Items | Age (h) | Status |",
            "|---|---|---|---|---|",
        ]
        for row in sorted(rows, key=lambda r: (str(r.get("group")), str(r.get("name")).lower())):
            status = row["status"]
            if row.get("duplicate_of"):
                status += " DUP:" + ", ".join(row["duplicate_of"])
            age = "" if row.get("age_hours") is None else f"{row['age_hours']:g}"
            items = "" if row.get("items") is None else str(row["items"])
            lines.append(f"| {row.get('group')} | {row.get('name')} | {items} | {age} | {status} |")
        lines += ["", "## Summary", "", " | ".join(f"{k}={v}" for k, v in counts.items()), ""]
        md_path = Path(args.md_path)
        md_path.parent.mkdir(parents=True, exist_ok=True)
        md_path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        print(f"wrote {md_path}")

    if args.strict and counts["DEAD"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
