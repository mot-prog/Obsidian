---
tags:
  - dsh
  - forensics
  - jsonl
created: 2026-12-06
---
# DSH session logs: format, media extraction, crash recovery

## Format

`~/.dsh/sessions/--<cwd-slug>--/session-<session-id>/session.v4.jsonl.zstd` — zstd-compressed, one JSON event per line. Each request carries `role`, `content`, `usage`, and the `contextWindow` / `maxTokens` actually in effect — enough to reconstruct budget math after a crash (see [[AI/Dsh_Context_Window_Budget]]).

## Images are content items, not attachments

Media blocks live inline in the message content: `{type:"media", data:<base64>, mime:"image/png"}`. Extract with `jq` + `base64 -d`.

## Crash recovery handoff

To continue a dead session: start a new session **in the same workspace** and open with "read `audit/*.md` + `memory/*-*.md` first, don't redo the work". DSH writes those artifacts as it goes; a continuation can rebuild full understanding from on-disk artifacts with only the last 20 turns of context.

> Source: DSH conversation "PCB Context Crash Diagnostic" (2026-10-21)
