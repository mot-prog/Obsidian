---
tags:
  - embedded
  - avr
  - usb
  - dfu
  - debugging
created: 2026-12-01
---
# Reflashing an UNO-class Board: the ATmega16U2 DFU/CDC Chicken-and-Egg

On Arduino-UNO-class boards the USB connector is wired to an **ATmega16U2** (Atmel VID `0x03EB`) acting as a USB↔UART bridge; the main ATmega328P has no USB at all — it is flashed through its **Optiboot bootloader** hanging on that bridge's serial port (`avrdude -c arduino -P /dev/ttyACM0 -b 115200`). Replace the bridge firmware and you destroy the very path used to flash the main MCU. Recovering requires a scripted 3-stage choreography.

## The mechanism

- **DFU mode**: the 16U2 bootloader enumerates as `03eb:2fef`; `dfu-programmer` (or Atmel FLIP) can then erase/flash the bridge itself. Entering DFU is a hardware pulse on the ICSP pads (`dfu-programmer atmega16u2 start`).
- **CDC-ACM mode**: the *stock* Arduino bridge firmware exposes `/dev/ttyACM0`. Without it, `avrdude -c arduino` cannot reach the 328P.
- A custom HID firmware (e.g. LUFA Joystick, see [[Embedded_Systems/LUFA_HID_and_Tagged_Byte_Protocols]]) removes the serial interface → the 328P becomes unreachable.

## The choreography (root `Makefile`, `avr-lufa-dual-mcu-gamepad`)

```make
# 1. wait until the board is in DFU mode
until lsusb | grep -q "03eb:2fef"; do sleep 1; done
# 2. restore the STOCK CDC bridge firmware first
dfu-programmer atmega16u2 erase
dfu-programmer atmega16u2 flash Arduino-usbserial-uno.hex
dfu-programmer atmega16u2 reset
# 3. now the 328P is reachable through the bootloader
avrdude -c arduino -P /dev/ttyACM0 -b 115200 -U flash:w:sketch.hex
# 4. back to DFU, finally flash the custom LUFA firmware
```

The ordering is the actual discovery: the stock firmware is flashed **on purpose, as an intermediate step**, solely to re-open the bootloader path — it is then overwritten by the custom firmware. Blocking waits are expressed as `until lsusb | grep …` loops instead of fragile `sleep`s, because USB re-enumeration timing is nondeterministic.

## Failure modes found the hard way

- The repo referenced `Arduino-usbserial-uno.hex` but never committed it → step 1-2 break for anyone else (lesson: vendor artifacts are build inputs, they belong in the repo).
- Same `03eb` VID is shared by DFU (`2fef`) and LUFA demos (`2043/2044`) — grepping only the VID mis-identifies the board state; match the full `vid:pid`.

## Applied in

- **`avr-lufa-dual-mcu-gamepad`** root `Makefile` (the most engineered build script of my AVR cluster), and the `prog`/`minicom` targets of **`avr-programmer`** which use the same `dfu-programmer` flow. USB background: [[Systems_and_Security/Linux/System_and_Hardware/USB]].
