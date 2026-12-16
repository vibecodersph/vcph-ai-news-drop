#!/usr/bin/env python3
"""Generate a Lyria 4 instrumental theme/bed for a Daily Drop video or reel.

This is optional and never posts. The output goes under var/audio so a draft
stays local until Viron approves and files it.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import urllib.error
import urllib.request
from pathlib import Path

import vcph_env

DEFAULT_PROMPT = (
    "A 45-second instrumental opening theme for a fast, playful Filipino technology news show. "
    "Crisp analog synth plucks, warm pad chords, a light boom-bap drum groove at 104 BPM, "
    "a bright rising two-note hook, and a confident clean ending. Energetic, curious, editorial, "
    "not corporate. Instrumental only. No vocals. No spoken words."
)


def generate(prompt: str, model: str) -> bytes:
    key = vcph_env.env_value("GEMINI_API_KEY", "GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set in var/.env")
    body = json.dumps({"model": model, "input": prompt}).encode("utf-8")
    request = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/interactions",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Api-Revision": "2026-05-20",
            "x-goog-api-key": key,
        },
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        payload = json.loads(response.read().decode("utf-8", "replace"))
    if isinstance(payload, dict) and payload.get("error"):
        error = payload["error"]
        raise RuntimeError(f"{error.get('code', 'error')}: {error.get('message', '')}")
    for step in payload.get("steps", []) if isinstance(payload, dict) else []:
        if not isinstance(step, dict) or step.get("type") != "model_output":
            continue
        for content in step.get("content", []) or []:
            if isinstance(content, dict) and content.get("type") == "audio" and content.get("data"):
                return base64.b64decode(content["data"])
    audio = payload.get("output_audio") or payload.get("outputAudio") if isinstance(payload, dict) else None
    if isinstance(audio, dict) and audio.get("data"):
        return base64.b64decode(audio["data"])
    raise RuntimeError("Lyria returned no audio block")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    parser.add_argument("--model", default="lyria-4")
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.dry_run:
        print(args.prompt)
        return 0
    vcph_env.load_env()
    out = args.out or (vcph_env.VCPH_HOME / "audio" / f"daily-drop-theme-{dt.date.today().isoformat()}.mp3")
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        audio = generate(args.prompt, args.model)
    except (urllib.error.HTTPError, urllib.error.URLError, RuntimeError, TimeoutError) as exc:
        print(f"[audio] failed: {type(exc).__name__}: {exc}")
        return 1
    out.write_bytes(audio)
    print(f"[audio] wrote {len(audio)} bytes with {args.model}: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
