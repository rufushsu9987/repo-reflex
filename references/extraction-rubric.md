# Reflex Extraction Rubric

Use this rubric before creating or expanding a repository reflex. The objective is not to maximize the number of skills. The objective is to preserve only procedural knowledge that reliably improves future agent behavior.

## Decision score

Score each dimension from 0 to 2.

| Dimension | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Repeatability | Unique incident | Might recur | Clearly recurring class of work |
| Non-obviousness | General knowledge | Repository nuance | Easy for capable agents to get wrong |
| Stability | Temporary or guessed | Some version coupling | Stable invariant or well-bounded version rule |
| Verification | No successful check | Indirect evidence | Exact successful test or user-verified result |
| Bounded trigger | Activates everywhere | Some ambiguity | Narrow positive and negative triggers |
| Procedural value | One fact | A few tips | Ordered decisions and actions |

### Interpretation

- **10–12:** create or improve a reflex.
- **7–9:** create only when the risk or recurrence cost is meaningful; otherwise use a smaller artifact.
- **4–6:** prefer a test, project instruction, runbook, or comment.
- **0–3:** skip. The evidence is not strong enough.

A security-critical invariant may justify preservation at a lower total score, but it should usually be enforced by policy or tests in addition to documentation.

## Artifact routing

| Lesson shape | Best artifact |
| --- | --- |
| One machine-checkable invariant | Test, linter, policy, schema, or CI gate |
| One stable repository convention | Canonical project instruction such as `AGENTS.md` |
| Human and agent operational sequence | Runbook |
| Multi-step workflow with decisions and verification | Agent Skill |
| Temporary outage or incident-specific observation | Incident note, not a skill |
| Unverified hypothesis | Nothing durable yet |

## Evidence hierarchy

Prefer evidence in this order:

1. a command or automated check that passed after the fix;
2. a reproducible behavior difference before and after the change;
3. a user correction or explicit acceptance tied to concrete output;
4. repository source, configuration, ADR, or official local documentation;
5. a narrow assumption clearly labeled as unverified.

Do not present an assumption as evidence.

## Create vs. improve

Update an existing reflex instead of creating a new one when at least two of these overlap:

- the same activation trigger;
- the same required inputs;
- the same ordered procedure;
- the same verification path;
- the same safety boundary;
- the same failure class.

Split an existing reflex when a new branch requires different triggers, tools, safety rules, and verification. Large generic skills are difficult to discover and easy to activate incorrectly.

## Strong candidates

- A CI fix where the package manager changes the correct caching strategy and the wrong cache caused a reproduced failure.
- A Kubernetes diagnosis workflow that must inspect events, probes, revisions, and rollout state in a specific order.
- A Terraform authentication rule that discovers and reuses the repository’s workload identity modules and forbids committed credentials.
- A database migration workflow with a repository-specific expand/migrate/contract sequence and rollback checks.
- A recurring code review correction that can be expressed as a bounded decision tree and verified with tests or static analysis.

## Weak candidates

- “Use clean code.”
- “The API returned 503 once.”
- “Remember that this project uses TypeScript,” when `package.json` and `tsconfig.json` already make that obvious.
- A copied chat transcript with no distilled procedure.
- A workaround that disables TLS verification or skips failing tests.
- A model preference or temporary benchmark result without a stable task trigger.

## Naming guidance

A good name describes the behavior, not the incident:

- `terraform-workload-identity` instead of `fix-auth-error-august-7`;
- `pnpm-ci-cache` instead of `github-actions-bug`;
- `kubernetes-rollout-diagnosis` instead of `deployment-stuck`.

Use lowercase letters, numbers, and hyphens. Keep the name specific enough to avoid collisions and short enough to remember.
