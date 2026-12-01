#!/usr/bin/env python3
"""Validate ai-memory/ai-parsers.json schema and regex patterns."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = ROOT / "ai-memory" / "ai-parsers.json"


def main() -> int:
    if not RULES_PATH.is_file():
        print(f"ERROR: Missing rules file at {RULES_PATH}", file=sys.stderr)
        return 1

    try:
        data = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: Invalid JSON in {RULES_PATH}: {exc}", file=sys.stderr)
        return 1

    for required in ("schemaVersion", "updatedAt", "parsers", "globalStopwords"):
        if required not in data:
            print(f"ERROR: Missing top-level key '{required}'", file=sys.stderr)
            return 1

    if not isinstance(data["schemaVersion"], str) or not data["schemaVersion"].strip():
        print("ERROR: schemaVersion must be a non-empty string", file=sys.stderr)
        return 1

    if not isinstance(data["updatedAt"], str) or not data["updatedAt"].strip():
        print("ERROR: updatedAt must be a non-empty string", file=sys.stderr)
        return 1

    parsers = data["parsers"]
    if not isinstance(parsers, list) or len(parsers) == 0:
        print("ERROR: parsers must be a non-empty list", file=sys.stderr)
        return 1

    seen_ids: set[str] = set()
    for idx, parser in enumerate(parsers):
        if not isinstance(parser, dict):
            print(f"ERROR: parsers[{idx}] must be an object", file=sys.stderr)
            return 1

        ai_id = parser.get("aiId")
        if not isinstance(ai_id, str) or not ai_id.strip():
            print(f"ERROR: parsers[{idx}] missing non-empty aiId", file=sys.stderr)
            return 1
        if ai_id in seen_ids:
            print(f"ERROR: Duplicate aiId '{ai_id}'", file=sys.stderr)
            return 1
        seen_ids.add(ai_id)

        for opt_regex_key in ("textLineRegex",):
            pat = parser.get(opt_regex_key)
            if pat is not None:
                if not isinstance(pat, str):
                    print(f"ERROR: '{ai_id}.{opt_regex_key}' must be a string", file=sys.stderr)
                    return 1
                try:
                    re.compile(pat, re.MULTILINE)
                except re.error as exc:
                    print(f"ERROR: Invalid regex in '{ai_id}.{opt_regex_key}': {exc}", file=sys.stderr)
                    return 1

        noise = parser.get("noiseRegexPatterns", [])
        if not isinstance(noise, list):
            print(f"ERROR: '{ai_id}.noiseRegexPatterns' must be a list", file=sys.stderr)
            return 1
        for pat in noise:
            if not isinstance(pat, str):
                print(f"ERROR: Non-string entry in '{ai_id}.noiseRegexPatterns'", file=sys.stderr)
                return 1
            try:
                re.compile(pat, re.MULTILINE | re.IGNORECASE)
            except re.error as exc:
                print(f"ERROR: Invalid regex '{pat}' in '{ai_id}.noiseRegexPatterns': {exc}", file=sys.stderr)
                return 1

    stopwords = data["globalStopwords"]
    if not isinstance(stopwords, list) or not all(isinstance(w, str) and w.strip() for w in stopwords):
        print("ERROR: globalStopwords must be a list of non-empty strings", file=sys.stderr)
        return 1

    print(
        f"OK: Validated {RULES_PATH.relative_to(ROOT)} "
        f"(schemaVersion={data['schemaVersion']}, parsers={len(parsers)}, stopwords={len(stopwords)})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
