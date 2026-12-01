---
tags:
  - electronique
  - kicad
  - pcb
  - signal-integrity
created: 2026-12-01
---
# KiCad Routing Rules I Imposed on a 3-Board AVR Design (USB, Ethernet, Crystal)

Design rules I defined and applied while routing my SE4 modular computer: a motherboard (ATmega32U4 + ATmega16U2 + AT90USB1287), a memory card (SPI Flash AT45DB641E) and a network card (ENC28J60 + MagJack J0011D21BNL) — hierarchical schematics, a ≈200k-line `mere.kicad_pcb`, and **custom footprints/symbols drawn from datasheets** (SOIC127P798X216-8N for the AT45DB, QFN-28, SSOP28, MagJack, crystal). Two hardware revisions shipped (V2.0 → V2.1). The rules below are the ones I wrote into my design checklist (`Kicad/PCB_design_checklist.pdf`) and enforced in the layout.

## Signal-specific constraints

| Signal | Spec impedance | Rule applied on my board |
| --- | --- | --- |
| USB FS D+/D− | $Z_{diff} \approx 90\ \Omega$ | tightly coupled pair, length-matched, routed over a **continuous GND reference**, symmetric return-stitch vias when layer change is unavoidable |
| Ethernet TX/RX pairs (ENC28J60 → MagJack) | $Z_{diff} \approx 100\ \Omega$ | coupled pairs, copper **keep-out under the MagJack magnetics** (transformer isolation + common-mode noise), pair-to-pair spacing ≥ 2× track width |
| Crystal (oscillator) | — | load caps immediately at the pins, **GND guard ring** around the oscillator area, no trace crossing under it — per Microchip AN2519 / AVR040 guidance |
| SPI bus (flash card) | — | **no wires under the SPI bus** on adjacent layers (20 MHz crosstalk into sensitive analog/USB regions) |
| Every VCC pin | — | 100 nF decoupling in the closest via to the pin, dedicated ground return via next to it |

## Why these rules, not generic ones

- The USB pair is *the* clock-critical path of the design (the 16U2/32U4 run USB at 12 Mbps full-speed; bit timing is tight) — a reference-plane split under D+/D− changes $Z_{diff}$ and returns current around the split, which is exactly the failure mode I was designing out.
- Ethernet magnitudeics sit at the board edge; the keep-out rectangle under the MagJack is a datasheet requirement I translated into a KiCad keepout zone rather than eyeballing clearance.
- The crystal guard ring exists because the SE4 predecessor boards showed oscillator startup marginality; AN2519 gives the layout recipe, I applied it verbatim.

## Method as much as rules

The checklist PDF turns these constraints into a pass/fail sequence applied before every DRC run — the reusable skill is not one rule but the *systematic audit* of differential pairs, references and decoupling before fab submission. Custom footprints were verified against datasheet dimension tables (land pattern + courtyard) before first use.

## Applied in

- **`Modular-pico-computer`** → `Kicad/carte_mere`, `Kicad/carte_memoire`, `Kicad/Carte_reseaux` (github.com/mot-prog/Modular-pico-computer, published 2026-11-28, SE4 pair project with J. Ramesh). Firmware side of the same board: [[Embedded_Systems/AVR_Cooperative_Kernel_Context_Switch]].
