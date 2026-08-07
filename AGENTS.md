# Repository Instructions for Coding Agents

## Purpose

RepoReflex turns verified coding-agent lessons into portable, repository-local Agent Skills. Protect the project’s local-first, dependency-free, evidence-based design.

## Non-negotiable constraints

- Do not add telemetry, background services, databases, network calls, or required external model APIs to the core workflow.
- Do not request, reconstruct, persist, or expose private chain-of-thought.
- Do not place real credentials, private endpoints, customer data, or proprietary repository content in tests, examples, docs, issues, or generated artifacts.
- Do not weaken authentication, authorization, TLS, tests, scanning, or policy gates as a reusable solution.
- Do not add a runtime dependency without an explicit design discussion and strong justification.
- Use read-only Git commands in evidence collection.
- Never use `shell=True` for subprocesses.
- Do not silently overwrite an existing generated reflex.

## Required checks

After changing Python, skill instructions, templates, examples, or packaging:

```bash
python -m unittest discover -s tests -v
python scripts/validate_reflex.py . --strict
python scripts/validate_reflex.py examples/pnpm-ci-cache --strict
python scripts/validate_reflex.py examples/terraform-workload-identity --strict
python scripts/package_skill.py --source . --output dist/repo-reflex.skill
```

Report actual results. Never state that a check passed unless it was executed successfully.

## Change guidance

- Prefer the smallest focused edit.
- Add a regression fixture for every bug fix.
- Keep errors actionable without echoing sensitive values.
- Preserve deterministic archive output.
- Keep `SKILL.md` concise and move detail into one-level references.
- Update README and CHANGELOG for user-visible behavior.
- Explain limitations and assumptions rather than inventing certainty.
