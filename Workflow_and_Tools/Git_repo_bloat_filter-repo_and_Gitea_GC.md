---
tags:
  - git
  - repo-size
  - filter-repo
  - gitea
created: 2026-12-06
---
# Git repo bloat: git-filter-repo surgery + why Gitea stays fat

## Diagnosing

Working tree 44 MB but `.git/objects` 417 MB → the bloat is entirely **history**: git stores every blob ever committed, even after later deletion. Culprits here: STM32CubeF4 SDK (~800 MB raw, ~300 MB packed, 21 149 files incl. 9 .chm manuals), FPGA datasheet PDFs (~119 MB), a Cortex-M3/M4 PDF book (110 MB).

Find **every** copy before pruning — a missed path = still fat:

```bash
git ls-tree -r --name-only HEAD | grep -iE 'cubef4|cubefw'
```

## Surgery

```bash
# safety net FIRST
git bundle create backup-before-filter.bundle --all

# git-filter-repo is NOT a git built-in (needs python3):
yay -S git-filter-repo   # or pipx install git-filter-repo

git filter-repo --invert-paths \
  --path-glob '*/stm32cubef4-v1-28-3/*' \
  --path-glob '*/STM32Cube_FW_F4_V1-28-3/*' \
  --path '03-Code/Carte_mere/NucleoF410/commandes/stm32cubef4-v1-28-3'

git remote add origin <same URL>     # filter-repo strips the remote!
git push -u origin main --force
```

Collaborators MUST `git fetch && git reset --hard origin/main` (or re-clone) — an old clone will **resurrect the deleted history** on their next push. Prevent recurrence: `.gitignore` with `stm32cubef4*/` and `STM32Cube_FW_*/`.

## Why Gitea still shows the old size after force-push

1. force-push removes *references*, not data — unreachable objects stay on disk until GC (default `gc.pruneExpire = 2 weeks`);
2. the UI size is a DB cache recomputed by a periodic "repository statistics update" cron.

Server-side shrink: Web UI **Site Administration → Operations → "Garbage Collect Repositories" → Run**, then "Update Repo Size"; or on the server, inside the bare repo dir:

```bash
git reflog expire --expire=now --all
git gc --prune=now
```

Self-service without admin rights: delete the repo (Settings → Advanced → Delete Repository — deletion actually frees disk), recreate **empty** (⚠️ do NOT tick "initialize with README"), then `git push -u origin main`.

Force-push basics: [[Workflow_and_Tools/Forcer_un_push_sur_git_et_en_locale]] · history rewrite for secrets: [[Workflow_and_Tools/Removing_secrets_from_git_history]]

> Source: DSH conversation "Large Git Folder Size Inquiry" (2026-10-20)
