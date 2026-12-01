---
tags:
  - graphviz
  - makefile
  - automation
  - data-pipeline
created: 2026-12-01
---
# Graphviz at Scale: Cluster Layouts, HTML Labels and a sed Macro Pipeline

`poly_gen` generates the Polytech Lille class-succession graphs (11 tracks, 12 contributors, oldest repo on my account — 28 commits, 2nd contributor, coordinator/maintainer since Aug 2026). Dense org graphs pushed Graphviz well past the tutorial, and the build exposes a small template system.

## DOT techniques that make dense graphs readable

- **Year layers**: `{ rank = "same"; ... }` blocks commented per class year force horizontal generations instead of letting `dot` scatter them.
- **Track clusters**: `subgraph cluster_IS { … }` with tinted backgrounds group each department.
- **HTML-like labels**: `label = <Maroua<BR/><I>Trésorière</I>>` — multi-line, partially italic labels for role + person in one node.
- **Semantic edge colors**: power-handover arrows colored per electoral list; the colors are *not* hardcoded in the 11 `.dot` files — see below.

## The data/style separation: a Makefile + sed macro pipeline

```make
# palette centralized in the Makefile (6 macros) — schema
%.pdf: %.dot
	sed -e 's/@BDE@/fillcolor="…"/g' -e 's/@PREZ@/fillcolor="…"/g' \
	    -e 's/@ALP@/…/g' -e 's/@BARB@/…/g' -e 's/@MILLE@/…/g' -e 's/@NEAN@/…/g' \
	    $< | dot -Tpdf -o $@
```

The `.dot` files reference list-macros (`@BDE@`, `@PREZ@`, `@ALP@`, `@BARB@`, `@MILLE@`, `@NEAN@`); `sed` expands them into `fillcolor=…/penwidth=… color=…` before `dot -Tpdf`. Recoloring a list = editing one Makefile line instead of 11 graph files — a mini template engine built from the build tool. Pattern: **keep semantics in the data file, keep presentation in the pipeline**.

## Data hygiene as graph correctness (field lesson)

The 2026 README rewrite (+71/−32) codifies why free-text input kills automation: the intake questionnaire enforces separated first/last name, a **Polytech ID** (anti-homonym), strict dropdowns for track/year/role and exact mentor IDs — *"so that graph generation can later be automated with a script"*. The `correction prenom` / `personnes manquantes` commits are the symptoms that produced this rule. Maintenance side: branch-per-track → merge-request protocol, merging 12 contributors' branches as integrator.

## Applied in

- **`poly_gen`** (github.com/mot-prog/poly_gen): the only tool on my GitHub actually used every school year by other people. Build-tool background: [[Programming/C/Build_and_Debug/Makefile]].
