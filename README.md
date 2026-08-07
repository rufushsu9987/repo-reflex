<div align="center">
  <img src="docs/hero.svg" alt="RepoReflex — Your repository learns from every agent session" width="100%" />

# RepoReflex

## **Stop fixing the same AI agent mistake twice.**

Turn verified corrections into tested, repository-local Agent Skills.

**Install once. Use across 70+ agent environments.**

```bash
npx skills add rufushsu9987/repo-reflex -g -y
```

**Verified with `skills@1.5.22`:** Codex · Claude Code · Gemini CLI · GitHub Copilot · Kiro CLI · OpenCode · Mistral Vibe · Antigravity CLI · dozens more

> Agent mistake → Human correction → Tests pass → RepoReflex → Reusable repository reflex

[![CI](https://github.com/rufushsu9987/repo-reflex/actions/workflows/ci.yml/badge.svg)](https://github.com/rufushsu9987/repo-reflex/actions/workflows/ci.yml)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-open%20standard-6C63FF)](https://agentskills.io)
[![No external API](https://img.shields.io/badge/external%20API-none-2EA043)](#privacy-and-security)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[繁體中文](README.zh-TW.md) · [Design](docs/DESIGN.md) · [Landscape](docs/LANDSCAPE.md) · [Launch playbook](docs/LAUNCH-PLAYBOOK.md)
</div>

---

## The correction should not die with the conversation

Coding agents can solve a difficult problem and still repeat the same mistake in the next session. Chat history is not a reliable engineering artifact: it is hard to review, hard to version, noisy, and often unavailable after context compaction.

RepoReflex turns the **observable result** of a successful session into a compact Agent Skill that travels with the repository:

```text
verified fix
    ↓
minimal evidence
    ↓
create / improve / skip decision
    ↓
SKILL.md + verification + trigger evals
    ↓
local validation and version control
```

> **Every correction becomes a regression case. Every solved workflow becomes a reflex.**

## 30-second quick start

Install the skill globally with the open Agent Skills CLI:

```bash
npx skills add rufushsu9987/repo-reflex -g -y
```

A real global-install smoke test with `skills@1.5.22` cloned this repository, discovered exactly one `repo-reflex` skill, and installed it to `~/.agents/skills/repo-reflex`. The CLI reported 76 agent environments and installed RepoReflex for Codex, Claude Code, Gemini CLI, GitHub Copilot, Kiro CLI, OpenCode, Mistral Vibe, Antigravity CLI, and other compatible agents. PromptScript was the only reported global-install exception because that agent does not support global skill installation.

Then finish a task in your coding agent and say:

```text
Capture this fix as a repo reflex.
```

Other natural triggers:

```text
Learn this.
Make this workflow reusable.
Save what we learned for the next agent.
Update the existing reflex so this failure cannot recur.
```

RepoReflex will inspect the current repository and visible task evidence, decide whether a skill is justified, redact sensitive values, create or update the smallest durable artifact, add trigger/regression cases, and validate it.

## What it creates

By default, a new reflex is stored with the code it protects:

```text
.agents/skills/terraform-workload-identity/
├── SKILL.md
├── references/
│   ├── evidence.md
│   └── verification.md
└── assets/
    └── evals.json
```

The output is:

- **portable** — plain Agent Skills files rather than a proprietary memory database;
- **reviewable** — every instruction and assumption is visible in Git;
- **selective** — one-off incidents and unverified guesses are rejected;
- **testable** — positive, negative, and regression activation cases are recorded;
- **safe by default** — no network access and deterministic secret redaction;
- **context-efficient** — concise `SKILL.md`, details loaded from references only when needed.

## Why RepoReflex instead of another agent-memory framework?

| Approach | Durable | Reviewable in Git | Cross-agent | Extra service/API | Learns verified procedure |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chat history | Partial | No | No | No | Unstructured |
| Vector/SQLite memory | Yes | Usually no | Framework-dependent | Often | Often stores facts, not workflows |
| Manual `SKILL.md` authoring | Yes | Yes | Yes | No | Yes, but slow |
| Heavy self-improvement framework | Yes | Partial | Varies | Common | Yes |
| **RepoReflex** | **Yes** | **Yes** | **Yes** | **None** | **Yes, with verification** |

RepoReflex is deliberately not an autonomous runtime. It lets the coding agent you already use perform the semantic judgment, while small Python helpers handle evidence collection, redaction, scaffolding, packaging, and validation deterministically.

### How it differs from transcript-to-skill tools

Transcript-driven tools are useful when a complete session export is available and appropriate to retain. RepoReflex is optimized for a different trust boundary:

- the full transcript is optional and private reasoning is out of scope;
- claims must point to reviewable repository evidence or be labeled as assumptions;
- a lesson may be routed to a test, policy, runbook, or project instruction instead of becoming a Skill;
- every created reflex ships with anti-triggers, regression cases, verification evidence, and a deterministic quality gate.

See the [landscape and design boundary](docs/LANDSCAPE.md) for a transparent comparison with related projects.

## Core workflow

### 1. Capture observable evidence

RepoReflex uses only the artifacts a reviewer can inspect:

- user corrections and requirements;
- changed files and minimal diff snippets;
- exact error symptoms;
- commands that failed and later succeeded;
- tests and checks that verified the result;
- repository constraints and related existing skills.

It never needs private chain-of-thought or a full conversation export.

### 2. Decide whether the repository should learn it

A candidate must be repeatable, non-obvious, stable, verified, and narrow enough to activate safely. RepoReflex may:

- create a new skill;
- improve an overlapping skill;
- route a simple invariant to a test, policy, runbook, or project instruction;
- skip a one-off or unverified lesson.

### 3. Crystallize the smallest reusable procedure

The generated skill declares:

- when it should and should not activate;
- what inputs it needs;
- the ordered procedure and decision points;
- safety guardrails;
- exact verification and exit criteria;
- sanitized evidence and remaining assumptions.

### 4. Gate it before reuse

The bundled validator checks specification compliance, trigger quality, references, Python syntax, secret exposure, safety signals, verification coverage, eval cases, and context size. A releasable reflex requires at least **80/100** and zero blockers.

```bash
python scripts/validate_reflex.py . --json
```

## Optional deterministic helpers

The core skill is readable and can be followed manually. Python 3.10+ unlocks these zero-dependency helpers:

```bash
# Collect a sanitized evidence packet from the current Git repository
python scripts/collect_evidence.py --repo . --include-diff \
  --output .repo-reflex/evidence.json

# Scaffold a new repository-local reflex
python scripts/scaffold_reflex.py --repo . \
  --name kubernetes-rollout-diagnosis \
  --description "Diagnose stalled Kubernetes rollouts using events, probes, and revision state. Use when a Deployment rollout stalls or times out."

# Redact a text file or stdin
python scripts/redact.py evidence.txt --output evidence.redacted.txt

# Validate and score any Agent Skill
python scripts/validate_reflex.py .agents/skills/kubernetes-rollout-diagnosis --json

# Build a Claude-uploadable .skill archive
python scripts/package_skill.py --source . --output dist/repo-reflex.skill
```

No package installation is required.

## Example: a fix that compounds

You corrected an agent that tried to add a long-lived cloud key to Terraform. The final solution uses workload identity and passes the repository’s validation.

RepoReflex creates a skill with:

- a trigger for cloud-provider authentication work in this repository;
- a guardrail prohibiting static credentials and committed secret values;
- a procedure for discovering the existing identity federation modules;
- a negative case for isolated local examples where no cloud authentication is involved;
- exact `terraform fmt`, `validate`, policy, and integration checks actually used;
- source references and sanitized evidence.

The next compatible agent discovers that procedure from the repository before proposing another key.

## Compatibility

RepoReflex follows the open Agent Skills format and uses only standard `SKILL.md`, `scripts/`, `references/`, and `assets/` content. The optional scripts require Python 3.10+ and Git for evidence collection. The skill itself does not require a specific model provider.

The public-install path has now been smoke-tested with `skills@1.5.22`:

```bash
npx skills add rufushsu9987/repo-reflex -g -y
```

Observed result:

```text
Repository cloned
Found 1 skill
Skill: repo-reflex
76 agents
Installation complete
Installed: Codex, Claude Code, Gemini CLI, GitHub Copilot,
           Kiro CLI, OpenCode, Mistral Vibe, Antigravity CLI + more
```

`PromptScript` currently reports that it does not support global skill installation; this is an agent-side installation limitation rather than a RepoReflex validation failure.

You can also install project-locally or target selected agents:

```bash
# Project-local installation
npx skills add rufushsu9987/repo-reflex -y

# Global installation for selected agents
npx skills add rufushsu9987/repo-reflex -g -y \
  -a codex -a claude-code -a cursor

# Use once without permanent installation
npx skills use rufushsu9987/repo-reflex
```

## Privacy and security

RepoReflex is local-first by design:

- no telemetry;
- no network calls from bundled scripts;
- no external LLM/API key;
- common credential files are skipped;
- tokens, private keys, authenticated URLs, and sensitive assignments are redacted;
- private chat transcripts and hidden reasoning are explicitly out of scope;
- dangerous or security-weakening instructions are validation blockers or warnings.

Redaction is defense-in-depth, not a substitute for review. Inspect generated evidence before committing it. See [SECURITY.md](SECURITY.md) and [references/safe-capture.md](references/safe-capture.md).

## Design principles

1. **Evidence over memory** — preserve what happened, not an unverifiable story about it.
2. **Selective learning** — refusing a weak lesson is better than accumulating bad instructions.
3. **Executable verification** — every reusable procedure needs an observable success condition.
4. **Local and portable** — knowledge should move with the repository and work across agents.
5. **Progressive disclosure** — discovery stays small; details load only when needed.
6. **Human-readable evolution** — changes are ordinary files, diffs, reviews, and releases.

## Development

```bash
git clone https://github.com/rufushsu9987/repo-reflex.git
cd repo-reflex

make test
make validate
make package
```

The project intentionally uses Python’s standard library only.

## Roadmap

- [x] Evidence collection with deterministic redaction
- [x] Create / improve / route / skip workflow
- [x] Portable reflex scaffold and trigger evals
- [x] Quality score and safety blockers
- [x] Reproducible `.skill` packaging
- [x] Public `npx skills add` installation smoke test
- [ ] Overlap report across a repository’s full reflex inventory
- [ ] Before/after benchmark fixtures for popular coding-agent failure patterns
- [ ] Optional pull-request summary generator
- [ ] Community reflex gallery built from real, reproducible fixes

## Contributing

Battle-tested contributions are welcome. A new rule or workflow should include the failure it prevents, observable evidence, positive and negative trigger cases, and a verification path. Read [CONTRIBUTING.md](CONTRIBUTING.md).

## Star the idea, not the hype

A star helps other developers find a smaller alternative to opaque agent memory stacks. More importantly, open an issue with a correction your agent keeps forgetting — those real failures are the best roadmap.

## License

MIT © 2026 Rufus Hsu
