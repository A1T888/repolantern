# Check catalogue and scoring

RepoLantern has 20 built-in checks with a total weight of 100. Each included check earns either its full weight or zero. The normalised score is:

```text
100 × earned weight of included checks ÷ possible weight of included checks
```

Letter grades are A for 90–100, B for 80–89.9, C for 70–79.9, D for 60–69.9, and F below 60. Excluded checks reduce the possible weight, so an exclusion does not itself reduce the score.

| ID | Category | Weight | What is actually verified |
| --- | --- | ---: | --- |
| `readme` | Documentation | 10 | A root README contains at least 200 non-whitespace characters. |
| `readme-onboarding` | Documentation | 6 | README headings identify installation and usage guidance. |
| `license` | Documentation | 10 | A conventional root LICENSE or COPYING file is non-empty. |
| `contributing` | Community | 6 | CONTRIBUTING.md exists in the root, `.github`, or `docs`. |
| `code-of-conduct` | Community | 4 | CODE_OF_CONDUCT.md exists in a supported community-health location. |
| `issue-templates` | Community | 4 | Markdown or YAML issue templates exist under `.github/ISSUE_TEMPLATE`. |
| `pull-request-template` | Community | 3 | A conventional pull request template exists. |
| `security-policy` | Security | 8 | SECURITY.md exists in a supported community-health location. |
| `tests` | Engineering | 8 | Filenames match common Python, Go, Ruby, JavaScript, or JVM test conventions. |
| `continuous-integration` | Engineering | 8 | A GitHub Actions workflow contains a trigger and jobs. |
| `dependency-manifest` | Engineering | 4 | A recognised root dependency or build manifest exists. |
| `dependency-updates` | Security | 4 | Dependabot or Renovate configuration exists. |
| `gitignore` | Engineering | 3 | A root `.gitignore` exists. |
| `secret-scan` | Security | 8 | High-confidence private key, GitHub token, AWS access key, and Slack token patterns are absent from scanned text. |
| `changelog` | Releases | 3 | A conventional changelog is non-empty. |
| `release-automation` | Releases | 3 | A workflow contains release or publishing signals. |
| `editorconfig` | Engineering | 2 | A root `.editorconfig` exists. |
| `documentation` | Documentation | 2 | Markdown documents exist under `docs/`. |
| `development-setup` | Engineering | 2 | A Makefile, justfile, Taskfile, or devcontainer exists. |
| `roadmap` | Community | 2 | A ROADMAP.md is non-empty. |

## Rationale and further reading

The community-file checks align with GitHub's guidance on [community profiles for public repositories](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/about-community-profiles-for-public-repositories) and [default community health files](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file).

The security and release checks are deliberately lightweight complements to deeper tools. [OpenSSF Scorecard](https://scorecard.dev/) covers additional signals including branch protection, token permissions, pinned dependencies, signed releases, vulnerabilities, SAST, and maintenance activity. RepoLantern does not attempt to reproduce those remote or specialised analyses.

## Secret-scan boundaries

The built-in secret check:

- examines likely text files up to 1 MiB each;
- skips common dependency, build, cache, and version-control directories;
- skips symbolic links and files containing null bytes;
- reports file, line, and pattern type without copying the matched value;
- scans only the current working tree, not Git history;
- uses a small high-confidence pattern set to limit false positives.

A passing result is not a guarantee that a repository is secret-free. Use a dedicated secret scanner and credential rotation process for serious exposure assessment.

## Why all-or-nothing checks?

The model is easy to audit and reproduce. Partial credit would require subjective thresholds and create false precision. The trade-off is that a check can fail even when a repository has made partial progress. Read the evidence and recommendation rather than treating the aggregate score as a complete judgement.

## Repository-specific exclusions

A project may legitimately have no release automation or no conventional dependency manifest. Exclusions make the score adaptable, but they should be reviewed in pull requests like any other configuration change. The report always lists excluded identifiers.
