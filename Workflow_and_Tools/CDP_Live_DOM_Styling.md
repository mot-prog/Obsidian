---
tags:
  - css
  - debugging
  - chromium
  - workflow
created: 2026-12-06
---
# CDP live-DOM styling workflow (Chromium apps — root cause, no guessing)

Generalized from Spotify theming ([[Systems_and_Security/Linux/Spicetify_Theming_Gotchas]]): inspect the live DOM over the Chrome DevTools Protocol, patch CSS in place, screenshot — selectors never guessed.

## Launch

```
spotify --remote-debugging-port=9222     # /usr/bin/spotify is a wrapper that does NOT forward args
```

Headless launch under KDE/Wayland:

```bash
systemd-run --user --unit=NAME \
  --setenv=WAYLAND_DISPLAY=wayland-1 --setenv=DISPLAY=:3 \
  --setenv=XAUTHORITY=/run/user/1000/xauth_XXXX --setenv=XDG_SESSION_TYPE=wayland \
  /usr/bin/spotify --remote-debugging-port=9222 --ozone-platform=wayland
```

xauth filename rotates per login (`loginctl show-user $USER`); X11-only launch fails "Authorization required". Relaunch recipe: `pkill -x spotify` → sleep 3 → **confirm** `pgrep -x spotify` is dead → `rm -f ~/.config/spotify/Singleton*` → stop the old systemd unit → systemd-run again. Skipping the dead-check yields "Opening in existing browser session" and the port never opens. Danger: CDP attach can **hijack the user's main instance** via Singleton reuse — probe read-only while they're using it. `--disable-gpu` does NOT fix "GPU process isn't usable. Goodbye." (`gpu_data_manager_impl_private.cc:417`) — headless instances die after 17–30 min when the window is backgrounded; backgrounding is what breaks it.

## Verification techniques

- Decisive CSS-loading test: inject `body{background:red}` into the patched chain — flashy red on launch = chain loads.
- Paint-scan audit: enumerate all elements >300×500 px and report opaque backgrounds → expect zero.
- `elementHandle.hover()` is unreliable for `:hover` states — verify via `getComputedStyle(el, '::after')`.

> Source: DSH conversation "Customize Spotify Look With Spicetify" (2026-10-23 – 2026-11-11)
