#!/usr/bin/env python3
"""Scaffold a small repository-local Agent Skill reflex."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from ._common import choose_skill_container, find_git_root, slugify, valid_skill_name
except ImportError:  # pragma: no cover - direct script execution
    from _common import choose_skill_container, find_git_root, slugify, valid_skill_name


SKILL_ROOT = Path(__file__).resolve().parent.parent


def _render(template_name: str, replacements: dict[str, str]) -> str:
    template_path = SKILL_ROOT / "assets" / template_name
    text = template_path.read_text(encoding="utf-8")
    for key, value in replacements.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def scaffold_reflex(
    repo_path: Path,
    *,
    name: str,
    description: str,
    container: Path | None = None,
    force: bool = False,
) -> dict[str, object]:
    repo = find_git_root(repo_path)
    slug = slugify(name)
    if not valid_skill_name(slug):
        raise ValueError("name must become a 1-64 character lowercase alphanumeric/hyphen slug")
    if not description.strip() or len(description.strip()) > 1024:
        raise ValueError("description must contain 1-1024 characters")

    selected_container = container.resolve() if container else choose_skill_container(repo)
    destination = selected_container / slug
    if destination.exists() and not force:
        raise FileExistsError(f"destination already exists: {destination}")

    title = " ".join(word.capitalize() for word in slug.split("-"))
    replacements = {
        "NAME": slug,
        "TITLE": title,
        "DESCRIPTION": description.strip(),
        "ONE_SENTENCE_OUTCOME": "TODO: State the verified outcome this reflex produces.",
        "POSITIVE_TRIGGER_1": "TODO: Add a concrete situation that should activate this reflex.",
        "POSITIVE_TRIGGER_2": "TODO: Add a second positive trigger or remove this line.",
        "NEGATIVE_TRIGGER_1": "TODO: Add a similar situation where this reflex must not activate.",
        "NEGATIVE_TRIGGER_2": "TODO: Add a second anti-trigger or remove this line.",
        "INPUT_1": "TODO: List the repository files, commands, or context required.",
        "DOMAIN_GUARDRAIL": "TODO: Add the most important domain-specific safety boundary.",
        "STEP_1": "Inspect the relevant repository state and confirm the activation trigger.",
        "STEP_2": "Follow the verified procedure and preserve repository constraints.",
        "STEP_3": "Run the required checks and report observable evidence.",
        "VERIFICATION_COMMAND": "TODO: exact verification command",
        "OBSERVABLE_EXIT_CRITERION": "TODO: an observable, falsifiable result",
        "VERIFIED_LESSON": "TODO: When <trigger> occurs, perform <procedure> and verify with <check>.",
        "EVIDENCE_ITEM": "TODO: Add a sanitized fact from the completed session.",
        "SOURCE_PATH": "path/to/source",
        "WHY_IT_MATTERS": "TODO: Explain why this source constrains the procedure.",
        "ASSUMPTION_OR_NONE": "None recorded yet.",
        "EXCLUDED_CATEGORY_OR_NONE": "None recorded yet.",
        "CHECK_NAME": "Primary check",
        "COMMAND": "TODO: exact command",
        "EXPECTED": "TODO: observable success criterion",
        "POSITIVE_PROMPT": "TODO: synthetic prompt that should activate this reflex",
        "EXPECTED_ACTIVATION_BEHAVIOR": "TODO: behavior the agent must follow",
        "NEGATIVE_PROMPT": "TODO: similar prompt that must not activate this reflex",
        "EXPECTED_NON_ACTIVATION_BEHAVIOR": "TODO: why normal agent behavior is sufficient",
    }

    files = {
        destination / "SKILL.md": _render("SKILL.template.md", replacements),
        destination / "references" / "evidence.md": _render("evidence.template.md", replacements),
        destination / "references" / "verification.md": _render("verification.template.md", replacements),
        destination / "assets" / "evals.json": _render("evals.template.json", replacements),
    }

    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    try:
        relative_destination = destination.relative_to(repo)
        rendered_destination = str(relative_destination)
    except ValueError:
        rendered_destination = str(destination)

    return {
        "decision": "created-draft",
        "name": slug,
        "path": rendered_destination,
        "files": [str(path.relative_to(destination)) for path in files],
        "next_steps": [
            "Replace every TODO with observable evidence and a bounded procedure.",
            "Add positive and negative trigger cases.",
            "Run scripts/validate_reflex.py and relevant repository checks.",
            "Do not mark metadata.maturity as stable until checks pass.",
        ],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Scaffold a repository-local reflex skill.")
    parser.add_argument("--repo", default=".", help="Repository path (default: current directory).")
    parser.add_argument("--name", required=True, help="Skill name; it will be normalized to a slug.")
    parser.add_argument("--description", required=True, help="What the skill does and when to use it.")
    parser.add_argument("--container", help="Explicit output container, such as .agents/skills or skills.")
    parser.add_argument("--force", action="store_true", help="Overwrite the known scaffold files when the destination exists.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = scaffold_reflex(
            Path(args.repo),
            name=args.name,
            description=args.description,
            container=Path(args.container) if args.container else None,
            force=args.force,
        )
    except (ValueError, FileExistsError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
