---
tags:
  - embedded
  - avr
  - usb
  - protocol
  - c
created: 2026-12-01
---
# LUFA HID Devices and a 3-Byte Tagged UART Protocol

An ATmega328P reading a joystick shield, talking to an ATmega16U2 running a modified **LUFA** HID-firmware, and finally to a PC — the full chain from analog pins to a Windows/Linux gamepad, with a deliberately minimal binary protocol on the internal link.

## Architecture

```mermaid
flowchart LR
    A[Joystick shield: 2 axes + buttons] --> B[ATmega328P<br/>bare ADC + UART]
    B -- "3 tagged bytes @ UART" --> C[ATmega16U2<br/>LUFA HID firmware]
    C -- "EP2 IN HID report" --> D[PC /dev/input/js0 → SDL2]
    D -- "EP1 OUT vendor cmd" --> C
    C -- "LED feedback" --> B
```

## Bare-metal ADC and UART on the 328P

- `ADMUX = (1 << REFS0)` → AVcc reference; prescaler `/128` → ADC clock 125 kHz at 16 MHz, inside the 10-bit accuracy window (justified in a code comment); channel select without destroying the reference bits: `ADMUX = (ADMUX & 0xF8) | channel` (`UART/read.c:42-62`).
- UART: `UBRR = F_CPU/(16*BAUD) - 1`, 8N1, transmit wait on `UDRE0` (`UART/uart.c:9-28`).

## The tagged-byte protocol (the design core)

A 10-bit axis doesn't fit one byte, and a header-per-packet wastes the link — so the tag rides in the top bits:

| Byte | Bits 7:6 (tag) | Payload |
| --- | --- | --- |
| Buttons | `0b00` | button bitmap |
| X axis | `0b01` | `x_val >> 5` → 5 bits |
| Y axis | `0b10` | `y_val >> 5` → 5 bits |

Decode on the 16U2 side: `(byte >> 6) & 0b11` selects the payload lane (`Joystick/Joystick.c:53-62`). The lossy `>>5` compression is *coherent by design*: the HID report advertises axes in 0–31, so no rescaling happens twice anywhere in the chain — dead-zone and resolution alignment were chosen once, at the ADC.

> [!tip] A trace of systems thinking in the code
> Comment in `read.c:130`: *"aucun caractère ASCII n'a le bit 7 → le statut Y ne sera pas visible dans minicom"* — the tag byte is intentionally outside printable ASCII, which makes protocol frames invisible in a terminal and is used as a deliberate debugging signal.

## LUFA side: descriptors and HID report callback

- Two interfaces: standard Joystick HID + a vendor control interface (PC → LED feedback through `LED_OUT_EP`).
- The report is assembled live in `CALLBACK_HID_Device_CreateHIDReport` from the UART globals (`Joystick.c:153-167`) — no polling loop, the report is built at IN-token time.

## Applied in

- **`avr-lufa-dual-mcu-gamepad`** (github.com/mot-prog/avr-lufa-dual-mcu-gamepad): an UNO-shaped board re-flashed into a bidirectional HID gamepad. The host side of this chain is consumed by [[Programming/C/SDL2_Raw_Joystick_vs_GameController]]; the DFU flashing choreography to get there is [[Embedded_Systems/ATmega16U2_USB_Bridge_DFU_Flash_Choreography]]. Same endpoint style as [[Embedded_Systems/AVR_SPI_ISP_Register_Level_Protocol]].
