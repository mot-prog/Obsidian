---
title: SpaceInvaders — C/SDL2 (IUT project)
tags:
  - github-analysis
  - c
  - sdl2
  - game
created: 2026-11-28
related: "[[GitHub_Analysis]]"
---

# SpaceInvaders — C/SDL2

> School repo (1,007 home-grown LOC + 255 vendored libgraph lines), 2026-06-05 → 07-07, MIT. An IUT project published afterwards; it is the witness of my systems-C level in summer 2026, mirroring the [[Embedded_AVR_KiCad]] cluster.

## What the code proves

### Game loop and logic
- Fixed-step loop "hacked together": blink-wait via `compteur%50` + `pauseIHM(10)` ≈ 10 ms/frame (`src/C_files/jeu.c:62-130`); bombs frame → 6 collision passes → off-screen/dead cleanup → victory when `L_m==NULL` (`jeu.c:132-195`).
- AABB collisions over singly-linked lists, recursive O(n²): `Contact`, `Contact_liste_liste`, `Contact_entite_liste` (`src/C_files/collisions.c:3-35+`).
- Linked-list primitives reused from class: `src/C_files/entite.c:5-36`, comment "Fonctions utiles du cours".

### Keyboard + gamepad input (the most interesting part)
- Keyboard state table `touches_pressees[256]` (fonctions.c).
- Gamepad via the **raw SDL_Joystick API, not GameController**: `SDL_JoystickOpen(0)` commented `/// dev/input/js0` + "CHANGER EN FONCTION DE CE QUE RENVOIT LE JOY" (`jeu.c:41`); buttons mapped by hand (`global.h:44-48`); X axis with ±8000 dead zone, `déplacement_x = axe_x*VITESSE/32767` (`fonctions.c:128-201`); fire cadence via `static int dernier_tir=-CADENCE_DE_TIRE`; "gamepad absent" screen (`jeu.c:29`).
- Mechanical link with [[Embedded_AVR_KiCad|avr-lufa-dual-mcu-gamepad]]: my homemade HID gamepad talks exactly to this SDL_Joystick/js0 layer — same period (June 2026), same platform. (The README does not mention it.)

### Packaging (a level above the average school project)
- Multi-platform root Makefile: Windows cross-compilation (`x86_64-w64-mingw32-gcc`, `windres` + generated `ressources.rc`, MinGW DLLs copied, zip); **AppImage via linuxdeploy** with custom apprun (`cd usr/bin`, `LD_LIBRARY_PATH`), `.desktop`, `NO_STRIP=1`.
- Correct dependency management: `-MMD -MP` + `-include $(wildcard build/*.d)` (`src/Makefile`); static `-lgraph` library built with `ar rs` (`src/Graphique-2.0/Makefile`).

## Engineering decisions
- Reuse of **libgraph** (French pedagogical SDL2 wrapper, `Graphique-2.0/libgraph.c`, sprites = integer ids, `MAX_LUTINS=100`) to concentrate effort on game logic.
- Regional BMP sprites (`src/Lutins/`).

## Craft
- Bilingual README.md + README.fr.md, keyboard-vs-gamepad controls table, checked roadmap `[x] AppImage / [x] .exe`, pacman/apt snippets; separate `src/test/` Makefile; MIT license added late (2026-06-28) but added.
- School git: "1rst commit" = everything at once (1,531 insertions), typos in messages, and the only conventional commit ("docs: restructure READMEs for public release", 2026-07-07) visibly obtained via an agent.

## Weaknesses (kept as growth axes)
- `test/test.c` = manual keyboard-echo probe (16 L) — no real unit tests.
- Hardcoded TODO/BUG: "BUG : garde l'état précédent de la manette" + inverted invader-speed logic (`src/C_files/main.c:72-76`).
- Memory leaks (lutins/fonts never freed); collisions decrement the life of BOTH entities ("double penalty"); recursive O(n²) `Contact_liste_liste`.

## Cross-links
- [[Embedded_AVR_KiCad]] (HID gamepad ↔ js0); IUT/Polytech classes (linked lists, Makefile — see [[Polytech/S6/Compilation/TP/tp_makefile/tp_makefile]]); personal note [[Polytech/Personal/Application_space_invader]].
- Index: [[GitHub_Analysis]].
