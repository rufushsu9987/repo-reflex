#!/usr/bin/env python3
"""Validate and score an Agent Skill using deterministic RepoReflex gates."""

from __future__ import annotations

import argparse
import ast
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

try:
    from ._common import has_detectable_secret, iter_text_files, parse_frontmatter, read_text, relative_markdown_links, valid_skill_name
except ImportError:  # pragma: no cover
    from _common import has_detectable_secret, iter_text_files, parse_frontmatter, read_text, relative_markdown_links, valid_skill_name


@dataclass(frozen=True)
class Finding:
    code: str
    message: str
    path: str | None = None


_SECURITY_WEAKENING_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("verify-false", re.compile(r"(?i)\bverify\s*=\s*false\b")),
    ("insecure-flag", re.compile(r"(?i)(?<![\w-])--insecure\b")),
    ("no-check-certificate", re.compile(r"(?i)--no-check-certificate\b")),
    ("node-tls-reject-off", re.compile(r"(?i)\bNODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['\"]?0\b")),
    ("python-https-verify-off", re.compile(r"(?i)\bPYTHONHTTPSVERIFY\s*=\s*['\"]?0\b")),
    ("git-ssl-no-verify", re.compile(r"(?i)\bGIT_SSL_NO_VERIFY\s*=\s*['\"]?(?:1|true)\b")),
    ("ssl-verify-off", re.compile(r"(?i)\b(?:sslVerify|strict-ssl)\s*['\"]?\s*[:=]\s*['\"]?(?:false|0|no)\b")),
    ("reject-unauthorized-false", re.compile(r"(?i)\brejectUnauthorized\s*['\"]?\s*[:=]\s*['\"]?false\b")),
    ("insecure-skip-verify", re.compile(r"(?i)\bInsecureSkipVerify\s*['\"]?\s*[:=]\s*['\"]?true\b")),
    ("curl-insecure", re.compile(r"(?i)(?<![\w-])curl\b(?:(?!\bcurl\b)[^\n])*\s-[A-Za-z]*k[A-Za-z]*(?=[\s;&|)'\"]|$)")),
)


_CLAUSE_BOUNDARY_RE = re.compile(
    r"(?i)(?:\r?\n)+|;|(?<=[.!?])\s+|\b(?:but|however|then|instead(?!\s+of\b))\b"
)

_PROHIBITION_MARKER_RE = re.compile(
    r"(?i)(?<![\w-])(?:"
    r"never|"
    r"(?:do|does|did|must|should|shall|will|can|could|may|might|would)\s*(?:n['\u2019]?t|\s+not)|"
    r"don['\u2019]t|doesn['\u2019]t|didn['\u2019]t|mustn['\u2019]t|shouldn['\u2019]t|"
    r"can['\u2019]t|cannot|won['\u2019]t|wouldn['\u2019]t|couldn['\u2019]t|mightn['\u2019]t|"
    r"avoid(?:s|ed|ing)?|"
    r"prohibit(?:s|ed|ing)?|forbid(?:s|den|ding)?|disallow(?:s|ed|ing)?|"
    r"refuse(?:s|d)?\s+to|prevent(?:s|ed|ing)?|ban(?:s|ned|ning)?|"
    r"not\s+(?:allowed|permitted|acceptable|recommended)|"
    r"not\s+to|"
    r"not\s+(?=(?:use|using|pass|passing|run|running|disable|disabling|set|setting|enable|enabling|curl)\b)|"
    r"no\s+(?:need\s+to\s+)?(?:use|using|pass|passing|run|running|disable|disabling|set|setting)|"
    r"rather\s+than|instead\s+of|as\s+opposed\s+to"
    r")(?![\w-])"
)

_DIRECT_PREFIX_NEGATION_RE = re.compile(
    r"(?i)(?:\bnot|\bwithout(?:\s+(?:using|passing|running|setting|disabling))?)\s*$"
)

_WEAKENING_ALTERNATIVE_RE = (
    r"(?:verify\s*=\s*false|"
    r"--insecure\b|"
    r"--no-check-certificate\b|"
    r"NODE_TLS_REJECT_UNAUTHORIZED\s*=\s*['\"]?0\b|"
    r"PYTHONHTTPSVERIFY\s*=\s*['\"]?0\b|"
    r"GIT_SSL_NO_VERIFY\s*=\s*['\"]?(?:1|true)\b|"
    r"(?:sslVerify|strict-ssl)\s*['\"]?\s*[:=]\s*['\"]?(?:false|0|no)\b|"
    r"rejectUnauthorized\s*['\"]?\s*[:=]\s*['\"]?false\b|"
    r"InsecureSkipVerify\s*['\"]?\s*[:=]\s*['\"]?true\b|"
    r"curl\s+-[A-Za-z]*k[A-Za-z]*)"
)

_PROHIBITION_VERB_RE = (
    r"(?:use|using|pass|passing|run|running|set|setting|enable|enabling|disable|disabling|"
    r"add|adding|include|including|specify|specifying|supply|supplying|send|sending|"
    r"write|writing|accept|accepting|allow|allowing|invoke|invoking|call|calling|"
    r"execute|executing|enable|turn\s+on|turn\s+off|provide|providing|put|putting|"
    r"leave|leaving|curl)"
)

_PROHIBITION_GAP_RE = re.compile(
    rf"(?i)^[\s`'\"\[]*"
    rf"(?:(?:ever|again|accidentally|simply|just|also|directly|explicitly|strictly|actually|always)\s+){{0,3}}"
    rf"(?:(?:{_PROHIBITION_VERB_RE})[\s`'\"]*)*"
    rf"(?:{_WEAKENING_ALTERNATIVE_RE}[\s`'\"]*"
    rf"(?:(?:[,/]|\band\b|\bor\b)[\s`'\"]*(?:(?:{_PROHIBITION_VERB_RE})[\s`'\"]*)*)?)*"
    rf"$"
)

_PROHIBITION_AFTER_RE = re.compile(
    r"(?i)^[\s`'\")\]}:,;.(\[]*(?:"
    r"(?:is|are|was|were|would\s+be|should\s+be|must\s+be|remains?)\s+"
    r"(?:strictly\s+)?(?:prohibited|forbidden|disallowed|banned|avoided|discouraged|unsafe|insecure|"
    r"not\s+(?:allowed|permitted|acceptable|recommended|supported)|"
    r"never\s+(?:allowed|permitted|used))|"
    r"(?:is|are|must|should|shall|will|can|may|could)\s+(?:not|never)\s+(?:be\s+)?"
    r"(?:used|passed|allowed|permitted|enabled|accepted|recommended)|"
    r"(?:must|should|shall|can|may|will)\s+(?:not|never)\b|"
    r"(?:prohibited|forbidden|disallowed|banned)\b"
    r")"
)


def _iter_clauses(text: str) -> list[str]:
    clauses: list[str] = []
    start = 0
    for boundary in _CLAUSE_BOUNDARY_RE.finditer(text):
        if boundary.start() > start:
            clauses.append(text[start : boundary.start()])
        start = boundary.end()
    if start < len(text):
        clauses.append(text[start:])
    return clauses


def _is_prohibited_mention(clause: str, match: re.Match[str]) -> bool:
    prefix = clause[: match.start()]
    suffix = clause[match.end() :]
    markers = list(_PROHIBITION_MARKER_RE.finditer(prefix))
    if markers:
        marker = markers[-1]
        gap = prefix[marker.end() :]
        if len(gap) <= 200 and _PROHIBITION_GAP_RE.fullmatch(gap):
            return True
    if _DIRECT_PREFIX_NEGATION_RE.search(prefix):
        return True
    return bool(_PROHIBITION_AFTER_RE.match(suffix))


def _security_weakening_labels(markdown_text: str) -> set[str]:
    labels: set[str] = set()
    for clause in _iter_clauses(markdown_text):
        for label, pattern in _SECURITY_WEAKENING_PATTERNS:
            if label in labels:
                continue
            for match in pattern.finditer(clause):
                if not _is_prohibited_mention(clause, match):
                    labels.add(label)
                    break
    return labels


def _is_repository_root_skill(root: Path, name: str) -> bool:
    """Allow the RepoReflex repository root skill to be cloned under any folder name."""
    return (
        name == "repo-reflex"
        and (root / "scripts" / "validate_reflex.py").is_file()
        and (root / "scripts" / "_common.py").is_file()
        and (root / "references" / "quality-gates.md").is_file()
    )


def _sections(body: str) -> set[str]:
    return {re.sub(r"\s+", " ", m.group(1).strip().lower()) for m in re.finditer(r"(?m)^##+\s+(.+?)\s*$", body)}


def _has_section(body: str, name: str) -> bool:
    aliases = {"verification": ("verification", "validate before")}
    candidates = aliases.get(name, (name,))
    return any(any(candidate in heading for candidate in candidates) for heading in _sections(body))


def _load_evals(root: Path, name: str, blockers: list[Finding]) -> dict[str, Any] | None:
    path = root / "assets" / "evals.json"
    if not path.is_file():
        blockers.append(Finding("evals-missing", "Add assets/evals.json with positive and negative triggers.", str(path)))
        return None
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        blockers.append(Finding("evals-invalid-json", f"assets/evals.json is invalid: {exc}", str(path)))
        return None
    if not isinstance(value, dict):
        blockers.append(Finding("evals-invalid-shape", "assets/evals.json must be an object.", str(path)))
        return None
    if value.get("skill") != name:
        blockers.append(Finding("evals-skill-mismatch", f"evals skill must equal '{name}'.", str(path)))
    for key in ("positive_triggers", "negative_triggers", "regressions"):
        if not isinstance(value.get(key), list):
            blockers.append(Finding(f"evals-{key}-invalid", f"{key} must be an array.", str(path)))
    return value


def validate_skill(path: Path) -> dict[str, Any]:
    root = path.resolve()
    skill_file = root / "SKILL.md"
    blockers: list[Finding] = []
    warnings: list[Finding] = []
    dimensions = {
        "specification": 20,
        "discoverability": 15,
        "procedure": 20,
        "verification": 20,
        "safety": 15,
        "context_efficiency": 10,
    }

    if not skill_file.is_file():
        blockers.append(Finding("skill-md-missing", "SKILL.md was not found at the skill root.", str(skill_file)))
        return {"path": str(root), "name": None, "score": 0, "passed": False, "dimensions": {k: 0 for k in dimensions}, "metrics": {}, "blockers": [asdict(x) for x in blockers], "warnings": []}

    text = read_text(skill_file)
    fields, body, fm_errors = parse_frontmatter(text)
    for error in fm_errors:
        blockers.append(Finding("frontmatter-invalid", error, "SKILL.md"))
    name = fields.get("name", "").strip()
    description = fields.get("description", "").strip()

    if not valid_skill_name(name):
        blockers.append(Finding("name-invalid", "name must be a 1-64 character lowercase alphanumeric/hyphen slug.", "SKILL.md"))
    if not description or len(description) > 1024:
        blockers.append(Finding("description-invalid", "description must contain 1-1024 characters.", "SKILL.md"))
    if name and root.name != name and not _is_repository_root_skill(root, name):
        blockers.append(Finding("directory-name-mismatch", f"skill directory '{root.name}' must match frontmatter name '{name}'.", str(root)))
    markdown_files: list[tuple[Path, str]] = [(skill_file, text)]
    references_dir = root / "references"
    if references_dir.is_dir():
        for reference in sorted(references_dir.rglob("*.md")):
            markdown_files.append((reference, read_text(reference)))

    for markdown_path, markdown_text in markdown_files:
        relative_markdown = markdown_path.relative_to(root).as_posix()
        if re.search(r"\bTODO\b", markdown_text) or "{{" in markdown_text or "}}" in markdown_text:
            blockers.append(Finding("unresolved-placeholder", f"{relative_markdown} contains unresolved TODO or template placeholders.", relative_markdown))
        for label in sorted(_security_weakening_labels(markdown_text)):
            blockers.append(Finding("security-control-disabled", f"Instructions must not disable security controls ({label}).", relative_markdown))

    for target in relative_markdown_links(text):
        destination = (root / target).resolve()
        try:
            destination.relative_to(root)
        except ValueError:
            blockers.append(Finding("broken-local-link", f"Local link escapes skill root: {target}", "SKILL.md"))
            continue
        if not destination.exists():
            blockers.append(Finding("broken-local-link", f"Local link target does not exist: {target}", "SKILL.md"))

    if "use when" not in description.lower():
        warnings.append(Finding("description-trigger-weak", "description should include a concrete 'Use when ...' condition.", "SKILL.md"))
    for section in ("when to use", "when not to use", "workflow", "verification"):
        if not _has_section(body, section):
            code = "verification-section-missing" if section == "verification" else f"{section.replace(' ', '-')}-missing"
            target = blockers if section == "verification" else warnings
            target.append(Finding(code, f"Add a '{section.title()}' section.", "SKILL.md"))

    numbered_steps = len(re.findall(r"(?m)^\s*\d+\.\s+", body))
    if numbered_steps < 3:
        warnings.append(Finding("ordered-steps-missing", "Provide at least three ordered workflow steps.", "SKILL.md"))
    if "success requires" not in body.lower() and "observable" not in body.lower():
        blockers.append(Finding("observable-exit-criterion-missing", "Verification must define an observable success criterion.", "SKILL.md"))

    evals = _load_evals(root, name, blockers)
    if evals is not None:
        if not evals.get("positive_triggers"):
            warnings.append(Finding("positive-triggers-empty", "At least one positive trigger is required.", str(root)))
        if not evals.get("negative_triggers"):
            warnings.append(Finding("negative-triggers-empty", "At least one negative trigger is required.", str(root)))

    secret_files: list[tuple[str, str]] = []
    for file_path in iter_text_files(root):
        findings = has_detectable_secret(read_text(file_path))
        if file_path.suffix == ".py":
            findings = [item for item in findings if item.category != "sensitive-assignment"]
        for finding in findings:
            secret_files.append((str(file_path.relative_to(root)), finding.category))
    for relative, category in secret_files:
        blockers.append(Finding("secret-detected", f"Detected credential-like material ({category}).", relative))

    for script in sorted((root / "scripts").glob("*.py")) if (root / "scripts").is_dir() else []:
        try:
            ast.parse(script.read_text(encoding="utf-8"), filename=str(script))
        except (OSError, SyntaxError) as exc:
            blockers.append(Finding("python-syntax-invalid", f"Python helper does not parse: {exc}", str(script)))

    line_count = len(text.splitlines())
    if line_count > 500:
        blockers.append(Finding("skill-md-too-long", f"SKILL.md has {line_count} lines; keep it below 500.", "SKILL.md"))
    elif line_count > 300:
        warnings.append(Finding("skill-md-long", f"SKILL.md has {line_count} lines; move detail to references.", "SKILL.md"))

    if blockers:
        score = 79
    else:
        penalty = min(20, len(warnings) * 2)
        score = 100 - penalty
    passed = not blockers and score >= 80
    if blockers:
        dimensions["specification"] = max(0, dimensions["specification"] - min(20, len(blockers) * 2))
    if warnings:
        dimensions["discoverability"] = max(0, dimensions["discoverability"] - min(15, len(warnings)))

    return {
        "path": str(root),
        "name": name or None,
        "score": score,
        "passed": passed,
        "dimensions": dimensions,
        "metrics": {
            "skill_md_lines": line_count,
            "description_characters": len(description),
            "local_links": len(relative_markdown_links(text)),
            "reference_files": len(list((root / "references").glob("*.md"))) if (root / "references").is_dir() else 0,
            "positive_triggers": len(evals.get("positive_triggers", [])) if evals else 0,
            "negative_triggers": len(evals.get("negative_triggers", [])) if evals else 0,
            "regressions": len(evals.get("regressions", [])) if evals else 0,
        },
        "blockers": [asdict(x) for x in blockers],
        "warnings": [asdict(x) for x in warnings],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate and score an Agent Skill directory.")
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv)
    report = validate_skill(Path(args.path))
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"{'PASS' if report['passed'] else 'FAIL'} {report.get('name') or '<unknown>'}: {report['score']}/100")
        for item in report["blockers"]:
            print(f"  BLOCKER [{item['code']}]: {item['message']}")
        for item in report["warnings"]:
            print(f"  WARNING [{item['code']}]: {item['message']}")
    if not report["passed"] or (args.strict and report["warnings"]):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
