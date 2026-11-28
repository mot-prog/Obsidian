---
title: Skills synthesis — what my GitHub proves (and what still needs work)
tags:
  - github-analysis
  - synthesis
  - meta
created: 2026-11-28
related: "[[GitHub_Analysis]]"
---

# Skills synthesis

> Consolidation of the cluster notes ([[Embedded_AVR_KiCad]], [[Robotics_SO-ARM101_LeRobot]], [[SpaceInvaders_C_SDL2]], [[dsh-phone-approval]], [[poly_gen_Graphviz]]) after reading the actual code of the repos, on 2026-11-28.

## Matrix: domain → strongest proof

| Domain | Demonstrated level | Signature proof |
| --- | --- | --- |
| Systems C / AVR registers | Solid, silicon to PC | raw SPI/ADC/UART registers, full-stack ISP programmer ([[Embedded_AVR_KiCad]]) |
| USB / protocols | Personal signature | raw LUFA endpoints, libusb host, tagged-byte protocols, `dev_handle.c` reused across repos |
| Real-time / kernel | Under construction but real | cooperative scheduler, 32 registers saved in asm, `ISR_NAKED` + `reti` (`kernel.c:38-48`) |
| Electronic CAD | Advanced for a student | custom KiCad footprints/symbols, 208k-line hierarchical schematic, formalized checklist |
| ML / robotics | Methodical, execution at a distance | ACT vs SmolVLA vs PI05 costed on an RTX 3070 8 GB, weekly logbook weeks 05-08, checkpoints ([[Robotics_SO-ARM101_LeRobot]]) |
| C SDL2 / games | School level, consolidated | game loop + AABB collisions, finished AppImage/exe packaging ([[SpaceInvaders_C_SDL2]]) |
| Node/HTTP/infra | Very good | long-poll, fail-closed, `timingSafeEqual` token, JS-Proxy test harness in CI ([[dsh-phone-approval]]) |
| Android Java | Good | foreground service, differential notification reconciliation, APK without Gradle |
| Collective maintenance | Real | poly_gen: maintainer Aug–Sep 2026, branch→MR protocol, README rewritten as best practices |

## Three transversal strengths

1. **Measures before concluding.** The ACT-vs-VLA table is costed on actual hardware (2–3 h training / 10–30 Hz inference on an RTX 3070 8 GB, PI05 unusable at ~3 Hz); the kernel is tested on a Wokwi bench before the PCB exists; the gamepad Makefile waits for DFU with `until lsusb | grep -q "03eb:2fef"` — measured device state, not assumption. A rare engineering reflex at student level.
2. **Instruments the unobservable.** Hook firing before the approval gate → `recentArgs` TTL Map catch-up; a cordis proxy that killed apply() mid-mount → a test harness with a JS `Proxy` that throws on unknown properties, replaying the exact bug in CI; a 3-stage flash choreography that restores the stock CDC firmware precisely so the 328P can then be flashed.
3. **Versions agent sessions as specification.** DSH session refs (mNNNNN) in commit messages and TODO files; `SETUP.md` written to be executed by an agent. Git becomes the post-mortem of the working session.

## Two git-discipline regimes (the sharpest finding)

- **With a user or agent in the loop** → semver, conventional commits, CI, tests, post-mortems (dsh-phone-approval).
- **School-project mode** → bulk imports, typo'd commit messages, committed binaries, single squashes (SpaceInvaders, Modular-pico-computer, avr-programmer, gamepad).
→ Discipline is not a character trait but a **function of audience**: the school mode needs to be raised to the engineering mode on solo repos too.

## Growth axes (prioritized)

1. **Repo reproducibility**: critical pieces live outside the repo — `Arduino-usbserial-uno.hex` missing from the gamepad (step-1 build broken for a third party); LUFA vendored wholesale until the project drowns in it. A clone should be enough to replay a project.
2. **Side effects and blocking**: `PORTB = commande_PC` overwriting the SPI pins (`avr-programmer main.c:126`), spin-waits in `taskSleepMs`, `_delay_ms(5)` per 2 flashed bytes, blocking LED per button.
3. **Doc/code drift**: README promises "Always allow" that is not implemented (dsh-phone-approval), ESP32 = 100 % unchecked roadmap with no code, "K2000" advertised vs coded ping-pong, schematic symbol ATmega8U2 vs README 16U2.
4. **School-import hygiene**: bulk one-shot imports, binaries committed then removed, 0-byte `README.fr.md`, empty driver files (`spi.c`, `tasks.h`).
5. **Accepted debts to close**: SpaceInvaders memory leaks, O(n²) "double penalty" collisions, quadrature decoding on 1 edge out of 2, unguarded `MAX_TASKS`, tests absent everywhere except dsh-phone-approval.

## Reading of the trajectory

Account opened 2025-11-06 (to publish school notes) → one year of public work: collective tool (poly_gen) → maker (Acrylic-lamp) → supervised research (SO-ARM101, 87 commits) → bare embedded (AVR batch + SE4 pico) → software engineering (dsh-phone-approval with CI + semver + API). Each step adds a mastered abstraction layer, and the account's stars (SO-ARM100, deepseek-harness, Robotech) pre-announce the next repo each time — the account is honest: what is published matches what was learned.

## Links

- Index and chronology: [[GitHub_Analysis]]; curriculum notes alongside: [[Polytech/S6/S6]], [[Polytech/Personal/Entretiens_et_soft_skills]].
