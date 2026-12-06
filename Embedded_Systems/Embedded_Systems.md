---
tags:
  - embedded
  - avr
  - index
created: 2026-12-01
---
# Embedded Systems

Firmware notes for microcontroller projects I designed and debugged myself: register-level AVR programming, LUFA USB stacks, custom binary protocols over UART, and a hand-written cooperative kernel. Source projects: `avr-programmer`, `avr-lufa-dual-mcu-gamepad`, `Modular-pico-computer` (SE4 pair project, course origin: [[Polytech/S6/Prog SE/Prog SE|Prog SE — Programmation Systèmes Embarqués, S6]]).

> [!info] Scope
> USB fundamentals (classes, endpoints, `lsusb`, libusb call order) are already covered in [[Systems_and_Security/Linux/System_and_Hardware/USB|USB.md]] — the notes here only complement it with the device/firmware side.

%% Begin Waypoint %%
- [[AVR_SPI_ISP_Register_Level_Protocol]]
- [[AVR_Cooperative_Kernel_Context_Switch]]
- [[ATmega16U2_USB_Bridge_DFU_Flash_Choreography]]
- [[LUFA_HID_and_Tagged_Byte_Protocols]]

%% End Waypoint %%

- Related domains: [[Programming/C/C]] (C tooling), [[Robotics/Robotics]] (Feetech servos are serial-bus MCUs — same mindset), [[Electronique/Electronique]] (PCB rules for these designs).

> [!warning] ESP32-Dual-Mode-RC-Car is README-only
> `git ls-files` on that repo shows only README/LICENSE/.gitignore — **no code is published**. The WebSocket/gyro UI, nRF24L01 link and FreeRTOS tasks are described in the README but absent from the repo (relevant for CV/resume claims).

Analysis technique for public repos: clone read-only to a scratch dir (`.dsh/gha/clones/<repo>`), per-repo history via `git log --stat --format='%as %s'`.

> Source: DSH conversation "GitHub Analysis to Obsidian Vault" (2026-11-28)
