# Generated Reflex Output Contract

A generated reflex is a focused Agent Skill package. Keep the package understandable without RepoReflex itself.

## Required files

### `SKILL.md`

Must include:

- valid Agent Skills frontmatter;
- a description that states what the skill does and when it activates;
- explicit “When to use” and “When not to use” guidance;
- an ordered workflow;
- guardrails;
- verification with observable exit criteria;
- links to evidence and detailed verification references.

Recommended metadata:

```yaml
metadata:
  generated-by: repo-reflex
  version: "0.1.0"
  maturity: draft
```

Change `maturity` to `stable` only after relevant checks pass and the behavior has been reviewed.

### `references/evidence.md`

Use this structure:

```markdown
# Evidence

## Verified lesson
<one sentence>

## Observable evidence
- <sanitized fact and source>

## Source paths
- `path/to/file`: <why it matters>

## Assumptions
- <explicit assumption or “None”>

## Excluded sensitive material
- <category and reason, never the value>
```

Do not include a reconstructed chain-of-thought.

### `references/verification.md`

Use this structure:

```markdown
# Verification

## Required checks

### <check name>
- Command: `<exact command>`
- Expected: <observable success criterion>
- Last result: passed | failed | not run
- Observed: <short sanitized evidence>

## Manual checks
- [ ] <reviewable behavior>

## Known limitations
- <limitation or “None known”>
```

### `assets/evals.json`

Use schema version 1:

```json
{
  "schema_version": 1,
  "skill": "skill-name",
  "positive_triggers": [],
  "negative_triggers": [],
  "regressions": []
}
```

At least one positive and one negative trigger are required for release. A reflex improvement should add a regression entry for the failure that caused the change.

## Versioning

Use semantic versioning in `metadata.version`:

- **patch:** correction, clarification, stronger guardrail, or added regression case with no new trigger class;
- **minor:** new supported trigger, workflow branch, tool, or verification path;
- **major:** incompatible change to intent, required inputs, or outcome.

## Description pattern

A high-quality description typically follows:

> `<Action and outcome>. Use when <specific triggers>. Also use when <closely related trigger>. Do not use for <important anti-trigger>.`

The description is discovery metadata, not marketing copy. Avoid generic phrases such as “helps with development” or “improves code quality.”

## Exit report

After creation or improvement, report:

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
