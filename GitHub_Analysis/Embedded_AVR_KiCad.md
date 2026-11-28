---
title: Embedded AVR & KiCad — 5 projects, from an LED to a micro-kernel
tags:
  - github-analysis
  - embedded
  - avr
  - kicad
  - usb
  - c
created: 2026-11-28
related: "[[GitHub_Analysis]]"
---

# Embedded AVR & KiCad

> Cluster of 5 repos: avr-programmer, avr-lufa-dual-mcu-gamepad, Modular-pico-computer, ESP32-Dual-Mode-RC-Car, Acrylic-lamp. Traceable school origin: SE4 pair project (wiki `projets-se.plil.fr`, Gitea `2025_PSE_B2_mterrier_jramesh`). Common technical backbone: **ATmega16U2 + LUFA + libusb** (Atmel VID `0x03EB`, PID 0x2043/0x2044) — the 4 AVR repos share this base and duplicate the same `dev_handle.c`.

## Measurable trajectory (the key point)

1. **Jan 2026 — Acrylic-lamp**: Arduino-framework level (`FastLED`, `digitalRead`), zero registers.
2. **Jun 2026 — programmer + gamepad**: bare AVR C (ADC/UART/SPI registers), custom LUFA firmware, libusb host tool — full stack from silicon to PC.
3. **Nov 2026 — Modular-pico-computer**: scheduler with hand-written assembly context switch + 3-card PCB with custom KiCad footprints/symbols.

Each step adds one mastered abstraction layer: API → registers → USB → kernel → advanced CAD.

## 1. avr-programmer — full-stack ISP programmer

KiCad PCB (16U2, 4-wire ISP), LUFA firmware with raw endpoints, C/libusb host tool that parses an Intel HEX and flashes using **AVR910 page mode**.

**Hard evidence**
- Master SPI at register level: `avr-programmer/firmware/InOut/main.c:224` `SPCR = (1<<SPE)|(1<<MSTR)|(1<<SPR1)|(1<<SPR0)` → F_CPU/128 (slow but compatible with any target voltage, AVR400 style); `SPIF` flag polling then `SPDR` (`main.c:241`).
- AVR910 protocol written from memory: Enable Memory Access `0xAC 0x53 0x00 0x00` (`main.c:94-97,142-146,178-181,250-254`), 3×`0x30` signature (`main.c:184-199`), flash word read `0x20/0x28` (`main.c:148-167`), page write `0x40/0x48/0x4C` (`main.c:99-116`) — comments cite datasheet sections.
- Custom USB descriptors: one interface, EP1 OUT + EP2 IN size 8 (`firmware/InOut/Descriptors.h:10-13`).
- Dynamic target database: `CibleAVR {signature[3]; nom; taille_flash; taille_page}` — ATmega328P `0x1E950F`, 16U2 `0x1E9489`, ATtiny85 (`software/prog.c:11-26`).
- Minimal Intel HEX parser: `sscanf(line, ":%2x%4x%2x")`, byte→word `addr/2`, endian swap `(word&0xFF)<<8 | word>>8`, 5-byte packet `0x03|addrH|addrL|low|high` via `libusb_interrupt_transfer` (`software/flash_write.c:38-63`).
- Filtering a multiplexed endpoint: `do{…}while (r==0 && actual_length==1)` loops discard 1-byte "button" packets (`software/flash_read.c:37`).
- Root Makefile with argument hijack (`ifeq (write,$(firstword $(MAKECMDGOALS)))`) + `prog`/`minicom` targets (dfu-programmer).

**Decisions**: raw interrupt endpoints rather than CDC (latency/simplicity); a second LUFA firmware `VirtualSerial/` kept for serial debug — a "two-persona" device on the same chip.

**Known flaws (re-read in the code)**
- Real bug: `main.c:126` `PORTB = commande_PC` overwrites PB0–PB2 = SS/SCK/MOSI → can disturb the target during a LED command.
- Slow writes: one `0x4C` per 2 bytes + blocking `_delay_ms(5)` (`main.c:91,117`); no fuse bits, no checksum, HEX record types 0x02/0x04 unsupported.
- KiCad schematic symbol `ATmega8U2-A` vs README "16U2"; 0-byte `README.fr.md` despite the bilingual badge; binaries re-committed in Oct (`2026-10-11 backup`).

## 2. avr-lufa-dual-mcu-gamepad — an UNO as bidirectional HID gamepad

ATmega328P (joystick shield) → 3 UART bytes → 16U2 running a modified LUFA Joystick firmware → PC; PC → LED feedback via a vendor interface.

**Hard evidence**
- Bare ADC: `ADMUX=(1<<REFS0)` AVcc reference, /128 prescaler → 125 kHz justified in a comment; channel save via `ADMUX = (ADMUX & 0xF8) | channel` (`UART/read.c:42-62`).
- Compressed 3-byte protocol: 10-bit axis → 5 bits (`x_val >> 5`), tags in bits 7:6 (`0b00xxxxx` btn, `0b01` x, `0b10` y), decode `(byte>>6)&0b11` on the 16U2 side (`Joystick/Joystick.c:53-62`). A trace of engineering curiosity in the code: "no ASCII char has bit 7 → the Y status won't be viewable in minicom" (`read.c:130`).
- Bare UART: UBRR computed as `F_CPU/(16*BAUD)-1`, 8N1, `UDRE0` wait (`UART/uart.c:9-28`).
- Custom HID: axes 0–31 aligned with the 5-bit compression; 2 interfaces (Joystick + vendor `LED_OUT_EP`); `CALLBACK_HID_Device_CreateHIDReport` fed by UART globals (`Joystick.c:153-167`).
- **Choreographed master Makefile** (the cleverest in the cluster): `until lsusb | grep -q "03eb:2fef"` loops wait for DFU; chains 3 flashes — first restore the original CDC firmware *in order to* flash the 328P through the bootloader (`avrdude -c arduino -P /dev/ttyACM0 -b 115200`), then flash LUFA, then build the libusb tool.

**Flaws**: `Arduino-usbserial-uno.hex` needed by step 1 is missing from the repo (broken build for a third party); blocking LED per button (`read.c:136-166`); LUFA 210130 vendored wholesale (the project drowns in it, `# AJOUT` markers).

## 3. Modular-pico-computer — SE4: 3-MCU motherboard + cooperative micro-kernel

Motherboard (32U4 + 16U2 + AT90USB1287) + memory card (SPI Flash **AT45DB641E**) + network card (**ENC28J60** + MagJack J0011D21BNL); published **2026-11-28** (day of the analysis), already 2 hardware revisions V2.0→V2.1.

**The cluster's showpiece: a scheduler with a hand-written context switch**
- TCB = `{uint16_t sp; uint8_t stack[128]; void (*func)(void); TaskState state; uint16_t sleepTicks}`; `MAX_TASKS 4`, `TICK_PERIOD_MS 20` (`src/core/kernel.h:5-18`).
- Manual save/restore of the **32 AVR registers + SREG** in asm macros, including the mandatory `clr r1` (`kernel.h:26-101`).
- `ISR(TIMER1_COMPA_vect, ISR_NAKED)` that stores `SP`, calls `scheduler()`, restores `SP` and ends with `asm volatile("reti")` (`kernel.c:38-48`) — the `reti` of the ISR_NAKED "returns" into the task.
- Task bootstrapping by pushing the function address lo/hi then `SAVE_REGISTERS` (`kernel.c:60-69`): creating a fresh context from scratch — the hardest technique in the cluster.
- Timer1 CTC (`OCR1A = F_CPU/(1024*50)-1`), circular round-robin skipping `TASK_SLEEPING` tasks (`kernel.c:82-86`), `taskSleepMs` with `cli()/sei()` (`kernel.c:104-121`).
- CAD: **KiCad footprints and symbols created from scratch** (SOIC127P798X216-8N for the AT45DB, QFN-28, SSOP28, MagJack, crystal); hierarchical schematic (`mere.kicad_pcb` ≈ 208k lines, separate sheets 32U4/16U2/AT90USB); `PCB_design_checklist.pdf` = formalized method.
- Virtual test bench: `src/leds_wokwi.json` (Wokwi UNO + 4 LED scene) to test the kernel **without** the PCB; the code targets a test 328P (`src/Makefile: MCU=atmega328p`) while the hardware is 32U4/16U2/AT90USB.

**Flaws**: `taskSleepMs` busy-waits (spin); `MAX_TASKS=4` with no guard (silent overflow on the 5th call); `src/drivers/spi.c` and `tasks.h` are **empty** — memory and network cards have no driver yet; binaries committed at import then removed the same day in the commit `traducing code to english` (FR→EN comment translation underway → repo mid-"showpiece" transformation).

## 4. ESP32-Dual-Mode-RC-Car — ⚠️ declarative repo, code never published

`git ls-files` = README/LICENSE/.gitignore only; 3 commits on 2026-06-06, and the history never shows code being deleted. The README advertises Wi-Fi/WebSockets/gyro + nRF24L01 fallback + FreeRTOS, but **the roadmap is 100 % unchecked**.

> [!warning] Do not count as a demonstrable skill
> Treat this repo as an *architecture intention* (the multicore FreeRTOS plan conceptually anticipates the pico-computer scheduler), not as evidence. Re-check on GitHub later.

## 5. Acrylic-lamp — the fab-lab counterpart

Arduino Nano + FastLED (6 WS2812B) + encoder + 2 buttons; Trotec-engraved PMMA (60 %/60, JobControl), Prusa Core One enclosure.

- Clean firmware for a `.ino`: edge-triggered debounce + `millis()` without `delay()` (`src/code/code.ino:22-24,74-89`); varied FastLED animations (`beatsin8`+`nscale8`, `triwave8`, `fill_rainbow`, `EVERY_N_MILLISECONDS(200)`).
- The cluster's richest **non-code** skills: real laser parameters, image linearization (icoloring.ai) + Inkscape vectorization, WS2812 soldering notes, credits to Fabrique Fabricarium Polytech Lille, supplier traceability.
- Level-dating flaws: incomplete quadrature decoding (1 edge out of 2), `nbAnimation = 5; // Need to be changed…`, prose wiring without a schematic, doc/code drift ("K2000" advertised vs coded ping-pong).

## Technical signature and growth axes

- **Signature**: homemade tagged-byte protocols (programmer's 0x01–0x04; gamepad's bits 7:6) and genuine cross-repo reuse (`dev_handle.c` near-duplicate, `kbhit()` credited from the school Gitea).
- **Habits still under construction** (across all 5 repos): bulk "school project" imports, committed binaries, unmasked hardware side effects (PORTB), `_delay_ms`/spin-waits, ghost files (empty SPI, missing hex), doc/code drift. This is the cluster's clearest improvement axis — see [[Skills_Synthesis]].

## Links

- [[Polytech/S6/Prog SE/Prog SE|Prog SE]] (Programmation Systèmes Embarqués, S6) — course behind the AVR projects; Gitea origin of the SE4 projects; [[poly_gen_Graphviz]] — the SE track also maintains poly_gen.
- Servos ↔ robotics: [[Robotics_SO-ARM101_LeRobot]]; identical `PROGRAMMER=arduino /dev/ttyACM0` Makefile from the gamepad to the pico-computer.
- Shared C tooling: [[Programming/C/Build_and_Debug/Makefile]], [[Programming/C/Build_and_Debug/gdb_Debugging]].
- Index: [[GitHub_Analysis]].
