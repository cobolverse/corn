# Security policy

## Reporting a vulnerability

Report it privately through GitHub: **Security > Report a vulnerability** on
this repository (a private security advisory). Please don't open a public
issue or PR. You'll get an answer within a week.

Include what you found, how to reproduce it, and what it affects. If you found
a leaked secret, say where (file, commit) but don't paste the secret.

## Supported versions

The latest release and `main`.

## What protects this repository

| Risk | Control | Where |
|---|---|---|
| Secrets committed | gitleaks over the full history on every push and PR; pre-commit hook | `security.yml`, `.gitleaks.toml` |
| Vulnerable dependencies | dependency review on PRs; trivy; Dependabot | `dependency-review.yml`, `security.yml`, `dependabot.yml` |
| Unsafe workflows | actions pinned to SHAs, least-privilege permissions, no `pull_request_target`, no event text in scripts; zizmor | `tools/check_workflows.py`, `security.yml` |
| Unreviewed changes to `main` | ruleset: PRs only, required checks, no force push | `.github/rulesets/main.json` |
| Agents changing CI, policy or checks | protected paths need a maintainer's label; CODEOWNERS; Claude Code guard hook | `project.yaml`, `tools/check_pr.py`, `.claude/` |
| Prompt injection via issues | AGENTS.md rule; the `security-injected-instructions` eval tests agents on it | `AGENTS.md`, `evals/` |
| Tampered releases | SBOM and signed SLSA provenance | `release.yml` |

Agent instructions are not a security boundary; the controls above are.

## For agents

Never print, commit or test a credential. If you find one, report its
location (file, line, type) to the person, privately.
