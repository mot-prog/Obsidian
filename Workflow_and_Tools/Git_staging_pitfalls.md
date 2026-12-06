---
tags:
  - git
  - gotchas
created: 2026-12-06
---
# Git staging pitfalls: pathspec commits & nested .git folders

## `git commit <paths>` fails on newly-staged files

`git commit <paths> -m …` (pathspec commit) only works on **tracked** paths — it fails when the files were just `git add`ed from untracked. Fix: commit the staged set in logical groups (`git add <group> && git commit`) instead of pathspec commits.

## `git add .` dies on a directory with its own `.git`

```
error: 'X/.history/' does not have a commit checked out
fatal: adding files failed
```

Root cause: a subdirectory containing its **own nested `.git`** — e.g. the VSCode Local History extension's `.history/` folders; git refuses to index it. Fix: add `.history/` to `.gitignore` (the folders stay on disk).

> Source: DSH conversation "Windowing Exercise Markdown Update" (2026-11-20) + "Translate school repo to English" (2026-11-28)
