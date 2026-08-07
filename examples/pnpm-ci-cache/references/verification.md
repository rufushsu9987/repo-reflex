# Verification

## Required checks

### Workflow syntax

- Command: `actionlint`
- Expected: exit code 0 with no workflow syntax or expression errors.
- Last result: passed in the synthetic example fixture.
- Observed: no findings.

### Reproducible install

- Command: `pnpm install --frozen-lockfile`
- Expected: exit code 0 without modifying `pnpm-lock.yaml`.
- Last result: passed in the synthetic example fixture.
- Observed: the lockfile remained unchanged.

### Project checks

- Command: `pnpm test`
- Expected: repository test suite exits 0.
- Last result: passed in the synthetic example fixture.
- Observed: all fixture tests passed.

## Manual checks

- [x] Cache path targets the pnpm store rather than `node_modules`.
- [x] Exact cache key includes the lockfile hash.
- [x] Workflow permissions were not broadened.

## Known limitations

- Hosted-runner cache behavior and action interfaces can evolve; verify against the target repository’s pinned action versions.
- Monorepositories with multiple lockfiles need a policy-specific key strategy.
