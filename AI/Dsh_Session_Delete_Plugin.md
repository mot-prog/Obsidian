---
tags:
  - dsh
  - plugins
  - cordis
created: 2026-12-06
---
# dsh-session-delete: composing a missing RPC in a plugin

DSH has **no built-in session-delete RPC**. The plugin composes one:

`archiveSession(stopActivity)` → `detachSession` from every workspace → unarchive/unpin → delete `~/.dsh/sessions/*/session-<id>/` + the `session_projcache` entry → emit `api-session/removed` so open browsers drop the row live. Running sessions are stopped first via the same `workspace/session-stop` providers the Archive dialog uses. Deletion is **irreversible** (no trash).

- Install: `~/.dsh/bundles/dsh-session-delete/` (`package.json` + `lib/index.js` host + `lib/client.js`) + `link:` dep + patch insert row — see [[AI/Dsh_Bundle_Plugin_Gotchas]] for the pattern and hot-verify trick (`POST /dsh-session-delete/delete {"sessionId":"nonexistent-test-id-12345"}` → 404 quoting the real registry error proves the host half applied).
- Client menu-row pattern (documented officially in `dsh-client-ui-workspace/README.md:155-165`): `inject = ['slots','locale']`, localized dictionaries, slot row order 600 → appears in the session `...` menu; deleting the currently-viewed session reloads the page.
- Uninstall: remove the patch insert row (hot-reverts), then the dep/symlink.

> Source: DSH conversation "deletes chats" (2026-10-28)
