#!/usr/bin/env python3
"""Project-local paths and .env loading for the VCPH AI News Drop engine.

Production state and secrets live under <project>/var, not the old Hermes home.
VCPH_HOME can point somewhere else for a test run.
"""
from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
VCPH_HOME = Path(os.environ.get("VCPH_HOME") or (PROJECT_ROOT / "var")).expanduser().resolve()
STATE_DIR = VCPH_HOME / "state"
LOG_DIR = VCPH_HOME / "logs"
BACKUP_DIR = STATE_DIR / "backups"
ISSUES_DIR = STATE_DIR / "vcph_issues"
ENV_PATH = VCPH_HOME / ".env"
POSTED_DB_PATH = STATE_DIR / "vcph_posted_content.sqlite3"
ASSET_DIR = PROJECT_ROOT / "assets"
VOICE_GUIDE_PATH = Path(__file__).resolve().parent / "voice" / "vibecodersph-voice.md"


def read_env(path: Path | str = ENV_PATH) -> dict[str, str]:
    """Read KEY=value lines without exposing values in logs."""
    values: dict[str, str] = {}
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as handle:
            for raw in handle:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                if line.startswith("export "):
                    line = line[7:].strip()
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                if key:
                    values[key] = value
    except FileNotFoundError:
        pass
    return values


def load_env(path: Path | str = ENV_PATH) -> None:
    """Load the project env without overriding values the caller already set."""
    for key, value in read_env(path).items():
        os.environ.setdefault(key, value)


def env_value(*names: str) -> str | None:
    for name in names:
        value = os.environ.get(name)
        if value:
            return value
    values = read_env()
    for name in names:
        value = values.get(name)
        if value:
            return value
    return None


def ensure_runtime_dirs() -> None:
    for path in (VCPH_HOME, STATE_DIR, LOG_DIR, BACKUP_DIR, ISSUES_DIR):
        path.mkdir(parents=True, exist_ok=True)
