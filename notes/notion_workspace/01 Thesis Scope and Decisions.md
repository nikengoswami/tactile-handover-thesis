# Thesis Scope and Decisions

## Candidate Goal

Investigate how tactile and robot-state information can help a robot recognize a safe, well-timed transfer of an object to a person.

## Candidate Research Question

> Can temporal tactile signals, optionally combined with robot state, improve a robot's decision about when to release an object during robot-to-human handover?

This is a working question for discussion, not a finalized thesis statement.

## Task Boundary

### Core

- Robot initially holds and offers an object to a human.
- Observe contact and interaction over time.
- Estimate an operational state such as contact, stable grasp, load transfer, or readiness.
- Support a hold/wait/release decision and evaluate timing and outcome.

### Possible Extensions

- Human-to-robot or bidirectional handovers.
- Object approach and grasping before the transfer.
- End-to-end Transformer or diffusion policies.
- Additional hand/forearm sensing or personalized intent estimation.

Extensions should only be included if Vignesh confirms feasibility after the core experiment is scoped.

## Confirmed from Discussion

- Robot-to-human handover is the main direction.
- The overall thesis scope is open-ended at this stage.
- MiTaS and the existing lab setup are expected to inform the hardware starting point.
- Creating an original dataset with annotations is a likely goal.
- Candidate observations include tactile signals, force/torque, and robot internal state.

## Still to Confirm

- Formal topic/title and the single primary research question.
- Exact robot, gripper, sensor models, sensor locations, and available streams.
- Whether the GelSight Mini, the Robotiq F/T sensor and robot state can be recorded together with synchronized timestamps (check the lab setup).
- Whether UMI is the demonstration tool and which modalities it records.
- Whether the thesis studies release-state classification, event prediction, a full action policy, or a staged comparison.
- Minimum dataset size, participant requirements, success criteria, and timeline.
- What is the approved fallback if a sensor or live control integration is unavailable.

## Working Definition to Agree

Do not equate touch with readiness. A person may make incidental contact, grasp weakly, pull in the wrong direction, or touch without taking the object's load. Define an observable readiness/reference condition with Vignesh before labeling data. Avoid claims that the model reads a person's internal intent unless the experiment measures a defensible proxy.

## Scope Decision Log

- **Status:** Open.
- **Next decision owner:** Niken and Vignesh.
- **Decision needed first:** minimum viable thesis outcome and target label.
