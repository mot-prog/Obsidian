---
title: dsh-phone-approval — AI-agent approvals from a phone
tags:
  - github-analysis
  - nodejs
  - android
  - java
  - ci
  - ai-agents
created: 2026-11-28
related: "[[GitHub_Analysis]]"
---
# dsh-phone-approval — Node plugin + Android app (1,283 LOC, v0.2.1)

> Project of 2026-10-27 (4 squashed commits): approve the tool executions of an [[Workflow_and_Tools/Workflow_and_Tools|DeepSeek Harness]] (cordis) AI agent from your phone. It is the most "software engineer" repo on the account: semver, CI that tests the plugin, a homemade test harness, documentation written for agents.

## Architecture

```
DSH agent (tools/pre-execute + gate hooks) ⇄ Node plugin (HTTP :8790, token)
                                            ⇄ long-poll ⇄ Android foreground Service (Java)
```

## Hard evidence — Node plugin (`plugin/lib/index.js`, 358 L)
- **Raw** HTTP server bound to `0.0.0.0:8790`; token check via `crypto.timingSafeEqual` with a length guard (:66-70); config `~/.dsh/phone-approval/config.json` at `0o600` + folder `0o700` (:26-44); 64 KB body cap (:72).
- **Long-poll** `/api/poll`: version number + waiter set + `MAX_WAIT_MS` 60 s cap (:207-222).
- Tool-argument catch-up via a `recentArgs` Map (5-min TTL, CAP 64) because the `tools/pre-execute` hook fires **before** the approval gate — comment "verified against dsh-tools internals" (:125-151).
- **Waterfall/race** semantics: `Promise.race` phone vs downstream; downstream "unavailable" → phone hold (`PHONE_STALE_MS` 60 s) then **"unavailable" fail-closed** (:269-347); cancellation via AbortController (:294-298).
- Lessons written into the code: `ctx.signal` is not a cordis service (the proxy threw "cannot get property \"signal\" without inject" and killed apply() mid-mount, :266); `plugin/cordis.patch.yml` documents listener registration order (last registered wins the waterfall).

## Hard evidence — Android (`ApprovalService.java`, 337 L)
- **Foreground** service `START_STICKY`, 2 notification channels (pending HIGH / status LOW); loop `HttpURLConnection GET /api/poll?wait=25&since=lastVersion` (:131-152).
- **Differential reconciliation** of notifications: `notificationIds` map, ids ≥100, `cancel` of dead ones (:166-190); offline reconnection + 3 s sleep; `BootReceiver` (24 L) robust to OEM quirks; `MainActivity` (296 L) programmatic UI without XML.
- **APK without Gradle** (`app/build.sh`, 93 L): `aapt2 link` (note "manifest wins over aapt2 flags"), `javac -bootclasspath`, `d8 --min-api 26`, `zipalign`, `apksigner`; keystore from a base64 secret, otherwise a throwaway debug keystore.
- CI `.github/workflows/build-apk.yml`: `v*` tags, setup-android@v4, **runs the plugin test in CI** before the build, GitHub release on tags.

## Decisions
- **Long-poll instead of push**: no Firebase, local network/Tailscale.
- **Explicit fail-closed**: "nothing is ever auto-allowed".
- No Gradle → light, auditable CI.
- `SETUP.md` written **to be executed by an agent** ("Set up dsh-phone-approval, follow SETUP.md") — documentation as an executable.

## Craft
- Semver `v0.2.0`/`v0.2.1` aligned with CI fixes; conventional commits ("fix(ci): javac -encoding UTF-8 (unmappable glyphs broke build on runner locale)").
- **Framework-free test harness** (`plugin/test/harness.mjs`, 137 L): simulates the cordis ctx proxy with a JS `Proxy` that throws on any unknown property → the "without inject" bug becomes detectable in tests. 6 scenarios: 401/200 token, pre-execute pass-through, phone answer when downstream unavailable, web wins → pending cleared, abort → cancelled, staleness → fail-closed, long-poll. Runs in CI.
- Honest security posture: "token is the only defense", plain HTTP = trusted LAN, recommendation to bind a Tailscale IP / firewall; Xiaomi/MIUI battery caveat; uninstall section.

## Weaknesses
- **Doc/code drift**: the README promises "Allow once / Always allow / Deny" but the server (`index.js:234`) and the app (`MainActivity.java:253`) only implement allow-once/reject.
- History is a single squash (the real development happened elsewhere, likely via DSH); no tests on the Java side; token over plain HTTP outside the Tailscale recommendation.

## Cross-links
- [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) (starred — the plugin's target); commit messages reference DSH session refs (mNNNNN) — agent sessions used as specification.
- Index: [[GitHub_Analysis]].
