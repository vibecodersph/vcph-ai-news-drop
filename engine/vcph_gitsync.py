#!/usr/bin/env python3
"""Refresh the public archive and push only the generated public/ folder."""
from __future__ import annotations

import datetime as dt
import subprocess
import sys

import vcph_env


def _run(args: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        args,
        cwd=vcph_env.PROJECT_ROOT,
        capture_output=True,
        text=True,
    )
    if result.stdout.strip():
        print(result.stdout.strip())
    if result.stderr.strip():
        print(result.stderr.strip(), file=sys.stderr)
    if check and result.returncode != 0:
        raise SystemExit(result.returncode)
    return result


def main() -> int:
    vcph_env.load_env()
    export_script = vcph_env.PROJECT_ROOT / "engine" / "vcph_export_public.py"
    _run([sys.executable, str(export_script)])
    _run(["git", "add", "--", "public"])
    staged = _run(["git", "diff", "--cached", "--quiet"], check=False)
    if staged.returncode != 0:
        _run([
            "git", "commit", "--no-verify", "-m",
            f"public feed {dt.date.today().isoformat()}",
        ])
    else:
        print("[git-sync] public feed unchanged")
    _run(["git", "push", "origin", "HEAD"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
