---
tags:
  - backup
  - dedup
  - workflow
  - google
created: 2026-12-06
---
# Google Takeout monthly import: layout + dedup recipe

Recurring import of Gemini/Google backups (script lives outside the vault at `gemini_backup/scripts/import_takeout.py`).

## Layout

- `context/` — memory, gems, conversation logs (read `context/gemini_memory.md` first)
- `files/` — unique files + `.hash_index.json` (the dedup index)
- `scripts/` — importer + `last_import.log`

Monthly: drop the `takeout-*.zip` and `python3 scripts/import_takeout.py takeout-*.zip` — skips anything already in the hash index, refreshes context, routes conversations, logs skips.

## Dedup method

CRC **dry-run first** to size the duplicates, md5 verification during import, delete originals only after every unique byte is verified in `files/`. Result on the first run: 1 497 unique / 131 dupes skipped, ~112 MB reclaimed.

## Takeout quirks

- Uploaded files carry a `-<16 hex>` suffix and `(1)` collision markers → strip on import.
- 318 genuine same-name/different-content files → keep both by appending an 8-char md5 suffix instead of overwriting.
- `archive_browser.html` is delete-safe navigation junk.
- Keep nested zip/tar archives **packed** — don't recursively unpack (preserves upload fidelity).

> Source: DSH conversation "Organize Gemini Backup Workspace" (2026-11-22)
