---
tags:
  - github-actions
  - ci
  - gotchas
created: 2026-12-06
---
# GitHub Actions pitfalls (from the APK release pipeline)

- "Node.js 20 actions are deprecated" from `actions/checkout@v4` / `setup-java@v4` is a **warning, not an error** — don't chase it as the CI failure cause.
- Real failure in that session: a host-side test harness hardcoded `DSH_HOME=/home/mot-prog/.dsh/build/test-home`; the `ubuntu-latest` runner cannot create another user's home → `mkdir EACCES` → tests exit 1. Lesson: test temp homes must use `os.tmpdir()`, never hardcoded absolute paths.
- Release flow: push a `v*` tag → `softprops/action-gh-release@v2` uploads the artifact + sha256 in the body. Status badge: `https://img.shields.io/github/actions/build-status/<owner>/<repo>/<workflow>.yml?label=…`.
- Shebang gotcha: `#!/usr/bin/env bash -euo pipefail` is invalid on Linux (`env` can't pass multi-word args to the interpreter) → "Bad substitution"/exec errors. Put `set -euo pipefail` **inside** the script.

> Source: DSH conversation "Android Agent Permission Approval App" (2026-10-26)
