---
tags:
  - dsh
  - cordis
  - plugins
  - gotchas
created: 2026-12-06
---
# DSH bundle/plugin gotchas (install, activation, ctx proxy)

Install pattern for a host bundle: dir in `~/.dsh/bundles/<name>/` + `"dsh-bundle-<name>": "link:/home/mot-prog/.dsh/bundles/<name>"` dependency in `~/.dsh/profiles/web/package.json` (creates a node_modules symlink, no network install) + `insert: [{id, name}]` row in `~/.dsh/profiles/web/cordis.patch.yml`. **Bundles load at `dsh web` startup → restart required for new bundles.**

What bites:

- A bundle's `cordis.patch.yml` is silently **NOT layered** unless its `package.json` declares `"dsh": { "bundle": { "patch": "./cordis.patch.yml" } }`. Symptom: every test green, plugin never loads at startup.
- The patch row `id` must match the npm **package name** exactly — a mismatch = plugin silently absent.
- Cordis module exports the "cordis trio": `apply`, `name`, `inject`.
- `ctx` is a proxy: accessing `ctx.signal` (even inside `if`) **throws** unless `"signal"` is in the inject list — and there is **no `signal` service**. Correct lifetime primitive: `ctx.effect(() => …)` (disposed when the plugin stops). `ctx.logger` / `ctx.on` / `ctx.effect` are core mixins, never need inject.
- Disable/enable state of a bundle persists in `~/.dsh/profiles/web/package.json` (bundle removed from the list), **not** in the plugin's own config file.
- Host-side patch files hot-reload via the patch-file watcher — verify with a curl to one of the plugin's routes (a 404 body quoting the real registry's error proves the plugin applied with `webServer` + `workspaceRegistry` injected). Client bundles need `dsh web` restart **plus a browser reload**; if a client menu row is missing after Ctrl+Shift+R, restart `dsh web` once (client-module scan occasionally needs a cold start).

Related: [[AI/Dsh_Session_Delete_Plugin]], [[AI/Dsh_Phone_Approval_App]].

> Source: DSH conversation "Android Agent Permission Approval App" (2026-10-26)
