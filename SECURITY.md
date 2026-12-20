# Repository security

This policy covers account credentials, repository access, and software supply-chain
security. The repository is public; treat committed content, workflow logs, and
published artifacts as public information.

## Keep credentials out of Git

Store real access tokens and passwords in an appropriate credential manager or
GitHub secret. Use the least privilege needed and avoid placing credentials in
source files, command-line arguments, URLs, logs, or artifacts.

The root `.gitignore` excludes common local credential files, private SSH key
filenames, credential directories, PKCS#12 bundles, and `.security-reports/`.
Files named `.env.example`, `.env.sample`, `.env.template`, and
`.envrc.example` remain eligible for commits. Put placeholders only in examples.

Ignore rules are a convenience, not an access control: they do not remove already
tracked files, purge history, prevent forced additions, or detect secrets saved
under other filenames. Public certificates and public SSH keys are not excluded
by blanket `*.pem` or `*.pub` patterns.

## Local secret-scanning hook

The root `.pre-commit-config.yaml` uses the upstream Gitleaks `gitleaks` hook
pinned to commit `83d9cd684c87d95d656c1458ef04895a7f1cbd8e` (v8.30.1).
Its upstream command scans the staged diff and redacts detected secret values.
The default Gitleaks rules apply; no repository-wide suppression list is added.

Install [pre-commit](https://pre-commit.com/#installation), then run this in each
clone to install the hook:

```sh
pre-commit install
```

Before committing, stage the intended files and run:

```sh
pre-commit run gitleaks
```

The configuration file alone does not install a hook. The first execution also
needs access to the upstream hook and its build dependencies. The hook does not
scan all repository history, and a successful result does not prove that no
credentials exist elsewhere.

GitHub web edits and API writes do not run local hooks. Repository secret
scanning and push protection are separate server settings; do not assume they
are enabled merely because this file exists. Keep security reports private and
redacted, and do not upload their raw contents as public workflow artifacts.

When updating the hook, verify the release against the upstream repository and
retain a full commit SHA. Review security-tool configuration changes carefully.

## Reporting a security problem

Do not post live credentials, unredacted logs, or exploitable security details in
a public issue, pull request, or discussion.

Use GitHub's **Report a vulnerability** option on the repository's Security tab
if private reporting is enabled. If that option is unavailable, use an existing
private contact channel with the repository owner to arrange disclosure.
This policy does not assert that private reporting is enabled.

For a suspected credential exposure, revoke or rotate the credential at its
provider first, then assess its scope and associated audit logs. Removing a file
or deleting a public comment is not sufficient to invalidate a credential.
Coordinate any history rewrite with the owner before disrupting other clones.

## Maintainer controls

Review the repository's Actions permissions, secret scanning, push protection,
Dependabot alerts/security updates, and protections for the default branch in
GitHub settings. Restrict force pushes and branch deletion, and require review
for changes to security-sensitive configuration where appropriate.

Use explicit minimum token permissions in workflows. Grant write permissions
only to jobs that require them. Avoid persisting checkout credentials when
later steps do not need authenticated Git operations. Prefer verified immutable
workflow dependencies; GitHub now documents workflow dependency lockfiles as
its strongest option, with full action commit SHAs as the fallback.

## References

- [Git ignore semantics](https://git-scm.com/docs/gitignore)
- [Gitleaks pinned hook definition](https://github.com/gitleaks/gitleaks/blob/83d9cd684c87d95d656c1458ef04895a7f1cbd8e/.pre-commit-hooks.yaml)
- [Pre-commit installation and configuration](https://pre-commit.com/)
- [GitHub secure-use reference](https://docs.github.com/en/actions/reference/security/secure-use)
- [Removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
