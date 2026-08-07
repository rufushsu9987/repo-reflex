---
name: terraform-workload-identity
description: Implement or repair Terraform provider authentication using the repository's workload identity or OIDC federation modules instead of long-lived static keys. Use when CI, deployment, or cloud-provider authentication is being added or fixed. Do not use for isolated local examples with no cloud access.
license: MIT
compatibility: Requires Terraform and a cloud environment that supports workload identity or OIDC federation. Provider-specific verification remains repository-defined.
metadata:
  generated-by: repo-reflex
  version: "0.1.0"
  maturity: stable
---

# Terraform Workload Identity

Reuse the repository’s identity federation architecture and prevent long-lived cloud credentials from entering Terraform code, state configuration, or CI settings.

## When to use

- Terraform in CI or deployment needs to authenticate to a supported cloud provider.
- A previous solution attempted to add a static access key, service-account key file, or long-lived secret.
- Existing workload identity, OIDC, role-assumption, or federation modules may already exist in the repository.
- The user asks to migrate Terraform automation away from static credentials.

## When not to use

- The task is an isolated local Terraform example that does not access a cloud API.
- The target service does not support an appropriate short-lived identity flow and no approved alternative is documented.
- Authentication architecture is owned outside the repository and cannot be verified.
- The request is only to rotate an incident credential; follow the incident process instead.

## Inputs

- Terraform provider and backend configuration;
- existing identity, OIDC, role, or service-account modules;
- CI workflow identity-token permissions and trust conditions;
- organization policy and the exact validation or plan commands;
- target cloud account, project, subscription, role, and environment constraints without credential values.

## Guardrails

- Never write long-lived access keys, client secrets, service-account private keys, or authenticated URLs into code, variables, examples, state, logs, or generated evidence.
- Do not grant wildcard roles when a narrower permission set supports the verified workflow.
- Do not disable authentication, authorization, TLS validation, policy checks, or tests to make the plan succeed.
- Do not preserve secrets, credentials, private keys, personal data, or chain-of-thought in the reflex.
- Keep trust conditions scoped to the intended repository, branch, environment, and audience when the provider supports them.

## Workflow

1. Identify the provider, backend, runtime environment, and exact operation that requires authentication. If cloud access is not required, stop and do not activate this reflex.
2. Search the repository for existing workload identity, OIDC federation, role-assumption, managed identity, or short-lived credential modules. Prefer reuse when their trust boundary matches the task.
3. Inspect the CI platform’s identity-token capability and current permissions. When an OIDC token is available, use it only with a narrowly scoped trust policy.
4. Map the minimum Terraform operations to the minimum cloud permissions. If the required permission set is unclear, document the gap instead of granting broad access.
5. Configure provider authentication through the approved short-lived identity mechanism. Do not place credential values in Terraform variables or backend arguments.
6. Ensure remote-state access follows the same approved identity pattern or a separately documented least-privilege mechanism.
7. Run formatting, initialization without leaking credentials, validation, policy checks, and a plan in the intended environment. If a plan cannot run, clearly separate static validation from unverified runtime behavior.
8. Inspect the diff and generated plan for secret material, unexpected IAM expansion, destructive resources, and trust-policy widening.
9. Report the identity path, trust scope, checks actually run, and any environment assumptions without exposing subject tokens or credentials.

## Verification

Use the repository’s approved commands, typically:

```bash
terraform fmt -check -recursive
terraform init -backend=false
terraform validate
terraform plan -detailed-exitcode
```

Success requires valid Terraform configuration, an approved short-lived authentication path, no detected static credential material, no unjustified permission expansion, and an observed plan result when the environment permits it.

See [references/evidence.md](references/evidence.md) and [references/verification.md](references/verification.md).
