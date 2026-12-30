# Safe Evidence Capture

RepoReflex preserves procedural knowledge, not raw session data. Treat every diff, log, configuration file, command, and pasted message as potentially sensitive.

## Data minimization

Capture the smallest amount of evidence that proves the procedure:

- keep file paths, but copy only the relevant lines;
- keep error categories, but remove customer payloads and identifiers;
- keep command names and flags, but remove secrets and private endpoints;
- keep the successful verification result, but not full build or production logs;
- summarize the user correction unless exact wording is necessary and non-sensitive.

Do not preserve:

- full conversation exports;
- hidden reasoning or chain-of-thought;
- `.env` contents;
- cloud credentials, API keys, session cookies, or bearer tokens;
- SSH, PGP, TLS, or signing private keys;
- production database rows or customer data;
- local home-directory paths that identify a person when the path is unnecessary;
- proprietary source copied into a general-purpose public skill.

## Files skipped by default

The evidence collector skips common sensitive paths and names, including:

- `.env`, `.env.*`, `.npmrc`, `.pypirc`, `.netrc`;
- `credentials`, `secrets`, `id_rsa`, `id_ed25519`;
- files ending in `.pem`, `.key`, `.p12`, `.pfx`, or `.jks`;
- `.ssh/`, `.aws/`, `.gnupg/`, and secret-manager export directories.

A skipped file should be referenced only by role, for example “the runtime credential source,” not copied.

## Redaction categories

The deterministic redactor recognizes common forms of:

- PEM private-key blocks, including unclosed blocks that lack an `END` marker;
- GitHub, GitLab, Slack, AWS access and secret keys (including bare 40-character AWS secrets near an access key ID or with a high-entropy random-looking base64 or alphanumeric shape), Google, and generic bearer tokens;
- JSON Web Tokens and JSON fields such as `"password"` or `"access_token"`;
- Basic authorization headers, `Cookie`/`Set-Cookie` headers, and query-string tokens such as `access_token=`;
- authenticated URLs;
- assignments whose names contain `token`, `secret`, `password`, `passwd`, `api_key`, or similar terms (standalone shell `PWD`/`pwd`/`OLDPWD` assignments are preserved only when the value looks like a filesystem path such as `/home/...`, `~/...`, `./...`, `../...`, a Windows drive path, or a UNC path);
- common connection strings with embedded credentials, including semicolon-delimited password fields.

No pattern set is complete. Review all generated files before committing or publishing.

## Security-weakening lessons

Never crystallize these as normal reusable guidance:

- disabling TLS certificate verification;
- bypassing authentication or authorization;
- committing static credentials;
- suppressing a scanner without a documented, narrow false-positive exception;
- skipping tests to make CI green;
- widening cloud IAM permissions without a least-privilege justification;
- disabling input validation or output encoding;
- running untrusted scripts from the network;
- using destructive commands without scope, backup, and explicit user intent.

When the final working solution temporarily used one of these techniques for diagnosis, preserve the safe diagnostic insight but not the unsafe workaround.

## Public vs. repository-local skills

Before publishing a generated reflex publicly:

1. replace organization and product identifiers with generic terms where possible;
2. remove private URLs, repository names, issue IDs, and internal architecture details;
3. confirm licensing for any copied snippets;
4. rerun secret scanning on the complete package;
5. ensure examples use synthetic values;
6. state any provider or version assumptions.

Repository-local skills may retain necessary internal paths and conventions, but they should still contain no secrets or personal data.

## Incident response

If sensitive data is written:

1. stop and do not commit or publish;
2. remove the data from generated files and temporary evidence packets;
3. rotate the exposed credential when exposure is possible;
4. inspect Git staging and history, not only the working tree;
5. follow the repository’s incident process;
6. add a sanitized regression case so the capture path does not repeat the mistake.
