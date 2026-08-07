#!/usr/bin/env python3
"""Redact common secret patterns from a file or stdin."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from ._common import redact_text, summarize_findings
except ImportError:  # pragma: no cover - direct script execution
    from _common import redact_text, summarize_findings


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Redact common credentials without making network requests.")
    parser.add_argument("input", nargs="?", default="-", help="Input text file, or - for stdin (default).")
    parser.add_argument("--output", "-o", help="Write redacted text to this file instead of stdout.")
    parser.add_argument("--report", help="Write a JSON category-count report. Sensitive values are never included.")
    parser.add_argument("--check", action="store_true", help="Exit with status 1 when any redaction was required.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.input == "-":
        text = sys.stdin.read()
    else:
        path = Path(args.input)
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            print(f"error: unable to read {path}: {exc}", file=sys.stderr)
            return 2
    redacted, findings = redact_text(text)
    summary = summarize_findings(findings)
    if args.output:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(redacted, encoding="utf-8")
    else:
        sys.stdout.write(redacted)
    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps({"redactions": summary, "total": sum(summary.values())}, indent=2) + "\n", encoding="utf-8")
    if summary:
        print(f"redacted {sum(summary.values())} sensitive value(s) across {len(summary)} category(s)", file=sys.stderr)
    return 1 if args.check and summary else 0


if __name__ == "__main__":
    raise SystemExit(main())
