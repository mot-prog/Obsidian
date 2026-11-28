---
title: Robotics SO-ARM101 & LeRobot — what I learned
tags:
  - github-analysis
  - robotics
  - machine-learning
  - lerobot
  - 3d-printing
created: 2026-11-28
related: "[[GitHub_Analysis]]"
---
# Robotics SO-ARM101 & LeRobot

> Repo: [mot-prog/SO-ARM101-SoftGripper](https://github.com/mot-prog/SO-ARM101-SoftGripper) — 87 commits (2026-03-21 → 2026-08-05), ~3,000 LOC. Activity peaks: 28 commits in June, 47 in July → the core is a summer research internship/project. It is the densest project on my GitHub by commit volume and documentation.

## The project in one sentence

Evaluating robotic manipulation on the open-source **SO-101** arm (leader/follower teleoperation, Feetech STS3215 servos) by comparing **rigid grippers (PLA)** to **soft TPU grippers** cut with **IceSL**, using imitation and VLA policies trained through **Hugging Face LeRobot** (ACT, SmolVLA, Pi05).

## What I demonstrated / learned

### 1. ML policy benchmarks with explicit trade-off decisions
`exp/policies/README.md` contains a real architecture trade-off table:

| Policy | Type | Size | Measured finding |
| --- | --- | --- | --- |
| ACT (Action Chunking with Transformers) | Imitation learning | ~50M params | converges in 2–3 h / 100 episodes on an RTX 3070 8 GB, inference 10–30 Hz |
| SmolVLA | VLA | ~500M params | smoother trajectories, visual loop (corrects mid-air if the target moves) |
| PI05 (Libero) | VLA | ~4B params | on 24 GB VRAM → batch B=1, ~3 Hz latency = bottleneck |

- Traced engineering decision: **ACT chosen as the primary policy** for the quantitative rigid-vs-soft comparison because it retrains fast; VLAs kept exploratory.
- SmolVLA checkpoints evaluated at 8k/16k/30k steps; ACT tested single-camera, **bi-camera (D405 top-down + wrist)** and with an extended rollout (+180 episodes) on the mannequin/endoscope task.
- Advanced concepts documented: **RA-BC** (Reward-Aware Behavior Cloning), **SARM** annotations, reward models, RL (`docs/03_Machine_Learning/03_Reward_models.md`, `04_Reinforcement_learning.md`).

### 2. Low-level understanding of servos and kinematics
`src/scripts_to_understand_low_level/`: scripts written in week one on a SO-ARM100 to understand what LeRobot does internally — `extend_z_axis.py`, `fix_motor.py`, `move_graphique.py`, `positions.py`, `test_motor.py`, `try_pick_up.py`, `robot_config.py`. The folder README explicitly warns that they touch lerobot internals and bypass guardrails (calibration) → understanding motor limits and angles, not just the API.

### 3. Mechanical design & fabrication
- `cad/`: 38 STL + STEP + SLDPRT + 2 Blender files — **RealSense D405 wrist mount**, endoscope holder, rigid jaws, parallel gripper, **TPU grippers** (air-band and lattice).
- **Anisotropic TPU 95A cutting with IceSL**: custom Lua scripts (`src/Script_LUA_IceSL/script_gripper.lua`) — not just "slice it in Cura".
- Frozen 3-gripper comparison experiment in `exp/rigid_vs_soft/README.md` (table Rigid PLA / Air-band TPU / Lattice TPU with photos) and reference task `press_blue_printed_cube.md`.

### 4. Research method (direct echo of the S7 IR course)
- `docs/00_Management/`: `Objectifs.md`, `GUIDE_SO-ARM100.md`, **weekly logbook** (weeks 05→08, commits `docs : journal_05`… `semaine_08`).
- `docs/Project_Status_and_Tips.md`: checked/unchecked roadmap, **owned and written-up negative results** ("Train on a multitask merge dataset (bad results)"). The project skeleton (docs 00→03 + exp + src separated) reads like a structured research report — consistent with the [[Polytech/S7/IR/notes|IR]] course.

### 5. Complete camera chain
Bi-camera setup: RealSense D405 (RGB-D) + endoscope supercamera; automation of the geek endoscope (commit 2026-07-31 "automatisation de l'utilisation de la camera geek", `src/learning/geek_relay.py`), camera-based capture/teleoperation (`src/lerobot_scripts/teleop_with_cameras.py`).

## What is still open (to pick back up)

- [ ] The soft-vs-rigid comparison study is **not quantified** (no multi-task success rate) — the roadmap itself admits it.
- [ ] The **D405 depth channel is unused** for fine-tuning a model (unchecked roadmap item).
- [ ] Parametric optimization of the TPU fingers (geometry, density, durometer) untouched; no tactile sensors integrated.
- [ ] Multi-task: the merged dataset failed → "how to merge tasks without drift" remains an open question.

## Links

- Followed parent repos: [TheRobotStudio/SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100) (starred 2026-11-26) and [huggingface/lerobot](https://github.com/huggingface/lerobot).
- Installation documented on **Manjaro** (`docs/02_Software_and_Tools/Installation_Manjaro.md`).
- Natural embedded follow-up: STS3215 servos are serial MCUs — echo with [[Embedded_AVR_KiCad]].
- Analysis index: [[GitHub_Analysis]].
