---
tags:
  - dsh
  - dsh-pet
  - notifications
  - troubleshooting
created: 2026-12-06
---
# dsh-pet: notifications, override layer, Electron lifecycle

## "Notifications stopped working" — root cause

`dsh-pet` is the **only component that sends OS notifications** in DSH. Disabling the pet in the UI removes its bundle from `~/.dsh/profiles/web/package.json` → code never loads → zero notifications (the `notificationsEnabled` toggle is irrelevant then). Tell: `GET /dsh-pet-7340/config` and `/state` return **404 when not loaded**, 200 when loaded. A freshly enabled client plugin loads only on page load → refresh the browser tab. On Firefox/Zen also check the site permission at the GUI URL (lock icon → Notifications → Allow; verify with `Notification.permission` in DevTools).

Second cause, subtler: upstream added a focus gate `if (isPageActive()) return;` in the installed client — notifications are silently dropped while the DSH tab is visible & focused. Local fixes live inside `~/.dsh/profiles/web/node_modules/dsh-pet/lib/client.js`, so **any package update wipes them**. Regression check: `grep notifySuppressed` in that file — 0 occurrences = patch gone. Re-run after every update:

```bash
node ~/.dsh/notify-fix/patch-dsh-pet-notify.mjs   # 4 edits incl. Firefox/Zen permission-retry-on-first-gesture
node ~/.dsh/notify-fix/patch-dsh-pet-voice.mjs    # embeds 6 Mandarin TTS clips, marker __dshPetVoice
```

The README at `~/.dsh/notify-fix/README.md` documents exactly this wipe-on-update caveat — keep it. Lesson generalizes: **patched files inside `node_modules` are destroyed by package updates**; keep idempotent patch scripts + grep markers. (`@deepseek-ai/dsh-hmr` pushes rebuilt plugin frames within ~500 ms after `npm run build`, but the tab still needs one refresh.)

Hide the pet but keep notifications: `"display": "none"` in `~/.dsh/dsh-pet/main-config.jsonc` — sprite gone (page + desktop), notification wiring registers independently.

## Override layer (no edits to the installed package)

`~/.dsh/dsh-pet/` is the optional user override dir; canonical assets live at `~/.dsh/profiles/web/node_modules/dsh-pet/assets/`. Mapping: `main-config.jsonc`→same name; `pet/<stem>-config.json`→`pet-config.json`; `pet/<stem>-animation/*.webm`→`pet-animation/*.webm`; `pet/<stem>-memes/*.png`→`pet-memes/*.png`; `pet/<stem>-meme-captions.json`→`pet-meme-captions.json`; `layout/*.jsonc`→`layout/*.jsonc`. Adding a species = new files under `~/.dsh/dsh-pet/`, zero edits to the plugin. Live check: `GET http://127.0.0.1:3080/dsh-pet-7340/config`.

Murmur/narration language: `main-config.jsonc` fields `workStatusTexts` (6 tiers: thinking/working/result/waiting/success/error) and `whisperPrompt` — end it with an explicit `Always speak in English.` or it defaults to Chinese. todo-driven narration = the agent's `in_progress` todo text, hard-clipped at 40 chars.

## Electron lifecycle

DSH runs `dsh-electron` as a separate helper daemon. Kill DSH and it survives **orphaned** (nothing respawns it, no autostart). While DSH runs and the pet display gate is closed, the HelperProcess supervisor auto-respawns with backoff; circuit breaker `DSH_PET_RESTART_MAX_FAILURES = 12`, after which `~/.dsh/electron/dsh-electron` is deleted. Clean kill switch: `"display": "web"` in `~/.dsh/dsh-pet/main-config.jsonc` + `POST /dsh-pet-7340/reload` → pet window closes, standalone Electron stays up (no respawn loop).

Gotcha: never `mv`/delete `~/.dsh/dsh-pet/` while the pet plugin is mounted — the plugin itself unmounts ("Plugin not found: pet"). Re-mount: `plugin_manager set_bundle dsh-pet enabled=true` (no restart, nothing to do with `~/.dsh/electron`).

> Source: DSH conversation "I can't receivre notifications anymore" (2026-10-26) + "turn the deepseek pet plugin" (2026-10-10)
