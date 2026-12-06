---
tags:
  - dsh
  - skills
  - configuration
created: 2026-12-06
---
# DSH skill discovery: scan roots, SKILL.md format, skills vs AGENTS.md

## Scan roots (first match wins)

1. `<projectRoot>/.dsh/skills`
2. `<projectRoot>/.agents/skills`
3. `~/.dsh/skills`
4. `~/.agents/skills`
5. `customSkillDirs` (profile config, global opt-in)
6. skills bundled in enabled plugins

`<projectRoot>` = nearest ancestor of the session cwd containing `.git`, else the cwd itself. **Submodule gotcha:** a workspace inside the `Polytech/` submodule anchors to Polytech's `.git`, not the vault root — vault-root `.dsh/skills` is then invisible.

## Format & cost model

A skill is exactly `<name>/SKILL.md` with YAML frontmatter `name:` + `description:` (the description is the trigger text the model reads). Symlinked skill folders **are** followed; watchers live-reload, no restart. Cost: the catalog is ≈1 line/skill (~50 tokens) until invoked; the body loads into context only when the skill tool is called.

## Skills vs AGENTS.md — decision rule

- `AGENTS.md` / `CLAUDE.md`: auto-injected whole-file, every turn, in that project (`dsh-agent-instructions`) → project identity / ground rules.
- Skills: deep procedures for specific task types, lazy-loaded.
- A doctrine kit (e.g. `~/.dsh/kicad_skills`: 445-line AGENTS.md + 405-line ROUTING.md, no SKILL.md) should be used by **opening the session in that folder** — wrapping it in a skill just duplicates it.

Vault setup in use: real skills live in `Obsidian/copilot/skills/` (gitignored), symlinked folder-wise into the vault's `.dsh/skills/` so the same tree serves opencode (`.opencode/skills/`), DSH and Copilot. `.dsh/` is gitignored → zero vault noise.

> Source: DSH conversation "I put a folder at" (2026-10-24)
