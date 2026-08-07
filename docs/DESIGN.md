# RepoReflex Design

## Product thesis

A coding-agent correction has high value only when it becomes an artifact that future agents can discover, review, and verify. Raw chat memory preserves too much irrelevant context and too little executable procedure. RepoReflex therefore stores **procedural reflexes beside the code they protect**.

The project intentionally separates two kinds of work:

- the host coding agent performs semantic judgment: what the lesson means, whether it is stable, and how to express the workflow;
- deterministic local helpers perform bounded mechanics: collect observable repository state, redact common credentials, scaffold files, validate quality, and package the skill.

This design avoids operating another agent runtime merely to improve the agent already in use.

## Goals

1. Convert a verified session outcome into one focused Agent Skill.
2. Improve an existing skill when a correction exposes a failure.
3. Reject one-off, unverified, unsafe, or redundant lessons.
4. Keep generated knowledge portable across Agent Skills-compatible clients.
5. Preserve evidence and verification without copying private transcripts or hidden reasoning.
6. Make every generated change ordinary, human-readable, version-controlled files.
7. Require no network service, database, or additional model API.

## Non-goals

RepoReflex is not:

- a vector memory database;
- a conversation recorder;
- an autonomous background-learning daemon;
- a benchmark optimizer that runs agents overnight;
- a generic prompt marketplace;
- a replacement for tests, policy-as-code, runbooks, or project instructions;
- a guarantee that pattern-based redaction catches every proprietary credential.

## Architecture

```mermaid
flowchart LR
    U[User asks to learn a verified fix] --> A[Host coding agent]
    R[Repository state] --> C[collect_evidence.py]
    C --> E[Sanitized evidence packet]
    E --> A
    A --> T{Triage}
    T -->|one-off / unverified| S[Skip with reason]
    T -->|single invariant| P[Test / policy / project instruction]
    T -->|overlap| I[Improve existing reflex]
    T -->|new workflow| N[Create reflex]
    I --> V[validate_reflex.py]
    N --> V
    V -->|blocker or score < 80| F[Fix or keep draft]
    V -->|pass| G[Commit with repository]
```

### Trust boundaries

| Boundary | Trust assumption | Mitigation |
| --- | --- | --- |
| Host agent | Can read and edit the current repository | Generated files remain reviewable; no hidden state is required |
| Git working tree | May contain sensitive or irrelevant data | Sensitive paths are skipped; diffs are bounded and redacted |
| User correction | May be incomplete or specific to one incident | Triage requires stability and verification |
| Helper scripts | Run locally with repository access | Standard library only, read-only Git commands, no network calls |
| Generated skill | May over-activate or encode a bad lesson | Positive/negative triggers, regression cases, score gate, human review |

## Data flow

### Evidence collection

The collector reads only:

- Git branch, short commit ID, status, diff stat, and optional bounded diff;
- common project manifests used to suggest verification commands;
- existing conventional `SKILL.md` locations.

It does not execute project tests, inspect shell history, read conversation archives, or access network services. Suggested commands are clearly marked as **not run**.

### Redaction

The redactor applies deterministic patterns for common private keys, provider tokens, bearer tokens, JWTs, authenticated URLs, and sensitive assignments. It returns category counts, never matched values.

Sensitive files are skipped before reading. Redaction remains defense-in-depth because organizations may use credential formats unknown to the project.

### Triage

The host agent evaluates six dimensions:

- repeatability;
- non-obviousness;
- stability;
- verification strength;
- bounded activation;
- procedural value.

The correct output can be create, improve, route elsewhere, or skip. This prevents “memory hoarding,” where every incidental fact becomes permanent context.

### Generated package

A generated reflex defaults to:

```text
.agents/skills/<name>/
├── SKILL.md
├── references/evidence.md
├── references/verification.md
└── assets/evals.json
```

The repository’s existing skill convention wins when present. RepoReflex never creates duplicate copies for every client.

## Quality model

The validator allocates 100 points:

| Dimension | Points |
| --- | ---: |
| Agent Skills specification | 20 |
| Discoverability and trigger quality | 15 |
| Procedural specificity | 20 |
| Verification | 20 |
| Safety and privacy | 15 |
| Context efficiency | 10 |

A skill passes at 80 or higher only when no blocker exists. Blockers include malformed metadata, missing observable verification, broken local links, invalid eval JSON, Python syntax errors, unresolved scaffold placeholders, directory/name mismatch, and detected credential-like material.

## Why files instead of a database?

Files are not universally better than a database. They are better for this product’s narrow objective:

- Git already provides history, review, authorship, branching, rollback, and distribution;
- Agent Skills clients discover the files directly;
- teams can audit exact instructions without a specialized viewer;
- repository-local knowledge stays coupled to the code version it describes;
- removal is explicit rather than an opaque memory deletion operation.

A database is more appropriate for high-volume episodic recall, semantic search across conversations, or personalized facts. RepoReflex deliberately focuses on low-volume, high-value procedures.

## Compatibility strategy

RepoReflex uses the open Agent Skills structure only:

- required `SKILL.md` with `name` and `description`;
- optional `scripts/`, `references/`, and `assets/`;
- no mandatory client-specific hooks;
- no required `allowed-tools` field;
- no proprietary runtime metadata.

Natural-language triggers are the common denominator. Client-specific slash commands may be added by downstream users without changing the canonical skill.

## Versioning generated reflexes

Generated skills use semantic versioning in frontmatter metadata:

- patch: correction, guardrail, clarification, or regression fixture;
- minor: new trigger class, workflow branch, supported tool, or verification path;
- major: incompatible intent, input, or outcome change.

The package itself follows the same release discipline.

## Future extensions

The most valuable next steps are intentionally bounded:

1. inventory overlap detection across many repository reflexes;
2. a reusable benchmark fixture format for comparing agent behavior before and after a reflex;
3. a pull-request summary that explains why a new reflex is justified;
4. anonymized community examples built from reproducible public fixes;
5. optional integration with existing skill validators rather than another proprietary registry.
