---
tags:
  - robotics
  - machine-learning
  - lerobot
  - experimental-method
created: 2026-12-01
---
# LeRobot From the Inside: Data Collection, Negative Results, Frozen Evaluation Tasks

Six months on the SO-101 arm (leader/follower teleoperation, Feetech STS3215 servos) taught the LeRobot pipeline *below its API*: what the library does to servos, how episode quality gates everything, and how to run a comparison that stays honest.

## Deliberate low-level week one

Before touching training, I wrote scripts driving the servos and kinematics directly (`src/scripts_to_understand_low_level/`): `extend_z_axis.py`, `fix_motor.py`, `move_graphique.py`, `positions.py`, `test_motor.py`, `robot_config.py`. The folder README states plainly that they touch LeRobot internals and **bypass the calibration guardrails** — that was the point: learn the joint limits, angle conventions and torque behaviour instead of trusting the abstraction.

## Data collection and its failure modes

- Teleop episodes recorded via LeRobot with a **bi-camera rig**: RealSense D405 top-down + wrist camera (3D-printed D405 mount in `cad/`), plus an automated endoscope camera (`src/learning/geek_relay.py`).
- Owned negative result (written into the roadmap, not hidden): **merging several tasks into one dataset trained badly** — task interference; "how to merge tasks without drift" is recorded as an open question rather than papered over.
- Checkpoint sweeps (SmolVLA at 8k/16k/30k steps) to separate "needs more training" from "wrong architecture" verdicts.

## A frozen reference task

All comparisons run the same task definition, `exp/rigid_vs_soft/press_blue_printed_cube.md`, against **three grippers**: rigid PLA jaws, air-band TPU, lattice TPU. The soft fingers are not FDM-sliced but **anisotropic TPU 95A cut on an IceSL**, with custom Lua cutting scripts (`src/Script_LUA_IceSL/script_gripper.lua`) — geometry and anisotropy are design parameters, not slicer settings.

## Research scaffolding

`docs/00_Management/` holds objectives, guide, and a **weekly logbook (weeks 05→08)**; `docs/Project_Status_and_Tips.md` keeps the checked/unchecked roadmap with explicit negatives. The docs/exp/src separation follows the [[Polytech/S7/IR/notes|IR course]] structure — the repo reads as a research report, not a script dump.

Still open (self-declared): the rigid-vs-soft study lacks quantified success rates; the D405 **depth channel is unused**; finger geometry optimization untouched.

## Applied in

- **`SO-ARM101-SoftGripper`** (github.com/mot-prog/SO-ARM101-SoftGripper): 87 commits 2026-03-21 → 2026-08-05, ~3 000 LOC + full docs tree. Policy training budgeting: [[Robotics/Policy_Sizing_ACT_vs_VLA_on_Consumer_GPU]].
