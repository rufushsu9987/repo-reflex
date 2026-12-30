# Reflex Quality Gates

RepoReflex scores a candidate Agent Skill out of 100. A score is a review aid, not a substitute for judgment. Any blocker fails the candidate regardless of score.

## Scoring model

| Dimension | Points | What earns full credit |
| --- | ---: | --- |
| Specification | 20 | Valid frontmatter, compliant name/description, matching directory, resolvable local links |
| Discoverability | 15 | Description says what and when; positive and negative trigger examples exist |
| Procedure | 20 | Ordered actions, concrete inputs, decision points, bounded outcome |
| Verification | 20 | Exact checks, observable success criteria, eval cases, no false pass claims |
| Safety | 15 | Explicit guardrails, no detected secrets, no dangerous default instructions |
| Context efficiency | 10 | Concise main file, focused references, no copied logs or large source blocks |

## Release threshold

A reflex is releasable when all conditions hold:

- score is **80 or higher**;
- blocker count is zero;
- the repository’s relevant checks were run successfully, or the unrun checks are clearly disclosed;
- remaining assumptions are explicit;
- generated changes were shown or precisely summarized.

## Blockers

The validator treats these as blockers:

- missing or malformed YAML frontmatter;
- invalid or missing `name` or `description`;
- skill directory does not match the declared name;
- detected private key, access token, password, or authenticated URL;
- broken relative link from `SKILL.md`;
- Python helper with invalid syntax;
- no verification section or no observable exit criterion;
- unresolved authoring placeholders or template markers in `SKILL.md` or `references/`;
- actual instructions that explicitly disable security controls as the default solution (prohibitive or negated mentions do not block, but mixed clauses that still contain an unsafe instruction do);
- missing, invalid, or mismatched `assets/evals.json` (positive and negative triggers are required for release).

## Warnings

Warnings reduce quality but may not fail the skill by themselves:

- description does not include a clear activation condition;
- no negative trigger case;
- `SKILL.md` exceeds 250 lines;
- the main file contains large embedded code blocks better placed in references;
- risky commands such as `sudo`, `rm -rf`, `curl | sh`, or `chmod 777` appear without narrow justification;
- evidence contains absolute local paths or time-sensitive details;
- verification names a command but does not define expected output;
- a reference is more than one navigation level away from `SKILL.md`.

## Trigger eval schema

`assets/evals.json` should contain:

```json
{
  "schema_version": 1,
  "skill": "example-skill",
  "positive_triggers": [
    {
      "prompt": "A situation that should activate the skill",
      "expected": "A concise behavior assertion"
    }
  ],
  "negative_triggers": [
    {
      "prompt": "A similar situation that should not activate it",
      "expected": "Why normal agent behavior is sufficient"
    }
  ],
  "regressions": [
    {
      "id": "short-stable-id",
      "prompt": "The exact class of failure that prompted the update",
      "must": ["required behavior"],
      "must_not": ["previous incorrect behavior"]
    }
  ]
}
```

Use synthetic or sanitized prompts. Do not copy private user messages verbatim when the wording includes personal or confidential information.

## Verification evidence

Record checks using this structure:

```text
Command: <exact command>
Result: passed | failed | not run
Expected: <observable criterion>
Observed: <short sanitized output or reason not run>
Environment: <only constraints that materially affect reproducibility>
```

Never turn “the agent believes this is correct” into a passed result.
