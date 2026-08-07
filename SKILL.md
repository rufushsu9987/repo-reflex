---
name: repo-reflex
description: Turn a just-completed, corrected, or repeatedly troublesome coding-agent workflow into a small, tested, repository-local Agent Skill. Use when the user says "learn this", "capture this fix", "make this reusable", "save this workflow", "create a reflex", or asks the repository to remember a verified solution. Also use to improve an existing reflex after it fails. Do not use for unverified guesses, one-off incidents, secrets, or general note-taking.
license: MIT
compatibility: Requires repository file access. Optional helper scripts require Python 3.10 or newer. No network access or external model API is required.
metadata:
  author: rufushsu9987
  version: "0.1.0"
  category: agent-improvement
---

# RepoReflex

Turn a verified solution from the current coding session into a durable, reviewable repository skill.

**Core promise:** the same correction should not be necessary twice.

## When to use

Activate this skill when the user asks to:

- learn, remember, capture, preserve, or reuse a fix or workflow;
- turn the current solution into an Agent Skill;
- prevent a coding agent from repeating a recently corrected mistake;
- improve an existing repository skill after it produced a weak result;
- extract a repeatable procedure from a successful debugging or delivery session.

Typical trigger phrases include:

- “Learn this.”
- “Capture this fix as a reflex.”
- “Make this workflow reusable.”
- “Save what we learned for the next agent.”
- “Update the existing reflex so this does not happen again.”

## When not to use

Do not create or update a reflex when any of these are true:

- the result is still unverified;
- the lesson is a one-off incident with no likely recurrence;
- the proposed guidance depends on temporary service behavior or guessed facts;
- the only available evidence is hidden reasoning rather than observable work;
- the content would copy credentials, personal data, private chat transcripts, or large logs;
- an ordinary regression test, code comment, runbook entry, or existing project instruction is clearly the smaller and better artifact.

A skipped reflex is a valid result. Explain the reason and recommend the smallest durable alternative.

## Safety invariants

These rules are mandatory:

1. **Use observable evidence only.** Rely on user corrections, changed files, diffs, error messages, commands, tests, and final outcomes. Never request or preserve private chain-of-thought.
2. **Never capture secrets.** Redact tokens, passwords, private keys, authenticated URLs, cookies, environment values, and sensitive personal data before writing anything.
3. **Stay local by default.** Do not make network requests or call another model API. The current agent provides the judgment; bundled scripts provide deterministic collection and validation.
4. **Do not silently weaken safeguards.** Never turn a workaround that disables tests, authentication, authorization, TLS, scanning, policy checks, or validation into reusable guidance.
5. **Prefer references over copies.** Point to repository files and stable documentation instead of duplicating large code blocks or logs.
6. **Keep changes reviewable.** Create a small file set, report every changed path, and show the verification evidence.

Read [references/safe-capture.md](references/safe-capture.md) before handling evidence that may include credentials, customer data, production logs, or security-sensitive configuration.

## Operating modes

Determine the mode from the request and current repository state.

| Mode | Use when | Expected result |
| --- | --- | --- |
| `capture` | A verified lesson is new | Create one focused reflex package |
| `improve` | A related reflex already exists or just failed | Make the smallest compatible update and add a regression case |
| `validate` | The user asks whether a reflex is safe or high quality | Produce a score, blockers, warnings, and fixes |
| `inventory` | The user asks what the repository has learned | Summarize existing reflexes, overlap, staleness, and gaps |

## Workflow

### 1. Establish the verified lesson

Write a one-sentence candidate lesson using this shape:

> When **trigger/context** occurs, perform **repeatable procedure** because **observable evidence**, and verify success with **specific check**.

Reject vague candidates such as “be more careful,” “write better tests,” or “remember the architecture.” A useful reflex must change a future agent’s behavior in a specific situation.

### 2. Build a minimal evidence packet

Collect only what is necessary to justify and reproduce the lesson:

- the user correction or requirement that changed the approach;
- the exact failure symptom or decision point;
- changed file names and the smallest relevant diff snippets;
- commands that failed and later succeeded;
- tests, checks, or observed output that verified the final result;
- repository constraints that materially affect the procedure;
- related existing Agent Skills or project instructions.

When Python is available, locate this installed skill directory and run:

```bash
python scripts/collect_evidence.py \
  --repo . \
  --include-diff \
  --output .repo-reflex/evidence.json
```

The script intentionally ignores common credential files and redacts sensitive values. Review the packet before using it. Delete `.repo-reflex/evidence.json` after the reflex is created unless the user explicitly wants to retain it.

If the helper cannot run, collect the same fields manually. Do not block the workflow solely because Python is unavailable.

### 3. Triage: create, improve, route elsewhere, or skip

Score the candidate against the rubric in [references/extraction-rubric.md](references/extraction-rubric.md).

A reflex is usually justified only when the lesson is:

- **repeatable** — likely to recur in this repository or technology;
- **non-obvious** — a capable agent could reasonably miss it;
- **stable** — not tied to a transient incident or guessed future behavior;
- **verified** — supported by a successful check or clear user acceptance;
- **bounded** — narrow enough to activate without polluting unrelated work.

Search for existing `SKILL.md` files before creating a new skill. Prefer updating an existing reflex when its trigger and outcome substantially overlap.

Route a lesson to a smaller artifact instead when appropriate:

- one invariant enforceable by tooling → add or strengthen a test/linter/policy;
- one durable repository convention → update the canonical project instruction;
- operational procedure for humans and agents → update the runbook;
- multi-step, judgment-heavy, reusable workflow → create or improve an Agent Skill.

### 4. Define the reflex contract

Before writing files, state:

- **Name:** short lowercase slug;
- **Trigger:** concrete situations and user phrases;
- **Anti-trigger:** similar situations where it must not activate;
- **Inputs:** files, commands, or context it needs;
- **Procedure:** ordered, decision-aware steps;
- **Guardrails:** actions it must never take;
- **Verification:** commands and observable exit criteria;
- **Evidence:** sanitized facts supporting the procedure.

The generated description is the primary discovery mechanism. It must explain both what the reflex does and when to use it.

### 5. Choose the output location

Use the repository’s existing convention when one is clear. Check these locations in order:

1. an existing `skills/<name>/` collection;
2. an existing `.agents/skills/<name>/` collection;
3. an existing agent-specific skills directory used by the repository;
4. otherwise default to `.agents/skills/<name>/`.

Do not create duplicate copies for different agents. A standards-compatible skill can be installed or linked into agent-specific locations by an Agent Skills installer.

To create a safe initial structure, run:

```bash
python scripts/scaffold_reflex.py \
  --repo . \
  --name <reflex-name> \
  --description "<what it does and when to use it>"
```

The command refuses to overwrite an existing directory unless `--force` is explicitly supplied.

### 6. Write the smallest useful package

A normal reflex package contains:

```text
<skill-root>/<reflex-name>/
├── SKILL.md
├── references/
│   ├── evidence.md
│   └── verification.md
└── assets/
    └── evals.json
```

Write the files as follows:

- `SKILL.md`: trigger, anti-trigger, ordered workflow, guardrails, and verification summary;
- `references/evidence.md`: sanitized observable evidence, source paths, and assumptions;
- `references/verification.md`: exact checks, expected outcomes, and known limitations;
- `assets/evals.json`: positive trigger cases, negative trigger cases, and behavior assertions.

Keep `SKILL.md` concise. Move details into focused references and link only one level deep. Do not embed entire source files, logs, or conversations.

Use [references/output-contract.md](references/output-contract.md) for the generated file contract and schema.

### 7. Validate before declaring success

Run the deterministic validator:

```bash
python scripts/validate_reflex.py <path-to-reflex> --json
```

A releasable reflex must:

- satisfy the Agent Skills name and description constraints;
- contain no detected secrets or private-key material;
- have clear positive and negative activation cases;
- include a concrete verification path;
- avoid broken local references;
- score at least **80/100** with no blockers.

Then run the relevant repository tests or checks from the evidence packet. Do not claim that a check passed unless it was actually executed successfully.

Read [references/quality-gates.md](references/quality-gates.md) for the scoring model.

### 8. Present the result

Report the result using this compact structure:

```text
Decision: created | improved | routed | skipped
Reflex: <name or target artifact>
Lesson: <one sentence>
Files: <changed paths>
Verification: <commands actually run and outcomes>
Quality: <score>/100; blockers=<count>; warnings=<count>
Safety: <redactions or sensitive paths skipped>
Limitations: <remaining assumptions or none>
```

Show the relevant diff or summarize it precisely. Never hide generated changes behind a success statement.

## Improving an existing reflex

When a reflex fails or receives a correction:

1. identify the exact trigger and behavior that were wrong;
2. preserve the existing public intent unless it is fundamentally unsafe;
3. make the smallest change that fixes the failure;
4. add the failed case to `assets/evals.json` as a regression case;
5. update evidence and verification references;
6. increment `metadata.version` using patch for clarification/fix and minor for new behavior;
7. rerun validation and relevant repository checks;
8. report what changed and what remains uncertain.

Do not grow one reflex into a generic “do everything” skill. Split it when triggers, inputs, or verification paths no longer share one coherent outcome.

## Inventory mode

When asked what the repository has learned:

- find all valid `SKILL.md` files in common skill roots;
- summarize name, description, version, location, and last Git modification;
- flag duplicate triggers, missing verification, low-quality descriptions, and stale source references;
- recommend merge, update, archive, or keep decisions;
- do not modify files unless the user also asked for cleanup.

## Examples

### Capture a Terraform authentication fix

User request:

> We fixed the provider authentication by replacing a static key with workload identity. Capture this so another agent does not add keys again.

Expected behavior:

- verify the working identity flow and test command;
- redact all credential-like values;
- create a focused reflex whose guardrail forbids static credentials;
- include negative activation cases for unrelated local-only Terraform examples;
- record exact verification without copying environment secrets.

### Improve after a CI regression

User request:

> This reflex told the agent to cache `node_modules`, which broke our pnpm CI. Learn from the failure.

Expected behavior:

- find the existing CI/cache reflex;
- update only the package-manager branch;
- add the failed pnpm scenario as a regression case;
- verify the workflow syntax and, when possible, run the repository’s CI validation command;
- bump the reflex patch version.

### Skip a one-off outage

User request:

> The registry returned 503 once. Save this as a skill.

Expected behavior:

- skip creating a skill unless a stable, verified retry or fallback policy was established;
- recommend an incident note or monitored retry policy instead;
- explain that a transient symptom alone is not reusable procedural knowledge.
