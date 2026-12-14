# Tactile Handover Thesis

## Purpose

This is the working home for Niken Goswami's thesis planning on tactile and multimodal robot-to-human handovers. It is a private working copy, separate from Vignesh Prasad's existing Multimodal Intuitive HRI pages.

## Working Summary

The main direction is to study how a robot can determine when a person is ready to take an object and when release is appropriate. The candidate signals include tactile sensing, force/torque, and robot internal state. The current plan (Vignesh's IROS 2027 plan) extends arXiv 2502.17834 to a real gripper: xArm 850, Robotiq FT 300-S wrist F/T, Robotiq 2F-140 with one finger carrying a GelSight Mini on a 3D-printed adapter (MiTaS is the GelSight Mini precedent). The dataset, task labels, model, and final scope remain to be confirmed with Vignesh.

## Page Map

- **01 Thesis Scope and Decisions**: candidate research question, boundaries, confirmed items, and open decisions.
- **02 Literature Review**: papers shared by Vignesh, reading status, and relevance to this thesis.
- **03 Theory and Learning Roadmap**: fundamentals to learn in sequence; advanced topics are optional.
- **04 Dataset and Experiment Design**: candidate sensors, trial structure, synchronization, labels, and safety.
- **05 Methods and Evaluation**: baseline ladder, model alternatives, ablations, and metrics.
- **06 Tasks and Timeline**: thesis tasks and milestones; HiWi tasks are explicitly separate.
- **07 Meetings and Decision Log**: dated notes, confirmed decisions, and questions for Vignesh.

## Current Status

- Topic direction: robot-to-human handover, with possible bidirectional extension.
- Sensors: GelSight Mini (one finger), Robotiq FT 300-S wrist F/T, and robot proprioception, per the IROS plan. Earlier GelSight+Evetac discussion is superseded; hand/forearm sensing is optional. Exact rates and placement are to confirm on the lab unit.
- Dataset: collecting and annotating original handover data is a likely thesis contribution. UMI may be useful for demonstrations but must be checked against the lab task and available signals.
- Method: no final approach has been chosen. Start with a simple baseline; consider Transformer/diffusion policies only if data and scope support them.
- Timeline from meeting notes: explore sensors in December; begin thesis work in January; register by the end of January. Confirm dates.

## Immediate Priorities

1. Confirm the research question and minimum acceptable thesis output with Vignesh.
2. Inventory available robot, gripper, sensors, compute, interfaces, and recording software.
3. Decide what event or state the system should predict and how it can be labeled.
4. Design a safe, small pilot before collecting a larger dataset or involving participants.
5. Keep the Jetson/ZED HiWi setup in its own workstream; it is not itself a thesis experiment.

## Guardrails

- This is a planning hub, not an approved proposal.
- Do not claim synthetic results validate real hardware or human handovers.
- Do not treat sensor fusion, UMI, bidirectional handover, or end-to-end policies as confirmed requirements.
- Human/robot testing must follow lab safety, ethics, consent, and data-handling rules.
- Keep Vignesh's original Notion workspace unchanged; this is the student's private copy.
