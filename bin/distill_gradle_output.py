#!/usr/bin/env python3
"""Distill Gradle build output to a compact PASS/FAIL result.

Usage examples:
  python distill_gradle_output.py --file build.log
  .\\gradlew.bat assembleDebug 2>&1 | python distill_gradle_output.py
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

FAIL_MARKERS = (
    "BUILD FAILED",
    "FAILURE: Build failed with an exception.",
    "Execution failed for task",
    "Task failed with an exception",
)

PASS_MARKERS = (
    "BUILD SUCCESSFUL",
    "BUILD SUCCESS",
)

ERROR_PRIORITY_PATTERNS = (
    re.compile(r"^\* What went wrong:"),
    re.compile(r"^Execution failed for task '([^']+)'\.?$"),
    re.compile(r"^(?:FAILURE|ERROR):\s+(.+)$"),
    re.compile(r"^\s*>\s*(.+\S)\s*$"),
    re.compile(r"^Caused by:\s+(.+)$"),
    re.compile(r"^(\w+\s+failed\s+for\s+task\s+'.+?')\.?$", re.IGNORECASE),
)

ANSI_ESCAPE_RE = re.compile(r"\x1B\[[0-?]*[ -/]*[@-~]")


def strip_ansi(text: str) -> str:
    return ANSI_ESCAPE_RE.sub("", text)


def iter_candidate_reason_lines(lines: list[str]) -> list[str]:
    candidates: list[str] = []

    for i, raw_line in enumerate(lines):
        line = raw_line.strip()
        if not line:
            continue

        if line.startswith("* What went wrong:"):
            for j in range(i + 1, min(i + 8, len(lines))):
                nxt = lines[j].strip()
                if nxt and not nxt.startswith("*"):
                    candidates.append(nxt)
                    break

        for pattern in ERROR_PRIORITY_PATTERNS:
            match = pattern.match(line)
            if match:
                captured = match.group(1) if match.groups() else line
                candidates.append(captured.strip())

        if "Exception" in line and len(line) < 220:
            candidates.append(line)

    return candidates


def choose_reason(lines: list[str]) -> str:
    candidates = iter_candidate_reason_lines(lines)
    seen: set[str] = set()

    for candidate in candidates:
        cleaned = re.sub(r"\s+", " ", candidate).strip(" .")
        if not cleaned:
            continue

        lowered = cleaned.lower()
        if lowered in seen:
            continue
        seen.add(lowered)

        if lowered.startswith("try:"):
            continue
        if lowered.startswith("run with"):
            continue
        if lowered.startswith("* exception is"):
            continue
        if "build failed with an exception" in lowered:
            continue

        return cleaned

    for line in reversed(lines):
        stripped = line.strip()
        if stripped and ("error" in stripped.lower() or "failed" in stripped.lower()):
            return re.sub(r"\s+", " ", stripped).strip(" .")

    return "Gradle reported failure (no specific reason found)"


def distill_gradle_output(text: str, max_reason_len: int) -> str:
    text = strip_ansi(text)
    lines = text.splitlines()
    full_text = "\n".join(lines)

    has_fail = any(marker in full_text for marker in FAIL_MARKERS)
    has_pass = any(marker in full_text for marker in PASS_MARKERS)

    if has_fail:
        reason = choose_reason(lines)
        reason = reason[:max_reason_len].rstrip(" .,;:")
        return f"FAIL: {reason}" if reason else "FAIL"

    if has_pass:
        return "PASS"

    lowered = full_text.lower()
    if " failed" in lowered or "failure" in lowered or "exception" in lowered:
        reason = choose_reason(lines)
        reason = reason[:max_reason_len].rstrip(" .,;:")
        return f"FAIL: {reason}" if reason else "FAIL"

    return "UNKNOWN"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Distill Gradle output into PASS/FAIL with short reason."
    )
    parser.add_argument(
        "--file",
        "-f",
        type=Path,
        help="Path to Gradle output file. If omitted, read from stdin.",
    )
    parser.add_argument(
        "--max-reason-len",
        type=int,
        default=160,
        help="Maximum characters to keep for failure reason (default: 160).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if args.max_reason_len <= 0:
        print("FAIL: invalid --max-reason-len", file=sys.stderr)
        return 2

    if args.file:
        try:
            text = args.file.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            print(f"FAIL: cannot read file ({exc})")
            return 2
    else:
        text = sys.stdin.read()

    print(distill_gradle_output(text, args.max_reason_len))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
