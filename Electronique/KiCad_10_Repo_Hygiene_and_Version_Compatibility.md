---
tags:
  - kicad
  - git
  - repo-hygiene
created: 2026-12-06
---
# KiCad 10 repo hygiene & version compatibility

## File-format versioning

- Only **saving through KiCad** bumps the file-format version → once opened+saved with KiCad 10, `.kicad_sch`/`.kicad_pcb` become unloadable in KiCad <10. Pure text-string edits of the s-expression files keep full backward compatibility — verify diffs contain only `(text "…")` / `(text_box …)` lines.
- KiCad 10 **silently rewrites `.kicad_pro` on open** (adds default-settings keys: zone fill, tuning-profile DRC rules). That's settings churn, not a format bump → `git restore Kicad/*/*.kicad_pro` is safe and repeatable.
- `.kicad_prl` = local editor state; if it got tracked at import it produces noisy diffs → `git rm --cached Kicad/*/*.kicad_prl`.

## Renaming project folders/files

`carte_mere → motherboard` style renames require rewriting: `(project "…")` keys in all `.kicad_sch` (symbol/sheet-instance tables), `(sheetfile "…")` in each `.kicad_pcb`, and `filename`/`name` fields in `.kicad_pro`/`.kicad_prl`. 3D/library paths using `${KIPRJMOD}` follow automatically. Validate with `kicad-cli` (10.0.8): ERC on schematics + DRC on PCBs — parse-clean is the check.

## Anglicizing a repo

PCB **silkscreen text is physical design** (it gets printed on boards) — do not "translate" it when anglicizing comments/labels.

Routing rules on the same project: [[Electronique/KiCad_High_Speed_Routing_Rules_Differential_Pairs]].

> Source: DSH conversation "Translate school repo to English" (2026-11-28)
