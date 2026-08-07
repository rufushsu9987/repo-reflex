# Evidence

## Verified lesson

When Terraform automation needs cloud authentication, discover and reuse the repository’s short-lived workload identity path instead of introducing a static key.

## Observable evidence

- Synthetic example: a proposed service-account key variable was removed before commit.
- The CI workflow already supported an OIDC identity token and an existing federation module scoped trust to the repository and environment.
- Terraform formatting, initialization without a backend, validation, policy checks, and a non-destructive plan completed in the example fixture.

## Source paths

- `infra/identity/`: reusable synthetic identity federation module.
- `.github/workflows/terraform.yml`: CI identity-token permission and plan workflow.
- `infra/environments/example/providers.tf`: provider configuration consuming the federated identity.
- `policy/terraform/`: synthetic least-privilege and secret-scanning rules.

## Assumptions

- This is a public synthetic example and does not describe a real organization’s account structure.
- Provider-specific claim names and trust syntax must be verified against the target provider version and organization policy.

## Excluded sensitive material

- OIDC subject tokens, cloud identifiers not needed for the pattern, and all credential values.
