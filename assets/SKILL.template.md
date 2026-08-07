---
name: {{NAME}}
description: {{DESCRIPTION}}
license: MIT
compatibility: Requires repository file access. Document any additional runtime or tool requirements here.
metadata:
  generated-by: repo-reflex
  version: "0.1.0"
  maturity: draft
---

# {{TITLE}}

{{ONE_SENTENCE_OUTCOME}}

## When to use

- {{POSITIVE_TRIGGER_1}}
- {{POSITIVE_TRIGGER_2}}

## When not to use

- {{NEGATIVE_TRIGGER_1}}
- {{NEGATIVE_TRIGGER_2}}

## Inputs

- {{INPUT_1}}

## Guardrails

- Never expose credentials, personal data, or private-key material.
- {{DOMAIN_GUARDRAIL}}

## Workflow

1. {{STEP_1}}
2. {{STEP_2}}
3. {{STEP_3}}

## Verification

Run or inspect:

```bash
{{VERIFICATION_COMMAND}}
```

Success requires {{OBSERVABLE_EXIT_CRITERION}}.

See [references/evidence.md](references/evidence.md) and [references/verification.md](references/verification.md).
