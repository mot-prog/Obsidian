---
tags:
  - dsp
  - fft
  - windowing
  - signal-processing
created: 2026-12-06
---
# Windowing metrics: main-lobe width, scalloping loss, ENBW

Distilled rules (full exercise write-up lives in the school repo `ex4.5_windowing/win_explain.md`).

## Comparing windows: three parameters

Null-to-null main-lobe **width**, peak sidelobe level (PSLL), ENBW. Width is measured at the **base** (first two zeros of the lobe), not at the top — at the top all windows look equally wide. Measured (N=256, Δf=1 Hz): Rect 2.0 Hz, Hann 4.0, Hamming 4.0, Blackman 6.0, Kaiser β=10 6.7 Hz; PSLL: Rect −13.3 dB, Hamming −42.7 dB.

## Scalloping loss

A tone at 20.5 Hz falls between FFT bins 20/21. Coherent-gain normalization (÷Σw) puts the lobe top at 0 dB, but the FFT samples the lobe **flank** → readings −3.8 dB (Rect) … −1.0 dB (Kaiser). On-bin tones read 0 dB.

## ENBW — the N factor is a common bug

$$ENBW = \frac{N\sum w^2}{\left(\sum w\right)^2}$$

**The factor N is frequently dropped — the formula without N is wrong** (actually hit in-session). White-noise floor rises by exactly $10\log_{10}(ENBW)$: Hann ENBW 1.51 bins → floor +1.73 dB measured vs +1.78 theory; Blackman +2.40 vs +2.39.

## Two different zero paddings

- Zeros at the **END** = finer frequency *display* grid (scalloping disappears from the readout, no new information).
- Zeros **BETWEEN** samples = upsampling ×U (U = the `n mod U` factor; inserts U−1 zeros per gap — course notation "M = zeros inserted" contradicts its own formula) → spectrum compressed to 0…fs/(2U) with U−1 image copies. Interpolation = insert zeros then low-pass with gain U, cutoff fs/(2U). A filtered resample matches the original at original instants to 0.4% because a non-periodic tone's leakage skirt extends above the brick-wall cutoff — real effect, not artifact.

## Welch from scratch

Matches scipy only with the **periodic** Hann: `np.hanning(M+1)[:-1]`.

Python env note: on this machine `pip install` needs a repo-local venv — [[Programming/Python/Environment/Repairing_a_Broken_Python_venv_using_uv]].

> Source: DSH conversation "Windowing Exercise Markdown Update" (2026-11-20)
