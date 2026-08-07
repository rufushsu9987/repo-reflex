#!/usr/bin/env python3
"""Build a deterministic .skill archive from the RepoReflex package."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

try:
    from .validate_reflex import validate_skill
except ImportError:  # pragma: no cover - direct script execution
    from validate_reflex import validate_skill


INCLUDED_TOP_LEVEL = {"SKILL.md", "LICENSE", "scripts", "references", "assets"}
EXCLUDED_NAMES = {"__pycache__", ".DS_Store"}
FIXED_TIMESTAMP = (2020, 1, 1, 0, 0, 0)


def _iter_package_files(source: Path) -> list[Path]:
    files: list[Path] = []
    for top_name in sorted(INCLUDED_TOP_LEVEL):
        top = source / top_name
        if top.is_file():
            files.append(top)
        elif top.is_dir():
            for path in sorted(top.rglob("*")):
                if not path.is_file():
                    continue
                if any(part in EXCLUDED_NAMES for part in path.relative_to(source).parts):
                    continue
                if path.suffix in {".pyc", ".pyo"}:
                    continue
                files.append(path)
    return files


def package_skill(source: Path, output: Path, *, validate: bool = True) -> dict[str, object]:
    source = source.resolve()
    output = output.resolve()
    if validate:
        report = validate_skill(source)
        if not report["passed"]:
            raise ValueError(f"skill validation failed ({report['score']}/100, {len(report['blockers'])} blocker(s))")
    else:
        report = None
    files = _iter_package_files(source)
    if not files or not (source / "SKILL.md").is_file():
        raise ValueError("source does not contain a packageable SKILL.md")
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            relative = path.relative_to(source).as_posix()
            info = zipfile.ZipInfo(relative, FIXED_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if path.suffix == ".py" else 0o644) << 16
            archive.writestr(info, path.read_bytes())
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    checksum_path = output.parent / "SHA256SUMS"
    checksum_path.write_text(f"{digest}  {output.name}\n", encoding="utf-8")
    return {
        "output": str(output), "sha256": digest, "bytes": output.stat().st_size,
        "files": len(files), "validation_score": report["score"] if report else None,
        "checksum_file": str(checksum_path),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build a deterministic .skill ZIP archive.")
    parser.add_argument("--source", default=".", help="Skill root (default: current directory).")
    parser.add_argument("--output", default="dist/repo-reflex.skill", help="Output archive path (default: dist/repo-reflex.skill).")
    parser.add_argument("--no-validate", action="store_true", help="Package even when validation has not been run (not recommended).")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = package_skill(Path(args.source), Path(args.output), validate=not args.no_validate)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
