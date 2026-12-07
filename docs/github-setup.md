# Publishing and GitHub setup

The local audit cannot inspect account-level or repository settings. Complete this short checklist when publishing.

## 1. Create and push the repository

The source ZIP intentionally excludes `.git` metadata so your first public commit uses your own identity. Extract it, enter the project directory, and configure Git. Copy your GitHub noreply address from **Settings → Emails** if you do not want to expose a personal email address.

```bash
cd repolantern
git init -b main
git config user.name "YOUR_GITHUB_USERNAME"
git config user.email "YOUR_GITHUB_NOREPLY_EMAIL"
git add .
git commit -m "Initial release"
```

Review the staged files before committing if you have added any local content.

### Option A: GitHub CLI

```bash
gh auth login
gh repo create repolantern --public --source . --remote origin --push
```

### Option B: GitHub web interface

Create a **public** repository named `repolantern` at <https://github.com/new>. Do not initialise it with a README, license, or `.gitignore`, because those files already exist locally. Then run:

```bash
git remote add origin "https://github.com/YOUR_GITHUB_USERNAME/repolantern.git"
git push -u origin main
```

After publishing, add the real repository, issue, and documentation URLs under `[project.urls]` in `pyproject.toml` and commit that metadata update.

## 2. Set discoverability metadata

```bash
gh repo edit --description "Explainable, local-first GitHub repository readiness checks" \
  --add-topic python,cli,github,open-source,developer-experience,static-analysis
```

Add the HTML self-assessment or project documentation as the website only if you choose to publish it through GitHub Pages.

## 3. Review repository settings

- Protect the default branch and require pull request reviews appropriate to the maintainer team.
- Require the CI status checks after their first successful run.
- Enable private vulnerability reporting and Dependabot alerts.
- Enable GitHub Discussions only if maintainers will actively support it.
- Restrict workflow token permissions and review third-party actions before adding them.
- Configure GitHub Pages only if a published documentation site is needed.

## 4. Verify the public experience

Open the repository in a private browser window and check:

- the README renders correctly and quickstart commands work from a clean clone;
- issue forms and the pull request template appear as expected;
- the community profile recognises the health files;
- CI and release workflows have the intended permissions;
- no owner-specific placeholders, private URLs, or personal information remain.

## 5. Create the first release

After choosing a tag and reviewing the changelog:

```bash
git tag -a v0.1.0 -m "RepoLantern v0.1.0"
git push origin v0.1.0
gh release create v0.1.0 --generate-notes
```

The release workflow attaches source and wheel distributions when a GitHub release is published. Package publication to an index is intentionally not automatic.
