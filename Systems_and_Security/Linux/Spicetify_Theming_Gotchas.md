---
tags:
  - spicetify
  - spotify
  - css
  - linux
created: 2026-12-06
---
# Spicetify theming & glass UI gotchas (Spotify 1.3.4 / spicetify-cli 2.46.4)

Base setup, workspace symlinks, ozone flags, ffmpeg4.4 shims: already in [[Systems_and_Security/Linux/EndeavourOS_System_Architecture]] §Spotify & Spicetify. This note is the gotcha mine from three long theming sessions. Live DOM workflow (reusable beyond Spotify): [[Workflow_and_Tools/CDP_Live_DOM_Styling]]. Repo: `github.com/mot-prog/spicetify-custom`.

## Patching breaks silently after updates

- Every spicetify-cli version bump (2.46.2→2.46.3→2.46.4 via pacman) leaves a **stale preprocessed cache** → `spicetify apply` becomes a silent no-op; tell: "Preprocessed Spotify data is outdated". Fix: `spicetify restore backup apply` (also clears the cache, so it fixes Spotify-update-induced staleness too). Verify apply by looking for ` success ` in its output.
- Major Spotify client updates (1.3.4 here) **rename layout classes**: `main-topBar-background`, `main-navBar-navBar`, `main-trackList`, `main-card-card`, `main-buddyFeed-*` all DEAD → current: `Root__globalNav`, `main-navBar-mainNav`, `main-card-cardContainer`, `main-yourLibraryX-entryPoints`, `main-nowPlayingBar-container`. "Spotify changed everything / no extension works" usually = an auto-update happened.
- `spicetify version` subcommand removed in 2.46.4.

## config-xpui.ini: extension lists MUST be pipe-separated

2.46.4 parses `extensions`/`custom_apps` with `Strings("|")`. Space-, comma-, quote-separated lists and repeated keys fail — the CLI takes the ENTIRE value, appends `.js` if missing, matches ONE filename → `Extension "hover-glow cover-bg.js" not found`, or entries silently dropped. Working:

```bash
spicetify config extensions ""                      # clear first! set APPENDS when non-empty
spicetify config extensions "cover-bg.js|hover-glow.js|spectrum.js"
```

(or `sed -i` the ini directly.) 2.46.4 injects extensions as `<script defer src="extensions/NAME.js">` into `/opt/spotify/Apps/xpui/index.html` — verify via index.html grep + `ls /opt/spotify/Apps/xpui/extensions/`, not index.js; **stale extension files are NOT auto-deleted**. Never edit the `[Backup]` section. Do not clone the marketplace TS source into `CustomApps/marketplace` — it blocks its prebuilt auto-download.

## Where files must actually live

Extensions load ONLY from `/opt/spotify/Apps/xpui/extensions/` — `~/.config/spicetify/Extensions/` alone does not load them. The idempotent `deploy.sh` (see [[Scripts/Scripts]]) sequence: copy ext src → Extensions dir → `/opt/spotify/Apps/xpui/extensions/`; CSS bake via marker (`sed '/CUSTOM: glassmorphism/,$d' Themes/Sleek/user.css` then append `custom-tweaks.css`); clear+set extension list; copy wallpaper assets **before and after** apply (apply may rebuild xpui from cache); `spicetify apply`. CSS-only iteration needs NO apply — edit the baked user.css + reload over CDP. "Changes don't appear" = stale-instance trap: CSS is baked into `xpui.js`, only a full quit+relaunch (or CDP reload) shows edits.

## CSS: tokens, specificity, stacking

- Spotify tokens: `var(--background-base)`, `--background-elevated-base`, `--background-tinted-*`, `--background-highlight/-press/-noise`; defaults live in injected `<style>` blocks (`:root`, `.encore-dark-theme`) — beat with `html:root` / `body.encore-dark-theme` + `!important`. The theme's `user.css` loads AFTER injected styles → CDP live previews lose at equal specificity; for previews use inline `document.documentElement.style.setProperty(..., 'important')`.
- "Background changed but not foreground" root cause = the theme's own solid rules (Sleek paints wrapper classes itself), NOT a failed deploy. To make panels transparent override exactly: `.Root__globalNav`, `.Root__nav-bar` (+ its `linear-gradient` background-image), `.Root__now-playing-bar`, `.Root__right-sidebar`, `main-topLeftContainer/main-topRightContainer/main-nowPlayingBar-container`.
- **Stacking contexts (generic CSS rule):** the search dropdown painted UNDER the home view despite `z-index:7` — each fixed region forms its own stacking context, and a z-index only ranks among its context's siblings. Fix: raise the **ancestor** (`.Root__globalNav` z-index between content 0 and modals 9999); inner dropdown needs none.
- Without GPU compositing Linux Chromium **silently drops `backdrop-filter`** — translucent rgba over flat dark bg reads fully opaque. Working glass: `background: rgba(22,22,30,.5); backdrop-filter: blur(22px) saturate(1.25)` guarded with `@supports`. Popups must stay readable: `[role=dialog],[role=menu],[role=listbox] { background:#1a1b26!important }` — transparent popups invite click-through. Kill Spotify's native route-color band: `html:root .Root__main-view div[style*="background-color"] { background-color:transparent!important; background-image:none!important }`.
- Nested `:has()` inside `:has()` is silently DROPPED by Chromium — whole rule vanishes; fix via `display:contents` on the wrapper instead.
- Obfuscated hashed classes differ **per shelf type** (`e-10860-card__main`, wrappers like `TTqKwFW0…`) — generic selectors can silently never match; verify a rule matches at all. Unhashed legacy classes are the durable hook: `[class*="legacy-list-row"]` (+ `__column/__header/-title/-details/-image`); sidebar rows are DIVS (`e-10860-legacy-list-row*`), not `<ul>/<li>`. A forced `repeat(auto-fill,minmax(150px,1fr))` grid equalized column drift but KILLED native carousel arrows → reverted to native 168px tracks; parity via making only card WRAPPERS grid: `div:has(> div:not([class]) > [class*="legacy-box--naked"]) { display: grid; }`.
- Sleek traps: `[class*='progress-bar']` carries `transition: left 1s linear` which hits the volume ball too (volume reuses those classes; beat its inline `--progress-bar-duration` with a custom-property `!important`); `.Root__top-container` `grid-template-rows: 0px 0px 1fr auto !important` is load-bearing — changing it dropped menus; `.main-volume-container`/`.main-volume-slider` do NOT exist in 1.3.4's DOM.

## Beat-synced visuals WITHOUT WebAudio (crown jewel)

Spotify 1.3.4 desktop has **no in-page `<audio>` element** (audio is native) → WebAudio capture is impossible (`querySelectorAll('audio').length === 0`; `Spicetify.Player.getTrack()` removed too). Real beat data via the Spotify audio-analysis API over Cosmos:

```js
Spicetify.CosmosAsync.get("https://spclient.wg.spotify.com/audio-attributes/v1/audio-analysis/<track-id>?format=json")
// segments[]: {start, duration, loudness_start, loudness_max, loudness_max_time, end, pitches[12]}
const id = Spicetify.URI.fromString(Spicetify.Player.data.item.uri).id; // Player.data still works
```

Drive by playback position `Spicetify.Player.getProgress()/1000`; `t = (t - s.start)/s.duration`; dB→linear `Math.min(1, Math.max(0, Math.pow(10, dB/20)))`. `CosmosAsync.get` can **hang forever** if fired before boot settles → `Promise.race` ~10 s timeout, retry after 3 s, also (re)load on the `play` event (symptom of the hang: `segs:0`, no reactions; verified 754 segments on load). pitches are constant per segment → interpolate (lerp `pMix`), attack .65 / decay .80. Canvas is a REPLACED element: set CSS `width: calc(100% - 48px)` **first**, then backing store `canvas.width = clientWidth * devicePixelRatio`.

## Wallpapers & cover-sampling rules

Slideshow: JPGs in workspace `wallpapers/` → deploy.sh downscales ≤2560px JPEG q82 → `xpui/images/acp-walls/` + `acp-walls.json` manifest; `WALL_CYCLE_MS=45000` shuffled no-repeat crossfade (0 = freeze). Decision: **dark wallpaper behind everything** (light covers destroy foreground contrast); cover image drives accents only. Color sampling: fetch art from the `/ab67616d/` URL, canvas `drawImage` (CORS-safe), score by **SATURATION** (brightness scoring favors pale art → washed grays); LUMA CLAMP 190 — colors brighter than avg 190 get darkened before use as accents. Art moved from `scdn.co` to `image-cdn-*.spotifycdn.com` (old selectors DEAD); sampler can lock onto the grey 50px placeholder → re-poll (2.5 s works, 15 s too slow). Namespace typo trap: `window.Spicetify`, not `Spetify`.

> Source: DSH conversation "Customize Spotify Look With Spicetify" (2026-10-23, 2026-10-28, 2026-10-30)
