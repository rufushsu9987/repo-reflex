---
name: pnpm-ci-cache
description: Configure and review pnpm dependency caching in GitHub Actions without caching node_modules. Use when creating or fixing CI workflows for a repository that uses pnpm and a lockfile. Do not use for npm, Yarn, Bun, or runtime build-output caching.
license: MIT
compatibility: Requires a repository using pnpm and GitHub Actions. Verification may use actionlint when available.
metadata:
  generated-by: repo-reflex
  version: "0.1.0"
  maturity: stable
---

# pnpm CI Cache

Configure GitHub Actions to cache pnpm’s content-addressable store while preserving lockfile correctness and reproducible installs.

## When to use

- The repository contains `pnpm-lock.yaml` and a GitHub Actions workflow installs JavaScript dependencies.
- A CI failure, slow install, or stale cache was traced to caching `node_modules` or using an incomplete cache key.
- The user asks to review or repair pnpm cache behavior in GitHub Actions.

## When not to use

- The repository uses npm, Yarn, or Bun instead of pnpm.
- The task concerns framework build output such as `.next/cache` rather than dependency installation.
- The workflow is not GitHub Actions.
- The package manager cannot be verified from repository files.

## Inputs

- `package.json` and `pnpm-lock.yaml`;
- the relevant `.github/workflows/*.yml` files;
- the pinned pnpm version or Corepack configuration;
- the Node.js setup step and the failing or successful CI evidence.

## Guardrails

- Never cache or restore `node_modules` as the pnpm dependency cache.
- Never omit `--frozen-lockfile` in CI unless the repository explicitly documents another policy.
- Do not print secrets, credentials, private keys, personal data, or chain-of-thought while inspecting workflow logs.
- Preserve least-privilege workflow permissions and existing supply-chain controls.

## Workflow

1. Confirm the repository uses pnpm by locating `pnpm-lock.yaml` and the package-manager declaration. If the evidence points to another manager, stop and do not apply this reflex.
2. Determine how pnpm is installed. Prefer the repository’s existing Corepack or pinned setup action rather than introducing a second installation path.
3. Inspect `actions/setup-node` configuration. When its native pnpm cache is already enabled with the correct dependency cache path, prefer that single mechanism.
4. If a manual cache step is required, resolve the pnpm store path with `pnpm store path --silent`; cache that store, not `node_modules`.
5. Build the cache key from operating system, architecture when relevant, Node major version when relevant, pnpm major version, and the hash of every workspace lockfile. If multiple lockfiles are unsupported by policy, fail clearly rather than using an incomplete key.
6. Use a restore-key prefix only for compatible cache contents. Do not allow a broad restore key to bypass the exact lockfile key indefinitely.
7. Install with the repository’s CI command, normally `pnpm install --frozen-lockfile`. If install scripts are restricted, preserve that policy.
8. Validate workflow syntax and run the repository’s relevant checks. Report which commands ran and whether cache behavior was observed or only statically reviewed.

## Verification

Run the checks available in the repository:

```bash
actionlint
pnpm install --frozen-lockfile
pnpm test
```

Success requires valid workflow syntax, a reproducible lockfile install, passing relevant tests, and no cache path that targets `node_modules`.

See [references/evidence.md](references/evidence.md) and [references/verification.md](references/verification.md).
