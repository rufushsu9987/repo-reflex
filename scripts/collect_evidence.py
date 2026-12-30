#!/usr/bin/env python3
"""Collect a small, sanitized evidence packet from a Git repository."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from ._common import (
        discover_skill_dirs,
        find_git_root,
        is_sensitive_path,
        merge_count_maps,
        redact_text,
        run_git,
        summarize_findings,
    )
except ImportError:  # pragma: no cover - direct script execution
    from _common import (
        discover_skill_dirs,
        find_git_root,
        is_sensitive_path,
        merge_count_maps,
        redact_text,
        run_git,
        summarize_findings,
    )


MAX_STATUS_ENTRIES = 200


def _parse_status(status_text: str) -> tuple[list[dict[str, str]], list[str]]:
    changes: list[dict[str, str]] = []
    skipped: list[str] = []
    for raw_line in status_text.splitlines()[:MAX_STATUS_ENTRIES]:
        if len(raw_line) < 4:
            continue
        code = raw_line[:2]
        raw_path = raw_line[3:].strip()
        if " -> " in raw_path:
            raw_path = raw_path.split(" -> ", 1)[1]
        path = Path(raw_path)
        if is_sensitive_path(path):
            skipped.append(raw_path)
            continue
        changes.append({"status": code, "path": raw_path})
    return changes, skipped


def _untracked_diff(repo: Path, changes: list[dict[str, str]], max_chars: int) -> tuple[str, str]:
    """Render synthetic unified diffs and stats for untracked text files."""
    diff_chunks: list[str] = []
    stat_lines: list[str] = []
    read_limit = max(4096, max_chars)
    repo_root = repo.resolve()
    for change in changes:
        if change.get("status") != "??":
            continue
        relative = change.get("path", "")
        if not relative:
            continue
        candidate_path = Path(relative)
        if candidate_path.is_absolute() or is_sensitive_path(candidate_path):
            continue
        try:
            file_path = (repo_root / candidate_path).resolve()
            file_path.relative_to(repo_root)
        except (OSError, ValueError):
            continue
        if not file_path.is_file():
            continue
        try:
            with file_path.open("rb") as handle:
                data = handle.read(read_limit)
        except OSError:
            continue
        if b"\x00" in data[:8192]:
            continue
        text = data.decode("utf-8", errors="replace")
        lines = text.splitlines()
        posix_path = candidate_path.as_posix()
        header = (
            f"diff --git a/{posix_path} b/{posix_path}\n"
            "new file mode 100644\n"
            "--- /dev/null\n"
            f"+++ b/{posix_path}\n"
        )
        if lines:
            body = f"@@ -0,0 +1,{len(lines)} @@\n" + "\n".join(f"+{line}" for line in lines) + "\n"
        else:
            body = ""
        diff_chunks.append(header + body)
        stat_lines.append(f" {posix_path} | {len(lines)} +")
    return "".join(diff_chunks), "\n".join(stat_lines)


def _tracked_diff(repo: Path, *, stat: bool, has_head: bool, has_parent: bool) -> str:
    options = ["--stat"] if stat else ["--no-ext-diff", "--unified=2"]
    if has_head:
        working = run_git(repo, ["diff", "HEAD", *options, "--", "."], timeout=12.0)
        if not working.strip():
            if has_parent:
                return run_git(repo, ["diff", "HEAD^", "HEAD", *options, "--", "."], timeout=12.0)
            # A one-commit repository still has committed evidence to show.
            show_options = ["--stat"] if stat else ["--patch", "--no-ext-diff", "--unified=2"]
            return run_git(repo, ["show", "--format=", *show_options, "HEAD", "--", "."], timeout=12.0)
        return working
    # Unborn HEAD: collect staged and unstaged tracked changes separately.
    cached = run_git(repo, ["diff", "--cached", *options, "--", "."], timeout=12.0)
    unstaged = run_git(repo, ["diff", *options, "--", "."], timeout=12.0)
    return "\n".join(part for part in (cached, unstaged) if part.strip())


def _detect_commands(repo: Path) -> list[dict[str, str]]:
    commands: list[dict[str, str]] = []

    package_json = repo / "package.json"
    if package_json.is_file() and not is_sensitive_path(package_json.relative_to(repo)):
        try:
            package = json.loads(package_json.read_text(encoding="utf-8"))
            scripts = package.get("scripts", {})
            if isinstance(scripts, dict):
                manager = "npm"
                if (repo / "pnpm-lock.yaml").exists():
                    manager = "pnpm"
                elif (repo / "yarn.lock").exists():
                    manager = "yarn"
                elif (repo / "bun.lockb").exists() or (repo / "bun.lock").exists():
                    manager = "bun"
                for name in ("test", "lint", "typecheck", "check", "build", "validate"):
                    if name in scripts:
                        command = f"{manager} {name}" if manager in {"pnpm", "yarn", "bun"} else f"npm run {name}"
                        commands.append({"source": "package.json", "command": command})
        except (OSError, json.JSONDecodeError):
            pass

    makefile = repo / "Makefile"
    if makefile.is_file():
        try:
            text = makefile.read_text(encoding="utf-8", errors="replace")
            targets = set(re.findall(r"(?m)^([A-Za-z0-9_.-]+):(?:\s|$)", text))
            for target in ("test", "lint", "validate", "check", "build"):
                if target in targets:
                    commands.append({"source": "Makefile", "command": f"make {target}"})
        except OSError:
            pass

    static_candidates = (
        ("go.mod", "go test ./..."),
        ("Cargo.toml", "cargo test"),
        ("pom.xml", "mvn test"),
        ("gradlew", "./gradlew test"),
        ("pytest.ini", "python -m pytest"),
        ("tox.ini", "tox"),
    )
    for marker, command in static_candidates:
        if (repo / marker).exists():
            commands.append({"source": marker, "command": command})

    if (repo / "pyproject.toml").exists() and (repo / "tests").is_dir():
        commands.append({"source": "pyproject.toml + tests/", "command": "python -m pytest"})
    elif (repo / "tests").is_dir() and any((repo / "tests").glob("test*.py")):
        commands.append({"source": "tests/", "command": "python -m unittest discover -s tests -v"})

    deduplicated: list[dict[str, str]] = []
    seen: set[str] = set()
    for entry in commands:
        if entry["command"] not in seen:
            seen.add(entry["command"])
            deduplicated.append(entry)
    return deduplicated


def collect_evidence(repo_path: Path, *, include_diff: bool = False, max_diff_chars: int = 12_000) -> dict[str, Any]:
    repo = find_git_root(repo_path)
    is_git = bool(run_git(repo, ["rev-parse", "--is-inside-work-tree"]))

    branch = run_git(repo, ["branch", "--show-current"]) if is_git else ""
    head = run_git(repo, ["rev-parse", "--short=12", "HEAD"]) if is_git else ""
    has_head = bool(head)
    has_parent = bool(run_git(repo, ["rev-parse", "--verify", "--quiet", "HEAD^"])) if has_head else False
    status_text = run_git(repo, ["status", "--short", "--untracked-files=all"]) if is_git else ""
    changes, skipped_paths = _parse_status(status_text)

    redaction_summary: dict[str, int] = {}
    diff_stat = ""
    diff_text: str | None = None
    diff_truncated = False

    if is_git:
        untracked_diff_text, untracked_stat = _untracked_diff(repo, changes, max_diff_chars)
        tracked_stat = _tracked_diff(repo, stat=True, has_head=has_head, has_parent=has_parent)
        diff_stat_raw = "\n".join(part for part in (tracked_stat, untracked_stat) if part.strip())
        diff_stat, findings = redact_text(diff_stat_raw)
        redaction_summary = merge_count_maps(redaction_summary, summarize_findings(findings))

        if include_diff:
            tracked_diff = _tracked_diff(repo, stat=False, has_head=has_head, has_parent=has_parent)
            raw_diff = "\n".join(part for part in (tracked_diff, untracked_diff_text) if part)
            safe_diff, findings = redact_text(raw_diff)
            redaction_summary = merge_count_maps(redaction_summary, summarize_findings(findings))
            if len(safe_diff) > max_diff_chars:
                safe_diff = safe_diff[:max_diff_chars] + "\n[TRUNCATED BY REPOREFLEX]\n"
                diff_truncated = True
            diff_text = safe_diff

    skill_paths = []
    for skill_dir in discover_skill_dirs(repo):
        try:
            skill_paths.append(str(skill_dir.relative_to(repo)))
        except ValueError:
            continue

    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "collector": "repo-reflex",
        "repository": {"name": repo.name, "git": is_git, "branch": branch or None, "head": head or None},
        "working_tree": {
            "changes": changes,
            "change_count": len(changes),
            "sensitive_paths_skipped": len(skipped_paths),
            "diff_stat": diff_stat or None,
            "diff": diff_text,
            "diff_truncated": diff_truncated,
        },
        "detected_verification_commands": _detect_commands(repo),
        "existing_skills": skill_paths,
        "redactions": redaction_summary,
        "notes": [
            "This packet contains observable repository evidence only.",
            "Commands are detected candidates and were not executed by the collector.",
            "Review all content before committing or publishing it.",
            "Diff evidence includes the latest commit when the tracked working tree is clean, plus untracked text files.",
        ],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Collect a bounded, redacted evidence packet from a Git repository.")
    parser.add_argument("--repo", default=".", help="Repository path (default: current directory).")
    parser.add_argument("--output", "-o", help="Write JSON to this path instead of stdout.")
    parser.add_argument("--include-diff", action="store_true", help="Include a redacted and truncated working-tree diff.")
    parser.add_argument("--max-diff-chars", type=int, default=12_000, help="Maximum redacted diff characters (default: 12000).")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.max_diff_chars < 0:
        print("error: --max-diff-chars must be non-negative", file=__import__("sys").stderr)
        return 2
    packet = collect_evidence(Path(args.repo), include_diff=args.include_diff, max_diff_chars=args.max_diff_chars)
    rendered = json.dumps(packet, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered, encoding="utf-8")
        print(f"wrote sanitized evidence packet to {output}")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
