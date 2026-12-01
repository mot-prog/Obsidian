---
tags:
  - c
  - sdl2
  - input
  - linux
created: 2026-12-01
---
# SDL2 Raw Joystick Layer vs the GameController Abstraction

SDL2 exposes two gamepad APIs: the high-level **SDL_GameController** (semantic buttons/axes, remapped through a big community database) and the low-level **SDL_Joystick** (raw axis and button indices, no mapping, no vendor knowledge). I deliberately used the raw layer — because my gamepad was *my own* HID device, absent from any mapping database.

## What the raw layer gives (and costs)

- `SDL_JoystickOpen(0)` opens device index 0 — on Linux that maps to the kernel joystick char device `/dev/input/js0` (commented as such in the code, plus the warning *"CHANGER EN FONCTION DE CE QUE RENVOIT LE JOY"*, `jeu.c:41`).
- No `A`/`B` semantics: buttons are hand-mapped constants (`global.h:44-48`); axes are raw `int16` in $[-32767, 32767]$.

## Dead zone and scaling (the arithmetic that matters)

The joystick shield + my LUFA pad are noisy near center, so a dead zone is applied before scaling (`fonctions.c:128-201`):

$$
d_x =
\begin{cases}
0 & \lvert a_x \rvert < 8000 \\
a_x \cdot \dfrac{\text{VITESSE}}{32767} & \text{otherwise}
\end{cases}
$$

implemented as: `if (abs(axe_x) > 8000) déplacement_x = axe_x * VITESSE / 32767;` — integer division by the raw max keeps the mapping linear in device units instead of introducing a second magic constant. Fire-rate control uses a static counter trick: `static int dernier_tir = -CADENCE_DE_TIRE` so the first shot is instant. A dedicated "gamepad absent" screen handles `SDL_JoystickNumAxes == 0` instead of crashing (`jeu.c:29`).

## The Linux input chain underneath

```
HID driver (hid-core) → input core → /dev/input/eventX, jsX → SDL_Joystick → app
```

Which is why the loop closes end-to-end: my homemade [[Embedded_Systems/LUFA_HID_and_Tagged_Byte_Protocols|LUFA HID gamepad]] enumerates as a standard HID device, the kernel gives it a `js0`, and this exact SDL_Joystick code consumes its 0–31 axis reports — same period (June 2026), same machine, firmware and application written by the same person.

## Applied in

- **`SpaceInvaders`** (github.com/mot-prog/SpaceInvaders, `jeu.c:41`, `fonctions.c:128-201`) — input layer of a C/SDL2 game; paired device: **`avr-lufa-dual-mcu-gamepad`**.
