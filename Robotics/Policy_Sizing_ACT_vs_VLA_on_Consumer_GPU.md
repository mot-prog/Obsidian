---
tags:
  - robotics
  - machine-learning
  - imitation-learning
  - gpu
created: 2026-12-01
---
# Sizing Robot Policies: ACT vs VLA on a Consumer GPU

Robot learning policy choice is a **hardware budget problem**: parameter count drives training time, VRAM, and inference frequency — and inference frequency *is* control-loop quality. I measured three policies on the SO-101 arm and wrote the trade-off into `exp/policies/README.md`.

## Measured on my hardware (RTX 3070 8 GB, plus a 24 GB machine for the big model)

| Policy | Family | Size | Measured behaviour |
| --- | --- | --- | --- |
| **ACT** (Action Chunking with Transformers) | imitation | ~50 M | converges in **2–3 h / 100 episodes** on the 3070; inference **10–30 Hz** |
| SmolVLA | VLA | ~500 M | smoother trajectories, genuine visual closed-loop (corrects mid-air when the target moves) |
| PI05 (Libero) | VLA | ~4 B | on 24 GB → batch $B=1$, **~3 Hz** → latency becomes the bottleneck |

The VRAM wall is arithmetic: fp32 weights alone are $4\times10^9 \times 4\ \text{B} \approx 16\ \text{GB}$ before activations — on any normal GPU the 4 B model can only run one sample at a time, which caps the control rate.

## Why ACT became the primary policy

- **Retraining speed**: the rigid-vs-soft gripper comparison needs the *same* policy retrained per condition; 2–3 h per run makes that loop feasible, VLA fine-tunes do not.
- **Action chunking** (predict a whole sequence of future actions per forward pass) recovers effective control rate even at modest inference Hz, and mitigates compounding error vs step-by-step policies.
- VLAs kept **exploratory**: checkpoint sweep at 8k/16k/30k steps to watch trajectory smoothing appear, without betting the study on them.

## Documented for later (not yet used)

Reward-Aware Behavior Cloning (**RA-BC**), **SARM** preference annotations, reward models and RL were researched and written up (`docs/03_Machine_Learning/03_Reward_models.md`, `04_Reinforcement_learning.md`) as the upgrade path beyond vanilla behaviour cloning.

## Applied in

- **`SO-ARM101-SoftGripper`** → `exp/policies/` (github.com/mot-prog/SO-ARM101-SoftGripper). The data/eval pipeline feeding these trainings: [[Robotics/LeRobot_Data_Collection_and_Evaluation_Loop]].
