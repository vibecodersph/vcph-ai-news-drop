#!/usr/bin/env python3
"""Daily SQLite backup + 30-day retention for the VCPH AI News Drop."""
from __future__ import annotations

import datetime as dt
import sqlite3

import vcph_env


def main() -> int:
    vcph_env.ensure_runtime_dirs()
    source = vcph_env.POSTED_DB_PATH
    if not source.exists():
        print(f"[backup] database not found: {source}")
        return 1
    destination = vcph_env.BACKUP_DIR / f"vcph_{dt.date.today().isoformat()}.sqlite3"
    src_con = sqlite3.connect(source)
    dst_con = sqlite3.connect(destination)
    try:
        src_con.backup(dst_con)
    finally:
        dst_con.close()
        src_con.close()

    cutoff = dt.datetime.now().timestamp() - 30 * 24 * 3600
    for path in vcph_env.BACKUP_DIR.glob("*.sqlite3"):
        try:
            if path.resolve() == destination.resolve() or path.stat().st_mtime >= cutoff:
                continue
            path.unlink()
        except OSError as exc:
            print(f"[backup] could not prune {path.name}: {exc}")

    print(
        f"[backup] {dt.datetime.now():%Y-%m-%d_%H:%M:%S} done: "
        f"{destination.stat().st_size} bytes -> {destination}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
