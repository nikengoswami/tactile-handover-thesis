# Dataset and Experiment Design

## Purpose

Create a synchronized, annotated dataset that can answer the agreed question about robot-to-human handover. This is a proposed design framework; finalize it with Vignesh and the lab safety/ethics process.

## Sensors and Signals to Inventory

For each device, record model, firmware/SDK, mounting, output format, units/calibration, timestamps, sampling/update rate, dropped samples, and operator procedure.

- Robot: joint/pose state, end-effector velocity, gripper command/state, object-held signal, and force/torque if available.
- Tactile: GelSight Mini images/features; wrist F/T (Robotiq FT 300-S) as a separate stream; check rates on the lab unit.
- Human side: hand/forearm/back-of-hand sensing was mentioned; identify actual sensors, placement, and purpose before including.
- Demonstrations: investigate UMI as a candidate capture interface; verify whether it can record the required robot, tactile, human, and timing signals.
- Video/RGB: include only if available, approved, and useful for annotation or context.

## Candidate Trial Timeline

1. Robot holds and approaches/offers the object.
2. First human contact.
3. Human adjusts or establishes a grasp.
4. Candidate readiness/load-transfer phase.
5. Robot releases or continues holding.
6. Trial outcome and failure notes.

Record the observable times for these events. Define the readiness reference and acceptable release window before labeling.

## Candidate Conditions

- Clear, sustained take.
- Incidental touch or brief tap with no take.
- Weak or delayed grasp.
- Pull in an unexpected direction.
- Grasp adjustment or temporary pause.
- Object movement, slip, or interrupted handover.

Only include conditions that can be run safely and labeled reliably. Confirm object selection and trial count with Vignesh.

## Data Record Minimum

- Unique trial and participant/session code.
- Sensor and robot timestamps plus synchronization metadata.
- Raw sensor data and robot state, retained where storage/policy allows.
- Object, task condition, setup/configuration, calibration, and software versions.
- Event annotations, outcome, protocol deviations, failures, and notes.

## Data Quality Checks

- Plot raw signals and timestamps before modeling.
- Check clock offset, buffering, dropped packets, missing data, saturation, and calibration.
- Store original streams; document any resampling/windowing.
- Separate acquisition time from message arrival time when possible.
- Protect participant identifiers and recordings according to lab policy.

## Safety Gate

No human-participant or automatic release test begins until required training, approvals, robot limits, operator roles, emergency stop, consent, and data retention rules are confirmed. First evaluate offline; then sensor-only; then shadow mode under the approved controller.
