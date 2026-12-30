#!/usr/bin/env python3
"""Shared, dependency-free helpers for RepoReflex scripts."""

from __future__ import annotations

import math
import re
import subprocess
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator, Mapping, Sequence


TEXT_SUFFIXES = {
    ".md",
    ".txt",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".py",
    ".sh",
    ".bash",
    ".zsh",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".go",
    ".rs",
    ".java",
    ".kt",
    ".kts",
    ".xml",
    ".ini",
    ".cfg",
    ".conf",
    ".properties",
}

SENSITIVE_FILE_NAMES = {
    ".env",
    ".npmrc",
    ".pypirc",
    ".netrc",
    "credentials",
    "credentials.json",
    "secrets.json",
    "id_rsa",
    "id_ed25519",
    "known_hosts",
}

SENSITIVE_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"}
SENSITIVE_PATH_PARTS = {".ssh", ".aws", ".gnupg", ".azure", ".kube", "secrets"}

SKILL_CONTAINERS = (
    "skills",
    ".agents/skills",
    ".claude/skills",
    ".cursor/skills",
    ".codex/skills",
    ".github/skills",
    ".gemini/skills",
    ".kiro/skills",
    ".opencode/skills",
    "agent/skills",
)


@dataclass(frozen=True)
class RedactionFinding:
    """A countable redaction category without preserving the sensitive value."""

    category: str
    count: int


_SECRET_RULES: tuple[tuple[str, re.Pattern[str], str], ...] = (
    (
        "private-key",
        re.compile(
            r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP |ENCRYPTED )?PRIVATE KEY(?: BLOCK)?-----.*?"
            r"-----END (?:RSA |EC |OPENSSH |DSA |PGP |ENCRYPTED )?PRIVATE KEY(?: BLOCK)?-----",
            re.IGNORECASE | re.DOTALL,
        ),
        "[REDACTED PRIVATE KEY]",
    ),
    (
        "private-key",
        re.compile(
            r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP |ENCRYPTED )?PRIVATE KEY(?: BLOCK)?-----[\s\S]*",
            re.IGNORECASE,
        ),
        "[REDACTED PRIVATE KEY]",
    ),
    (
        "github-token",
        re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{20,255})\b"),
        "[REDACTED GITHUB TOKEN]",
    ),
    (
        "gitlab-token",
        re.compile(r"\bglpat-[A-Za-z0-9_-]{16,255}\b"),
        "[REDACTED GITLAB TOKEN]",
    ),
    (
        "slack-token",
        re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{12,255}\b"),
        "[REDACTED SLACK TOKEN]",
    ),
    (
        "aws-secret-key",
        re.compile(
            r"(?i)\b(?P<prefix>(?:aws[_-]?)?(?:secret[_-]?access[_-]?key|secret[_-]?key)\b[\"']?\s*[:=]\s*[\"']?)"
            r"(?P<value>[A-Za-z0-9/+=_-]{40})(?![A-Za-z0-9/+=_-])"
        ),
        r"\g<prefix>[REDACTED AWS SECRET ACCESS KEY]",
    ),
    (
        "aws-access-key",
        re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
        "[REDACTED AWS ACCESS KEY]",
    ),
    (
        "google-api-key",
        re.compile(r"\bAIza[0-9A-Za-z_-]{30,50}\b"),
        "[REDACTED GOOGLE API KEY]",
    ),
    (
        "jwt",
        re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"),
        "[REDACTED JWT]",
    ),
    (
        "bearer-token",
        re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{16,}"),
        "Bearer [REDACTED]",
    ),
    (
        "basic-auth",
        re.compile(r"(?i)\b(?P<prefix>(?:Proxy-)?Authorization\s*:\s*Basic\s+)[A-Za-z0-9+/=_-]{4,}"),
        r"\g<prefix>[REDACTED]",
    ),
    (
        "cookie-header",
        re.compile(
            r"(?im)^(?P<prefix>[ \t]*(?:[+\-][ \t]*)?(?:Set-Cookie|Cookie)[ \t]*:[ \t]*)(?P<value>[^\r\n]+)$"
        ),
        r"\g<prefix>[REDACTED COOKIE]",
    ),
    (
        "authenticated-url",
        re.compile(r"(?i)\b(https?|postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^\s/@:]+:[^\s/@]+@"),
        r"\1://[REDACTED]@",
    ),
    (
        "query-token",
        re.compile(
            r"(?i)(?P<prefix>[?&](?:access_token|refresh_token|id_token|token|api[_-]?key|apikey|password|passwd|secret|signature|sig|auth)=)"
            r"(?P<value>[^&\s\"'<>#]+)"
        ),
        r"\g<prefix>[REDACTED]",
    ),
    (
        "json-secret",
        re.compile(
            r'(?i)(?P<prefix>"[^"\r\n]*(?:password|passwd|secret|token|api[_-]?key|access[_-]?key|private[_-]?key)[^"\r\n]*"\s*:\s*")'
            r'(?P<value>(?!\[REDACTED)[^"\r\n]+)(?P<suffix>")'
        ),
        r"\g<prefix>[REDACTED]\g<suffix>",
    ),
    (
        "connection-string-password",
        re.compile(
            r"(?i)(?P<prefix>\b(?:password|passwd|pwd)\s*=\s*)"
            r"(?P<value>\"[^\"\r\n]*\"|'[^'\r\n]*'|[^;\r\n]+)(?P<suffix>;)"
        ),
        r"\g<prefix>[REDACTED]\g<suffix>",
    ),
)

_SENSITIVE_ASSIGNMENT = re.compile(
    r"(?im)^(?P<prefix>\s*[+\-]?\s*(?:export\s+)?(?P<key>[A-Z0-9_.-]*(?:TOKEN|SECRET|PASSWORD|PASSWD|PWD|API[_-]?KEY|ACCESS[_-]?KEY|PRIVATE[_-]?KEY)[A-Z0-9_.-]*)\s*[:=]\s*)"
    r"(?P<quote>['\"]?)(?P<value>[^\r\n'\"]{4,}|[^\r\n]{8,})(?P=quote)\s*$"
)


_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

_AWS_ACCESS_KEY_CONTEXT_RE = re.compile(
    r"(?:\b(?:AKIA|ASIA)[A-Z0-9]{16}\b|\[REDACTED AWS ACCESS KEY\])"
)
_BARE_AWS_SECRET_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9/+])[A-Za-z0-9/+]{40}(?![A-Za-z0-9/+])"
)
_HEX_40_RE = re.compile(r"[0-9A-Fa-f]{40}")
_AWS_CONTEXT_WINDOW = 120


def _looks_like_filesystem_path(value: str) -> bool:
    """Return True only for values that resemble an operating-system path."""
    value = value.strip()
    if not value:
        return False
    if value.startswith(("/", "~/", "./", "../", "\\\\")):
        return True
    return bool(
        len(value) >= 3
        and value[0].isalpha()
        and value[1] == ":"
        and value[2] in "\\/"
    )


def _is_near_aws_access_key(text: str, start: int, end: int) -> bool:
    window_start = max(0, start - _AWS_CONTEXT_WINDOW)
    window_end = min(len(text), end + _AWS_CONTEXT_WINDOW)
    return bool(_AWS_ACCESS_KEY_CONTEXT_RE.search(text[window_start:window_end]))


def _looks_like_bare_aws_secret(value: str, *, near_access_key: bool) -> bool:
    if _HEX_40_RE.fullmatch(value):
        return False
    if near_access_key:
        return True
    classes: list[int] = []
    for char in value:
        if char.isupper():
            classes.append(0)
        elif char.islower():
            classes.append(1)
        elif char.isdigit():
            classes.append(2)
        else:
            classes.append(3)
    # Random-looking secrets switch frequently between upper, lower, digit,
    # and symbol classes; readable identifiers and paths do not.
    switches = sum(left != right for left, right in zip(classes, classes[1:]))
    if switches < 12:
        return False
    if classes.count(1) > 31:
        return False
    frequencies = Counter(value)
    entropy = -sum(
        (count / len(value)) * math.log2(count / len(value))
        for count in frequencies.values()
    )
    return entropy >= 3.8


def _redact_bare_aws_secret_keys(text: str) -> tuple[str, int]:
    pieces: list[str] = []
    last = 0
    count = 0
    for match in _BARE_AWS_SECRET_TOKEN_RE.finditer(text):
        value = match.group(0)
        near_access_key = _is_near_aws_access_key(text, match.start(), match.end())
        if not _looks_like_bare_aws_secret(value, near_access_key=near_access_key):
            continue
        pieces.append(text[last:match.start()])
        pieces.append("[REDACTED AWS SECRET ACCESS KEY]")
        last = match.end()
        count += 1
    if not count:
        return text, 0
    pieces.append(text[last:])
    return "".join(pieces), count


def is_sensitive_path(path: Path) -> bool:
    """Return True for paths that should never be read into evidence by default."""
    lowered_parts = {part.lower() for part in path.parts}
    name = path.name.lower()
    if name in SENSITIVE_FILE_NAMES:
        return True
    if name.startswith(".env"):
        return True
    if path.suffix.lower() in SENSITIVE_SUFFIXES:
        return True
    return bool(lowered_parts & SENSITIVE_PATH_PARTS)


def redact_text(text: str) -> tuple[str, list[RedactionFinding]]:
    """Redact common credentials while returning category counts only."""
    counts: dict[str, int] = {}
    redacted, bare_aws_count = _redact_bare_aws_secret_keys(text)
    if bare_aws_count:
        counts["aws-secret-key"] = counts.get("aws-secret-key", 0) + bare_aws_count
    for category, pattern, replacement in _SECRET_RULES:
        redacted, count = pattern.subn(replacement, redacted)
        if count:
            counts[category] = counts.get(category, 0) + count

    def replace_assignment(match: re.Match[str]) -> str:
        key = match.group("key").lower()
        value = match.group("value").lstrip()
        if value.startswith("[REDACTED"):
            return match.group(0)
        if key in {"pwd", "oldpwd"} and _looks_like_filesystem_path(value):
            return match.group(0)
        counts["sensitive-assignment"] = counts.get("sensitive-assignment", 0) + 1
        return f"{match.group('prefix')}[REDACTED]"

    redacted = _SENSITIVE_ASSIGNMENT.sub(replace_assignment, redacted)
    findings = [RedactionFinding(category=key, count=value) for key, value in sorted(counts.items())]
    return redacted, findings


def has_detectable_secret(text: str) -> list[RedactionFinding]:
    _, findings = redact_text(text)
    return findings


def read_text(path: Path, *, max_bytes: int = 1_000_000) -> str:
    data = path.read_bytes()
    if len(data) > max_bytes:
        data = data[:max_bytes]
    return data.decode("utf-8", errors="replace")


def iter_text_files(root: Path, *, include_project_files: bool = False) -> Iterator[Path]:
    root = root.resolve()
    allowed_roots = {"scripts", "references", "assets"}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        try:
            relative = path.relative_to(root)
        except ValueError:
            continue
        if any(part in {".git", "__pycache__", ".pytest_cache", ".mypy_cache", "dist"} for part in relative.parts):
            continue
        if is_sensitive_path(relative):
            continue
        if path.name in {"SKILL.md", "LICENSE"}:
            yield path
            continue
        if not include_project_files and relative.parts and relative.parts[0] not in allowed_roots:
            continue
        if path.suffix.lower() in TEXT_SUFFIXES:
            yield path


def run_command(args: Sequence[str], *, cwd: Path, timeout: float = 8.0) -> tuple[int, str, str]:
    try:
        completed = subprocess.run(
            list(args), cwd=str(cwd), capture_output=True, text=True, timeout=timeout,
            check=False, encoding="utf-8", errors="replace",
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, "", str(exc)
    return completed.returncode, completed.stdout, completed.stderr


def run_git(repo: Path, args: Sequence[str], *, timeout: float = 8.0) -> str:
    code, stdout, _ = run_command(["git", *args], cwd=repo, timeout=timeout)
    if code != 0:
        return ""
    # Preserve leading whitespace: porcelain status lines start with an
    # intentional space for worktree-only changes, and diff context lines do too.
    return stdout.rstrip("\r\n")


def find_git_root(path: Path) -> Path:
    path = path.resolve()
    candidate = path if path.is_dir() else path.parent
    root = run_git(candidate, ["rev-parse", "--show-toplevel"])
    return Path(root).resolve() if root else candidate


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-{2,}", "-", value).strip("-")
    return value


def valid_skill_name(value: str) -> bool:
    return bool(value and len(value) <= 64 and _NAME_RE.fullmatch(value))


def parse_frontmatter(text: str) -> tuple[dict[str, str], str, list[str]]:
    errors: list[str] = []
    if not text.startswith("---"):
        return {}, text, ["SKILL.md must start with YAML frontmatter delimited by ---"]
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, ["The first line must be exactly ---"]
    closing_index: int | None = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            closing_index = index
            break
    if closing_index is None:
        return {}, text, ["YAML frontmatter is missing a closing --- delimiter"]
    block = lines[1:closing_index]
    fields: dict[str, str] = {}
    index = 0
    while index < len(block):
        line = block[index]
        if not line.strip() or line.lstrip().startswith("#"):
            index += 1
            continue
        if line[0].isspace():
            index += 1
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not match:
            errors.append(f"Unrecognized top-level frontmatter line: {line}")
            index += 1
            continue
        key, raw_value = match.group(1), match.group(2).strip()
        if raw_value in {"|", ">"}:
            continuation: list[str] = []
            index += 1
            while index < len(block) and (not block[index].strip() or block[index][0].isspace()):
                continuation.append(block[index].strip())
                index += 1
            separator = "\n" if raw_value == "|" else " "
            fields[key] = separator.join(part for part in continuation if part).strip()
            continue
        if len(raw_value) >= 2 and raw_value[0] == raw_value[-1] and raw_value[0] in {"'", '"'}:
            raw_value = raw_value[1:-1]
        fields[key] = raw_value
        index += 1
    body = "\n".join(lines[closing_index + 1 :]).lstrip("\n")
    return fields, body, errors


def discover_skill_dirs(repo: Path) -> list[Path]:
    repo = repo.resolve()
    found: set[Path] = set()
    if (repo / "SKILL.md").is_file():
        found.add(repo)
    for container_name in SKILL_CONTAINERS:
        container = repo / container_name
        if not container.is_dir():
            continue
        for candidate in container.iterdir():
            if candidate.is_dir() and (candidate / "SKILL.md").is_file():
                found.add(candidate.resolve())
                continue
            if candidate.is_dir():
                for nested in candidate.iterdir():
                    if nested.is_dir() and (nested / "SKILL.md").is_file():
                        found.add(nested.resolve())
    return sorted(found)


def choose_skill_container(repo: Path) -> Path:
    repo = repo.resolve()
    for name in SKILL_CONTAINERS:
        candidate = repo / name
        if candidate.is_dir() and any(candidate.rglob("SKILL.md")):
            return candidate
    for name in SKILL_CONTAINERS:
        candidate = repo / name
        if candidate.is_dir():
            return candidate
    return repo / ".agents" / "skills"


def relative_markdown_links(markdown: str) -> list[str]:
    links: list[str] = []
    for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", markdown):
        target = target.strip().split(" ", 1)[0].strip("<>")
        if not target or target.startswith("#"):
            continue
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", target):
            continue
        links.append(target.split("#", 1)[0])
    return links


def summarize_findings(findings: Iterable[RedactionFinding]) -> dict[str, int]:
    summary: dict[str, int] = {}
    for finding in findings:
        summary[finding.category] = summary.get(finding.category, 0) + finding.count
    return dict(sorted(summary.items()))


def merge_count_maps(*maps: Mapping[str, int]) -> dict[str, int]:
    merged: dict[str, int] = {}
    for mapping in maps:
        for key, value in mapping.items():
            merged[key] = merged.get(key, 0) + int(value)
    return dict(sorted(merged.items()))
