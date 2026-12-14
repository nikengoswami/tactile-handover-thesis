# Theory and Learning Roadmap

Learn only what is needed for the agreed experiment, in this order.

## 1. Handover States

Distinguish contact, grasp, support/load transfer, readiness, robot release, and successful transfer. A touch event is not proof that the person can support the object. Define the thesis label operationally rather than claiming to read mental intent.

## 2. Contact Mechanics

- Normal force is perpendicular to a contact surface; tangential/shear force is parallel.
- Friction limits resistance to sliding. A simple intuition is tangential force <= coefficient of friction x normal force, but real soft contacts and changing geometry are more complex.
- Force direction, persistence, object weight, and grasp geometry can all affect transfer.
- Sensor scores or image intensities are not Newtons unless calibrated and validated as forces.

## 3. Tactile Sensor Signals

- **GelSight:** frame-based optical tactile sensing; a camera observes deformation of a soft sensing surface and can expose detailed local contact patterns.
- **Evetac (background only, not in the current setup):** event-based optical tactile sensing; emits sparse brightness-change events with location, time, and polarity. Event activity is not a direct pressure reading. A quiet steady contact may produce few events.
- The sensors have different data formats and rates. Preserve raw streams and timestamps before making features or resampling.

## 4. Time-Series and Synchronization

- A temporal window is a recent causal history of observations.
- Long windows can reveal sustained interaction but add delay; short windows respond quickly but may mistake taps for intent.
- Align sensor and robot timestamps; do not assume streams are synchronized because recording started together.
- A model at time t may only use measurements available by t. Future samples in the input create leakage.
- Distinguish an empty or constant sensor interval from a dropped/missing packet (applies to GelSight frames and F/T samples).

## 5. Supervised Learning and Evaluation

- Begin with a simple feature-based classifier or rule baseline.
- Train, validate, and test on separate whole trials; hold out whole people if claiming generalization to new participants.
- Accuracy alone is inadequate. Report false/premature releases, successful handovers, delayed release, timing, failures, and denominators.
- A model score is not a calibrated probability unless calibration is checked.
- Ablations should change one component at a time on the same held-out data.

## 6. Safety and Human Studies

Follow the lab's training, risk assessment, ethics/consent, and data/privacy rules. Start offline, then sensor-only, then shadow mode. Do not command human-facing robot motion without explicit supervisor and safety approval. Log aborts and interventions.

## Optional Advanced Topics

Learn Transformer, diffusion, flow-matching, VLA, Isaac Sim, or simulation-to-real transfer only if the supervisor selects them for the thesis. None is a prerequisite for collecting a good dataset or establishing a useful baseline.
