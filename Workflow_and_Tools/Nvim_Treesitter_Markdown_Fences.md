---
tags:
  - neovim
  - treesitter
  - markdown
  - gotchas
created: 2026-12-06
---
# Neovim treesitter: why markdown fence blocks don't highlight

Markdown fences (``` ```php ```, ```sql```, ```yml```) showed no highlighting even with nvim-treesitter installed. Two independent root causes:

1. **Parsers never installed**: `ensure_installed` default is minimal and `auto_install` only triggers for the filetype of a **file you open** — languages appearing only as fence tags are never installed. Fix: list parsers explicitly (AstroNvim: `~/.config/nvim/lua/plugins/astrocore.lua` → `treesitter.ensure_installed`, 19 added: c, python, bash, php, sql, typescript, tsx, javascript, json, yaml, html, css, regex, markdown, markdown_inline, make, diff, dot, vim).
2. **Fence tags don't resolve**: tags go through `vim.treesitter.language.get_lang()`, which registers `py`/`sh`/`js` but **not** `yml`, `shell`, `mysql`, `makefile`, `docker` → unresolvable tag → no tree → no highlight. Fix: a module registering aliases (`~/.config/nvim/lua/user/treesitter-fence-aliases.lua`, wired via `lua/plugins/treesitter.lua` real spec whose `init` loads it): `shell`/`shell-session`/`console`→bash, `yml`→yaml, `makefile`→make, `docker`→dockerfile, `mysql`/`postgres(gql)`/`psql`/`sqlite`→sql, `python3`→python, `vue`/`svelte`→html (approximation — no parsers exist).

Deliberate limits: ``` ```c++ ``` is **impossible** from config — core `resolve_lang` rejects tags containing `+` (use ```cpp```); ```text```/```txt``` stay plain (no plain-text parser).

## Verification without a GUI

Headless nvim probe: the headless highlighter needs a real UI to paint marks, so prove it at the **query layer** instead — parse the markdown, confirm fence injections exist, compile each `highlights.scm` against the injected tree and count captures (php 35, sql 56, html 23, c 11, python 12). Sandbox caveat: when `~/.cache` writes are blocked, point `XDG_CACHE_HOME` into a workspace dir first.

Gotcha found this way: an install interrupted by a read-only sandbox (EROFS on `~/.local/share/nvim`) left the `typescript` parser installed but its **query symlink missing** in `site/queries/typescript/` — highlighting still broken. Do a full parser↔query audit after any interrupted install; verify `.so` parsers are real ELF, not zero-byte debris.

> Source: DSH conversation "Fix markdown syntax highlighting" (2026-11-08)
