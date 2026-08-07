# Verification

## Required checks

### Formatting

- Command: `terraform fmt -check -recursive`
- Expected: exit code 0 with no formatting diff.
- Last result: passed in the synthetic example fixture.
- Observed: no files required formatting.

### Static validation

- Command: `terraform init -backend=false && terraform validate`
- Expected: initialization and validation exit 0 without static credentials.
- Last result: passed in the synthetic example fixture.
- Observed: provider and module configuration validated.

### Plan

- Command: `terraform plan -detailed-exitcode`
- Expected: exit code 0 for no changes or 2 for an expected reviewed change; exit code 1 is failure.
- Last result: passed in the synthetic example fixture.
- Observed: expected non-destructive change with detailed exit code 2.

## Manual checks

- [x] No static credential variable, key file, or authenticated URL was introduced.
- [x] Trust conditions were scoped to the synthetic repository and environment.
- [x] IAM permissions matched the required Terraform operations.
- [x] The plan contained no unreviewed destructive action.

## Known limitations

- Exact workload identity terminology and claim syntax differ across AWS, Google Cloud, Azure, and other providers.
- Some remote-state backends require a separately validated identity path.
