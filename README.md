# Tactile-Aware Robot-to-Human Handover

This repository contains the software and experimental plan for a robotics thesis on predicting when a robot can safely release an object during a human-robot handover.

The central research question is:

> Can temporal tactile information indicate when a human is ready to receive an object and when robot release is safe?

The thesis extends arXiv 2502.17834 (force-aware grip release, without a proper robotic gripper) to a real parallel gripper: a UFactory xArm 850 with a Robotiq FT 300-S wrist force/torque sensor and a Robotiq 2F-140 gripper, with one finger carrying a **GelSight Mini** on a 3D-printed adapter (the other finger stays stock). Release is learned from GelSight Mini tactile data, wrist force/torque and robot proprioception. Software development and simulation can continue in parallel, but the first experimental priority is to operate the sensors, reproduce the existing data pipeline, and collect a small reliable real dataset.

## Research direction

The project treats release as a temporal decision rather than a single force threshold. It combines:

- tactile images or contact signals
- contact dynamics and temporal features
- robot state and timestamps
- release-readiness prediction
- safety gating and failure analysis

The project is also informed by the [MiTaS: Multi-Resolution Tactile Imitation Learning](https://mitas-touch.github.io/) work and its tactile data-collection setup.

## Current status

The repository currently provides a hardware-neutral, software-complete prototype using synthetic data. It includes:

- tactile sequence preprocessing and temporal feature extraction
- baseline release prediction with logistic regression
- temporal model comparison utilities
- safety and release-policy logic
- robustness, failure, and challenging-condition experiments
- offline replay of recorded trials
- ROS2 message and integration contracts
- automated regression tests
- multimodal synthetic handover trials (tactile + wrist F/T + proprioception) with F/T-derived release labels
- trial-level release experiment (learned models per modality vs force rules) and a safety-vs-speed tradeoff sweep
- live trial recorder and an online release loop that decides per GelSight frame (dry run by default)

In simulation, a tuned F/T load-fraction rule matches or beats every learned model, but the simulation is circular (label and tactile signal both come from load share), so H1/H2 need real trials.

Real GelSight Mini, wrist F/T and robot-state data and the laboratory robot integration are the next experimental stage.

## Repository layout

```text
src/tactile_handover/  Core data, features, models, safety, and evaluation code
scripts/               Dataset generation, training, experiments, and replay tools
tests/                 Regression and behavior tests
ros2/                  ROS2 package and tactile message contract
config.yaml            Reproducible experiment configuration
requirements.txt       Python dependencies
data/                  Local datasets; excluded from Git by default
results/               Local experiment outputs; excluded from Git by default
```

## Getting started

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/generate_synthetic_data.py
python scripts/train_baseline.py
```

Run the main software checks:

```powershell
python -m unittest discover -s tests -p "test_*.py"
python scripts/run_software_validation.py
python scripts/run_robustness.py
python scripts/run_challenging_experiment.py
```

Release workflow (`record_handover` and `run_online_release` take `--fake` to run without hardware; without `--trial-dir` the experiment and tradeoff use synthetic trials):

```powershell
python scripts/record_handover.py --participant p01 --object cup --mass 0.3   # writes data/real/
python scripts/run_release_experiment.py --trial-dir data/real --save-model results/release_model.npz
python scripts/plot_tradeoff.py --trial-dir data/real
python scripts/run_online_release.py --model results/release_model.npz          # add --execute to open the gripper
python scripts/plot_handover_trial.py
```

Replay a recorded trial through the safety gate:

```powershell
python scripts/replay_safety_check.py --input path/to/trial.npz
```

## Laboratory starting plan

The first HiWi and thesis tasks are deliberately small and hardware-focused:

1. Inventory the available robot, gripper, GelSight Mini, Robotiq F/T sensor, computers, and cables.
2. Run the existing sensor software and verify that the GelSight Mini and the F/T sensor produce usable streams.
3. Calibrate the sensors and document the calibration procedure.
4. Reproduce the MiTaS GelSight Mini setup (background reference) where applicable.
5. Record simple robot-object contact and grasp trials before attempting human handovers.
6. Synchronize tactile data, robot state, timestamps, and video if available.
7. Store metadata for every trial, including sensor, object, trial condition, and failure notes.
8. Use the resulting sample data to connect the real-sensor adapters to this repository.

Human-subject experiments must follow the laboratory's safety and ethics requirements. Initial tests should use simple objects and supervised, low-risk robot motion.

## Planned thesis experiments

- Compare tactile-only, robot-state-only, and combined predictors.
- Compare rule-based release thresholds with learned release policies.
- Evaluate GelSight Mini, wrist F/T and proprioception individually and together.
- Compare classical temporal features with sequence models.
- Test variation in object, contact position, motion speed, and handover timing.
- Measure false releases, delayed releases, missed handovers, and successful handovers.
- Perform controlled failure and robustness experiments.

## Reproducibility

Configuration is kept in `config.yaml`. Generated datasets and experiment results are ignored by default because they can be large, machine-specific, or contain recordings that should not be published without review. Share a dataset only after checking its size, licensing, privacy, and laboratory policy.

## Project scope

This repository is the working thesis and HiWi codebase. Hardware drivers remain isolated behind the interfaces in `src/tactile_handover/interfaces.py` and the ROS2 contracts in `ros2/`, so the offline pipeline can be tested before the full robot integration is complete.
