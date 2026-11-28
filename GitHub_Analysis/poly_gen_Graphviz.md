---
title: poly_gen — Graphviz, Makefile and collaborative work
tags:
  - github-analysis
  - graphviz
  - makefile
  - git
  - automation
created: 2026-11-28
related: "[[GitHub_Analysis]]"
---

# poly_gen — "Polygénéalogie"

> Repo: [mot-prog/poly_gen](https://github.com/mot-prog/poly_gen) — collective tool for Polytech Lille degree tracks: **Graphviz** `.dot` files generate the student-succession trees per track (IS, GBA, MECa, GC, MAT, 2GU, Prod, 2IA, apprentices, SE). 12 contributors since 2024; I have 28 commits (2nd contributor). The oldest repo on my account (2024-06).

## My actual role (visible in the git log)

- **2025-06**: 71 commits on the repo (major maintenance pass with the incoming class).
- **2026-08 → 09**: I become **coordinator/maintainer**: merging contributor branches (`Merge branch 'Walid'`, `merge moise branch (2gu, gc, se and is)`), cross-cutting fixes (`fix v1: prod, gc, is, se`, `alternants relou terminé`), adding the mechatronics track (`ajout meca`, 2026-09-23).
- **2026-08-05**: near-total README rewrite (+71/−32) adding the "Bonnes pratiques : Préparation et Questionnaire" section.

## What I learned

### 1. Graphviz DOT beyond the tutorial
`is.dot` and its neighbours show advanced techniques:
- **HTML-like labels**: `[label = <Maroua<BR/><I>Trésorière</I>>]`;
- **year ranks**: `{ rank = "same"; ... }` blocks commented per class year;
- **per-track clusters**: `subgraph cluster_IS` with tinted background;
- colored arrows for power handovers (colors grouped by list: BDE, prez, alp, barb…).

### 2. Data / style separation via Makefile + sed
The `Makefile` implements a pattern rule `%.pdf: %.dot` that **pre-processes the dot with 6 sed substitutions**: macros `@BDE@`, `@PREZ@`, `@ALP@`, `@BARB@`, `@MILLE@`, `@NEAN@` become `fillcolor=…`/`penwidth=… color=…` before `dot -Tpdf`. A mini template system — the electoral-list palette is centralized in the Makefile, not copied across the 11 dot files.

### 3. Data hygiene (a field lesson, written into the 2026 README)
The README forbids free-text fields: Google Forms questionnaire with first/last name separated, **Polytech ID** (anti-homonym), strict dropdowns for track/year/role, and the exact mentor ID — "so that graph generation can later be automated with a script". That is **data-pipeline design** learned empirically (the `correction prenom`, `personnes manquantes` commits are the symptoms).

### 4. Real collaborative git
The README imposes the **branch → commits → push → merge request per track** protocol, with a warning about versioning. Merge commits of other students' branches confirm I held the integrator role — direct practice of the [[Workflow_and_Tools/Workflow_and_Tools|Workflow & Tools]] recipes in this vault.

## Links

- The track that "maintains" the tool is SE (Systèmes Embarqués) — same track as [[Embedded_AVR_KiCad]].
- Compare with my later personal tooling ([[GitHub_Analysis]]): poly_gen = first automation (Makefile + templates), dsh-phone-approval = maturity (CI + API + versioning).
- The generated human graph is used every school year: a student tool **actually used by others** — the only one of my repos in that case.
