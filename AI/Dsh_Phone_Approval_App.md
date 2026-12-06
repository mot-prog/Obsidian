---
tags:
  - dsh
  - plugins
  - android
  - network
created: 2026-12-06
---
# dsh-phone-approval: approving DSH agent commands from the phone

## Why this design

DSH already proxies approval events (`approval/request`) to connected clients over the `dsh-api-remotes` waterfall — but the web client **holds the waterfall open until clicked**, and a plugin listener registered at startup mounts at the **outermost** waterfall layer → plugin and web race, first answer wins (phone wins if clicked first, vice versa). A full gateway RPC (Typert principals, access snapshots) was considered and rejected as too heavy. Chosen: a small host plugin + a tiny APK over LAN/Tailscale.

## Plugin core (Node, only `node:http`, zero deps)

- `ctx.on("approval/request", handler)` → answer `true` = allow once, `{}` = pass through to web; **TTL 60 s then deny (fail-closed)**.
- Approval events carry **no tool arguments** — the plugin also taps the `tools/pre-execute` waterfall (signature `(exec, next) => next()`), records `args.command` per callId, and attaches the command to the approval event (for `execute`/`bash`-like tools).
- HTTP API (port 8790): `GET /health` (no auth), `GET /v1/pending?token=<TOKEN>` (long-poll; phone polls every 2 s, 30 s max wait), `POST /v1/approve` body `{"id":"…","approved":true|false}`.
- Config `~/.dsh/dsh-phone-approval/config.json` `{"token": "…", "port": 8790}` — auto-generated mode 600 on first run. Plugin binds `0.0.0.0` (LAN-exposed): the token + [[Systems_and_Security/Linux/Configuration/Firewalld_Tailscale_Port_Exposure|firewalld]] are the guard; plaintext HTTP token is only acceptable behind Tailscale/LAN trust.

## Android client (pure Java, no Gradle, no androidx)

Build pipeline and its gotchas in [[Systems_and_Security/Android/Android_CLI_APK_Build_and_Signing]]. Settings screen: Host/Port/Token/Interval + Test button (SharedPreferences). Background reliability on Xiaomi: [[Systems_and_Security/Android/Android_MIUI_Notifications_Reliability]]. CI: [[Workflow_and_Tools/GitHub_Actions_Pitfalls]].

Known cosmetic limitation (not fixable from the plugin): the web GUI renders approval cards from DSH's internal approval fold log — cards resolved by phone still linger there; the plugin's dismiss event is dropped because the approval is already resolved by the time the plugin sees it.

Install/deactivation mechanics: [[AI/Dsh_Bundle_Plugin_Gotchas]].

> Source: DSH conversation "Android Agent Permission Approval App" (2026-10-26)
