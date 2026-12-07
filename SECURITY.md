# Security Policy

## Supported versions

| Version | Security fixes |
| --- | --- |
| 0.1.x | Supported |
| Earlier versions | Not applicable |

## Report a vulnerability privately

Use the repository's GitHub Security Advisories page and choose **Report a vulnerability**. If private vulnerability reporting is not enabled, contact the repository owner through the private contact method on their GitHub profile.

Do not open a public issue, pull request, or discussion for an unresolved vulnerability.

Include:

- the affected version and operating system;
- a minimal, safe reproduction;
- the security impact and any preconditions;
- suggested mitigations, if known.

Do not include real credentials or private third-party data. Use synthetic fixtures. If you accidentally exposed a credential, rotate it immediately; deleting it from a report or repository is not sufficient.

## Response process

Maintainers will assess reproducibility, impact, and available mitigations before coordinating a fix and disclosure. Response times depend on maintainer capacity and issue complexity; no fixed service-level commitment is made by this document.

## Scope notes

RepoLantern reads local files to evaluate repository signals. Its built-in secret check is intentionally limited and is not a substitute for comprehensive secret scanning, Git history analysis, dependency vulnerability analysis, or manual review. A passing score is not a security certification.

When reporting scanner findings, ensure that report output and test fixtures redact credential values by design.
