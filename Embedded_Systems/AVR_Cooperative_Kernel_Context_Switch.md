---
tags:
  - embedded
  - avr
  - c
  - assembly
  - os
created: 2026-12-01
---
# A Cooperative Micro-Kernel on AVR: Hand-Written Context Switch

A round-robin task scheduler for AVR MCUs where the context switch is not provided by any compiler or OS — it is written in inline assembly, exploiting exactly how the AVR interrupt prologue works.

## Task control block and tick

```c
typedef struct {
    uint16_t sp;            // saved stack pointer
    uint8_t  stack[128];    // per-task stack, statically allocated
    void (*func)(void);
    TaskState state;
    uint16_t sleepTicks;
} TCB;                      // kernel.h:5-18 — MAX_TASKS 4, TICK_PERIOD_MS 20
```

Timer1 in CTC mode generates the scheduler tick: `OCR1A = F_CPU/(1024*50) - 1` (20 ms with /1024 prescaler).

## The switch itself

The AVR hardware saves only the return address (2–3 bytes) on interrupt entry — registers are saved by the compiler's ISR prologue. With `ISR_NAKED` that prologue is suppressed, so the ISR *is* the context switch (schematically, `kernel.c:38-48`):

```c
ISR(TIMER1_COMPA_vect, ISR_NAKED) {
    SAVE_REGISTERS();      // asm macro: push r0..r31 + in/out SREG
    tcb[current].sp = SP;  // park current task's stack
    scheduler();           // pick next task, load its sp into SP
    RESTORE_REGISTERS();   // pop the NEW task's register frame
    asm volatile("reti");  // pops the return address of the NEW task
}
```

- All **32 general registers + SREG** are pushed/popped by hand; `clr r1` is mandatory because the C ABI requires `r1 == 0` after the restore.
- `reti` at the end of a naked ISR doesn't "return to the interrupted task" — after the SP swap it *returns into a different task*. This is the whole trick.

## Bootstrapping a task from nothing

A fresh task has no interrupted frame to return to — so one is *forged*: push the task function's address (low, high), then run `SAVE_REGISTERS()` to build the rest of the frame (`kernel.c:60-69`). The first scheduler switch into that task then "returns" into `func()` as if it had been interrupted mid-run. This is the hardest low-level technique I have implemented.

Scheduling policy: circular round-robin skipping `TASK_SLEEPING` tasks (`kernel.c:82-86`); `taskSleepMs` with `cli()/sei()` critical sections (`kernel.c:104-121`).

## Known flaws (found by re-reading my own code)

- `taskSleepMs` **busy-waits** — a sleeping task still burns CPU; a proper idle hook is missing.
- `MAX_TASKS = 4` with **no guard**: a 5th `taskCreate()` silently overflows the TCB array.
- Drivers `src/drivers/spi.c` and `tasks.h` are empty → the SPI flash and ENC28J60 network cards are not yet driven.

## Validation without hardware

The kernel was iterated on a **Wokwi virtual bench** (`src/leds_wokwi.json`, UNO + 4 LEDs): the `Makefile` deliberately targets `MCU=atmega328p` for tests while the real board is 32U4/16U2/AT90USB1287 — the scheduling layer is MCU-agnostic, only the tick math changes.

## Applied in

- **`Modular-pico-computer`** (SE4 pair project, github.com/mot-prog/Modular-pico-computer), `src/core/kernel.c`/`kernel.h`. Board-level design in [[Electronique/KiCad_High_Speed_Routing_Rules_Differential_Pairs]].
