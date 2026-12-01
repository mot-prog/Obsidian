---
tags:
  - embedded
  - avr
  - spi
  - usb
  - c
created: 2026-12-01
---
# AVR ISP Programming at Register Level (SPI + AVR910)

How an AVR microcontroller can flash another AVR over the 4-wire ISP bus (SCK, MOSI, MISO, /RESET) without any off-the-shelf programmer: the programmer MCU becomes a bit-exact SPI master, and the PC sends it AVR910-style commands built from the datasheet command tables.

## SPI master, no library

The programmer firmware configures the SPI peripheral directly (`avr-programmer/firmware/InOut/main.c:224`):

```c
SPCR = (1 << SPE) | (1 << MSTR) | (1 << SPR1) | (1 << SPR0); // F_CPU/128
```

- `SPR1:SPR0 = 11` → clock prescaler 128 → **125 kHz** at $F_{CPU}=16\ \text{MHz}$. Slow on purpose: ISP must stay compatible with targets running at lower supply voltage (AVR400-style safety margin — max SCK scales with target VCC).
- Transfer = write `SPDR`, poll `SPSR & (1<<SPIF)`, read `SPDR` back (`main.c:241`).

## The AVR910 command set (serial ISP)

Written from the datasheet, with the sections cited in comments:

| Function | Command bytes | Evidence |
| --- | --- | --- |
| Enable memory access | `0xAC 0x53 0x00 0x00` | `main.c:94-97,142-146,178-181` |
| Chip erase | `0xAC …` (same family) | `main.c:250-254` |
| Read signature | `0x30` × 3 | `main.c:184-199` |
| Read flash word | `0x20` (low) / `0x28` (high) | `main.c:148-167` |
| Page write | `0x40` addr low, `0x48` addr high, `0x4C` write | `main.c:99-116` |

A dynamic target database maps the 3-byte signature to a `CibleAVR {signature[3]; nom; taille_flash; taille_page}` record — ATmega328P = `0x1E950F`, ATmega16U2 = `0x1E9489`, ATtiny85 (`software/prog.c:11-26`).

## Host side: Intel HEX → USB → SPI

The PC tool parses an Intel HEX file and streams flash words over USB (custom vendor class, one interface, EP1 OUT + EP2 IN, size 8 — `Descriptors.h:10-13`):

- parse: `sscanf(line, ":%2x%4x%2x")` (count, address, type) — `software/flash_write.c:38-63`;
- AVR flash is addressed in **words**: byte address → `addr/2`, and the data bytes are swapped `(word & 0xFF) << 8 | word >> 8` to AVR endianness;
- packet: `0x03 | addrH | addrL | low | high` sent via `libusb_interrupt_transfer`.

```mermaid
sequenceDiagram
    participant PC as libusb host tool
    participant U as Programmer MCU (LUFA, EP1 OUT/EP2 IN)
    participant T as Target AVR (ISP)
    PC->>U: 0xAC 0x53 (enable), chip erase
    PC->>U: 0x30 0x30 0x30 (signature)
    U->>T: SPI byte-exchange
    PC->>U: 0x40/0x48 set page addr, 0x4C write
    U->>T: SPI page write (self-timed)
```

## Debug findings baked into the design

- **Endpoint multiplexing**: the same EP2 IN carries flash bytes *and* 1-byte button reports — the reader must discard them: `do { … } while (r == 0 && actual_length == 1)` (`software/flash_read.c:37`).
- **Real bug found on re-read**: `main.c:126` `PORTB = commande_PC` overwrites PB0–PB2, which are exactly SS/SCK/MOSI on the 328P → a LED command can silently disturb the target mid-flash. Lesson: never touch a whole port when pins are bus-signals.
- Accepted slowness: one `0x4C` per 2 bytes + `_delay_ms(5)` (`main.c:91,117`); fuse bits and HEX record types 0x02/0x04 unsupported.

## Applied in

- **`avr-programmer`** (github.com/mot-prog/avr-programmer): full-stack ISP programmer — KiCad PCB around an ATmega16U2, LUFA firmware with raw endpoints, libusb host tool; see [[Embedded_Systems/Embedded_Systems|Embedded Systems index]] and the USB background in [[Systems_and_Security/Linux/System_and_Hardware/USB]].
