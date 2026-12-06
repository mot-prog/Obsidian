---
tags:
  - android
  - xiaomi
  - notifications
  - battery
created: 2026-12-06
---
# MIUI/HyperOS kills background notification listeners

Symptom: phone app shows an empty queue while the PC log proves the event was served. Root cause: MIUI aggressive battery management silently kills the app's background polling.

Required settings on Xiaomi:

1. **Autostart ON** (Security app)
2. Battery saver → **No restrictions** for the app
3. **Lock the app** in the recent-apps switcher
4. Ignore battery optimizations
5. Run the poller as an Android **foreground service** with a persistent notification

Vendor-specific but applies to any push-style app on Xiaomi.

> Source: DSH conversation "Android Agent Permission Approval App" (2026-10-26)
