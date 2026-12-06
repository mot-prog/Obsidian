---
tags:
  - android
  - apk
  - build
  - cli
created: 2026-12-06
---
# Building & signing an APK from the CLI — no Gradle, no androidx

Pipeline (used for the pure-Java [[AI/Dsh_Phone_Approval_App]] client):

```
android-34 android.jar (from Google's Maven)
→ aapt2 compile/link → javac (JDK 21) → d8 --lib android.jar --min-api 26
→ APK → apksigner (v1+v2)
```

`scripts/build.sh --release`; CI on tag push → GitHub Releases ([[Workflow_and_Tools/GitHub_Actions_Pitfalls]]).

Toolchain gotchas:

- `aapt2 link --sdk-build-version-min` / `--apk-version-code-min` are **invalid flags** — those values go in the manifest only.
- android.jar stubs `java.lang.invoke.LambdaMetafactory` → any Java **lambda** compiled against it fails at d8: `Method <android.d8.java.lang.invoke.LambdaMetafactory.altMetafactory> is not defined`. Fix: anonymous inner classes.
- Manifest `android:versionCode` **overrides** aapt2 `--version-code` — every release must bump the manifest or CI "succeeds" while shipping the same version.
- APK signed with a different key than the installed one → `INSTALL_FAILED_UPDATE_INCOMPATIBLE`: uninstall once, then in-place updates work as long as the same keystore is used (CI must hold the repo's keystore secret — treat it like a signing key; keystore + password files stay gitignored).
- Notifications on Android 13+ need `INTERNET` + `POST_NOTIFICATIONS` manifest permissions **and** a runtime permission request.

> Source: DSH conversation "Android Agent Permission Approval App" (2026-10-26)
