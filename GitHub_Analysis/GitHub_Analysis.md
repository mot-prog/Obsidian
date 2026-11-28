---
title: GitHub Analysis — MOC
tags:
  - github-analysis
  - moc
  - meta
created: 2026-11-28
---

# GitHub Analysis — MOC

> [!info] Analysis source
> Analysis of the [mot-prog](https://github.com/mot-prog) account run on **2026-11-28**: GitHub API (profile, 15 public repos, 13 public events, 14 starred repos) + **full clones** of the repos in `.dsh/gha/clones/` with reading of the actual source code (firmware, real-time kernel, ML scripts, Makefiles, CI) — not just READMEs.

## Profile

- Account created **2025-11-06**; first public event = making the school repo `Polytech/` public the same day → the account was opened to publish school notes.
- Location: Lille. 15 public repos, 4 followers. Commit email: `moise.terrier@protonmail.com`.

## Chronology (first → last commit, per analysed repo)

| Period | Repo | What | Cluster note |
| --- | --- | --- | --- |
| 2024-06 → 2026-09 | poly_gen | Graphviz course-lineage trees, collectively maintained tool | [[poly_gen_Graphviz]] |
| 2026-01-24 | Acrylic-lamp | First public maker project (Arduino Nano + FastLED) | [[Embedded_AVR_KiCad]] |
| 2026-03-21 → 2026-08 | SO-ARM101-SoftGripper | Robotics/ML research (87 commits, summer peak) | [[Robotics_SO-ARM101_LeRobot]] |
| 2026-06-05 → 07 | SpaceInvaders | C/SDL2 clone (school project, MIT) | [[SpaceInvaders_C_SDL2]] |
| 2026-06-06 | ESP32-Dual-Mode-RC-Car | ESP32 vehicle — **README only, code never published** | [[Embedded_AVR_KiCad]] |
| 2026-06-28 | avr-programmer + avr-lufa-dual-mcu-gamepad | DIY ISP programmer + bare-metal HID gamepad, published the same day | [[Embedded_AVR_KiCad]] |
| 2026-10-27 | dsh-phone-approval | Android app + Node plugin: AI-agent tool approvals from a phone | [[dsh-phone-approval]] |
| 2026-11-28 | Modular-pico-computer | SE4 project (AVR motherboard, 3 MCUs + cooperative micro-kernel), published on analysis day | [[Embedded_AVR_KiCad]] |

### The 4 phases of the trajectory

1. **Collective tooling** (2024): poly_gen — maintaining a tool used by other students.
2. **Maker / research** (Jan–Aug 2026): Acrylic-lamp, then the big SO-ARM101 block (summer internship).
3. **Embedded + C summer** (Jun–Jul 2026): the AVR batch (programmer, gamepad), SpaceInvaders — consolidating systems C.
4. **Software engineering** (Oct–Nov 2026): dsh-phone-approval (first project with CI + semver + API), then publication of the SE4 pico-computer project.

## Analysis notes

- [[Embedded_AVR_KiCad]] — 5 projects, from an LED to a real-time micro-kernel
- [[Robotics_SO-ARM101_LeRobot]] — the densest project (ML, CAD, research method)
- [[SpaceInvaders_C_SDL2]] — C/SDL2, ~1,600 LOC
- [[dsh-phone-approval]] — Android Java + Node + CI, the most "software engineer" repo
- [[poly_gen_Graphviz]] — Graphviz + Makefile + maintainer role
- [[Skills_Synthesis]] — skills matrix and growth axes

## What I star = what I am learning

Strong repo ↔ stars coherence signal: [SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100) (starred for the SO-ARM101 internship), [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) (target of the dsh-phone-approval plugin), [Robotech-Lillois/website](https://github.com/Robotech-Lillois/website) (school robotics club), plus learning classics: build-your-own-x, developer-roadmap, manim.

## Meta: the vault itself is a GitHub repo

- [mot-prog/Obsidian](https://github.com/mot-prog/Obsidian) = this vault; `Polytech/` as a **git submodule** → knowledge management is versioned (see [[Workflow_and_Tools/Workflow_and_Tools|Workflow & Tools]] and `Scripts/sync.sh`).
- [mot-prog/Polytech](https://github.com/mot-prog/Polytech) = school notes, the account's first public repo.
