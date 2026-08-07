## Why this change?

Describe the recurring failure, user need, or maintenance problem. Explain why this is the smallest durable fix.

## Observable evidence

Provide a public reproduction or synthetic fixture. Do not include credentials, private endpoints, customer data, or proprietary source.

## Verification

- [ ] `python -m unittest discover -s tests -v`
- [ ] `python scripts/validate_reflex.py . --strict`
- [ ] Both example skills pass strict validation
- [ ] `python scripts/package_skill.py --source . --output dist/repo-reflex.skill`
- [ ] No secret or private data is present
- [ ] User-facing documentation and `CHANGELOG.md` are updated when needed

## Trigger behavior (for skill changes)

- Positive trigger:
- Similar negative trigger:
- Regression case:

## Risks and limitations

Describe security, privacy, compatibility, context-size, or false-activation risks.
