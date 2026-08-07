# Evidence

## Verified lesson

When GitHub Actions runs pnpm, cache the pnpm store with a lockfile-bound key and perform a frozen install; do not cache `node_modules`.

## Observable evidence

- Synthetic example: a workflow that restored `node_modules` passed on one branch but failed after a lockfile update because stale package links survived the cache restore.
- Replacing the cache target with the pnpm store and running `pnpm install --frozen-lockfile` recreated the dependency graph from the committed lockfile.
- The workflow syntax check and project test command completed successfully in the example fixture.

## Source paths

- `pnpm-lock.yaml`: authoritative dependency graph and cache-key input.
- `package.json`: package-manager version and project scripts.
- `.github/workflows/ci.yml`: installation and cache behavior.

## Assumptions

- This is a public synthetic example, not evidence copied from a private repository.
- Action major versions and Node versions should follow the target repository’s current support policy.

## Excluded sensitive material

- Workflow secret values and private registry credentials are never required for the reflex.
