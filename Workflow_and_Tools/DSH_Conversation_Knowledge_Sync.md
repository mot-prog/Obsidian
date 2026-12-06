---
tags:
  - dsh
  - obsidian
  - automation
  - workflow
created: 2026-12-06
---
# DSH conversation → Obsidian knowledge-sync pipeline

Weekly recurring job (DSH schedule `schedule-cf7fc6b2-010c-4f52-9b9f-b60493ecd424`, Sundays ~09:00 Europe/Paris, fresh session in the vault): digest every DSH conversation, extract precious knowledge into notes, commit locally.

## Pieces

- **Session storage**: `~/.dsh/sessions/<cwd-slug>/session-<uuid>/session.v4.jsonl.zstd` (user/assistant text records + `session/title` record) — see [[AI/Dsh_Session_Log_Forensics]].
- **Helper (versioned in the vault)**: `Scripts/dsh_digest.py list [--json]` enumerates all sessions (id, mtime, cwd, title, message counts); `dsh_digest.py digest <id-prefix> [--out FILE] [--max-chars N]` emits a clean USER/ASSISTANT transcript.
- **Scan state**: `.dsh/conversation-scan/state.json` (gitignored): `{"processed": {id: mtime}, "backlog_remaining": N, "last_run": "<ISO>"}`.
- Per run: enumerate → diff against state → digest up to **20 unprocessed sessions, oldest mtime first** (backlog self-heals week to week) → extract knowledge → `rg` the vault to skip already-covered items → one topic note per missing nugget (never under `Polytech/`, never secrets/PII) → local commit `DSH knowledge sync <date>`.

## Hard constraint: zero network git

The SSH key is PIN-protected, so **nothing unattended can touch the network — pull stalls too, not just push**. The scheduled task therefore does no git network ops at all; its report ends with a handoff: run `bash /home/mot-prog/scripts/sync.sh` interactively and enter the PIN.

`sync.sh` (also salvaged at [[Scripts/sync.sh]]): plain run = manual pull+commit+push, and it fixes submodule detached-HEAD (checks out `main` before pull); `--auto` / `SYNC_AUTO=1` = commits with default messages and **refuses to push** (guard mode).

> Source: DSH conversation "Weekly Obsidian Conversation Sync Automation" (2026-10-25)
