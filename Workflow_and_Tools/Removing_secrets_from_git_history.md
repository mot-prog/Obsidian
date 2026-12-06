---
tags:
  - git
  - security
  - secrets
  - privacy
created: 2026-12-06
---
# Removing secrets from git history before making a repo public

`.gitignore` only blocks **untracked** files — anything already committed stays in pushed history even while the repo is private. Submodules are separate repos: use the submodule's own `.gitignore`, then `git rm --cached <tracked offenders>` (files stay on disk).

## Two fixes for polluted history

1. Rewrite: `git filter-repo --path <dir> --invert-paths --path <other> --invert-paths && git push --force` (mechanics in [[Workflow_and_Tools/Git_repo_bloat_filter-repo_and_Gitea_GC]]).
2. Fresh start: squash the current clean tree into one new commit, abandon the old history — simplest and bulletproof.

Before rewriting, save the old history with `git bundle create …` and stash the bundle **inside `.git/`** (e.g. `.git/modules/<name>/pre-privacy-reset-backup.bundle`, 159 MB kept) so it can never itself be committed.

After `--force` push, GitHub can still serve old commits **by direct SHA** for a while (their GC clears it) — so still **rotate anything credential-like that was ever pushed**, even to a private repo.

Post-flip checklist: update the parent repo's submodule pointer and push it; set `git config user.email` to the GitHub noreply address before going public (commit author emails become public).

Audit categories that found the real leaks (values deliberately not recorded here): shell-history/notes with SSH access lines, wallet addresses, hardcoded DB credentials in PHP connection files, personal PII dirs, vim `.swp` swap files, screenshots. Clean-vs-noisy judgment needed for graded assessments and copyrighted course PDFs (school policy / DMCA). Credential rotation for a leaked school DB user was flagged still-required if not done.

> Source: DSH conversation "Edit README for Learning Content" (2026-10-25)
