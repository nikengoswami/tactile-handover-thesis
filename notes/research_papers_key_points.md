# Key Points from Vignesh's Thesis Papers

## Tactile-Aware Robot-to-Human Handover

**Prepared:** 29 October 2026  
**Purpose:** Fast, source-qualified overview of the research links Vignesh shared.

> Central idea: the robot should not release an object merely because a person touched it. The research question is how to recognize a sufficiently clear and safe transfer of control, using evidence from the interaction over time.

## How to Read This Summary

The source links do not all provide the same amount of evidence. This summary distinguishes full-text review from abstract/page-level review. Reported numbers belong only to the exact paper, platform, and experiment that produced them; they are not expected results for the proposed thesis.

## 1. Qin et al. (2024): Manual Guidance and Release Timing

**“Exploring the interaction strategy and release timing for robot-to-human handovers with manually guided motion.”** *Cognition, Technology & Work*, 26(4), 639-652. [Publisher page and abstract](https://doi.org/10.1007/s10111-024-00773-7)

**Review status:** Abstract and publisher record reviewed; the pasted page did not include full text.

**Main point:** A fixed handover pose can make a recipient work around the robot. This paper instead describes a manually guided strategy in which the robot continues supporting the object while the person pulls it toward a useful position. It uses changes in robot motion and energy consumption to explore when release should happen, without adding sensors or a learned model.

**Why it matters:** It introduces the core engineering problem before the tactile-learning details: release timing is part of a moving, shared interaction. The robot must keep assisting while avoiding holding on after the person is ready.

**What we cannot claim from the supplied page:** The detailed controller equations, full trial protocol, participant count, exact metrics, and limitations are not visible in the pasted abstract page. Those require the full paper.

## 2. Gómez Eguiluz et al. (2019): Tactile Sensing for Reliable Handover

**“Reliable robotic handovers through tactile sensing.”** *Autonomous Robots*, 43(7), 1623-1637. [DOI and paper record](https://doi.org/10.1007/s10514-018-09823-2)

**Review status:** Bibliographic record and abstract-level information reviewed; full article was not available in the supplied text.

**Main point:** The work uses BioTac tactile sensors on a Shadow Robot hand. Tactile/contact-force information is used with a joint-effort controller to distinguish a purposeful pull from other perturbing forces. The robot maintains a stable grasp through disturbances and releases when evidence indicates that the person is pulling to take the object.

**Why it matters:** It is the closest earlier example among the shared links of tactile sensing being used for the handover release decision. A force on the object is not automatically a handover signal; direction and context matter.

**Important difference:** BioTac and the Shadow hand are not the GelSight Mini and the lab's xArm/Robotiq setup. Transfer the reasoning and experimental questions, not sensor thresholds or implementation values.

## 3. Funk et al. (2024): Evetac Sensor and Slip Experiments (background)

**“Evetac: An Event-based Optical Tactile Sensor for Robotic Manipulation.”** *IEEE Transactions on Robotics*, 40, 3812-3832. [Paper](https://arxiv.org/abs/2312.01236) | [Evetac project page](https://sites.google.com/view/evetac)

**Review status:** Full paper and project-page material reviewed.

**Main point:** Evetac uses an event-based camera to observe changes in a dotted soft gel. Unlike a conventional camera that sends a complete image at each frame, an event camera reports local brightness changes with location, time, and polarity. The paper groups events into short intervals and combines event activity with tracking the gel's dots to estimate deformation-related features.

The paper evaluates vibration sensing, data rate, dot tracking, shear-force reconstruction, and learned slip detection/prediction. It also integrates slip detection into a closed-loop grasp controller. Its experiments show that event-based tactile signals can capture rapid contact changes efficiently, but the sensor's sparse output makes temporal processing and state tracking important.

**Why it matters:** It teaches what Evetac actually measures and warns against treating event counts as direct force readings. It also shows a useful research sequence: validate sensor signals, make task-appropriate labels, test on held-out data, then evaluate control.

**Important difference:** Slip detection during robot grasping is not the same target as human readiness during handover. Evetac's reported rates and slip results do not establish handover performance.

## 4. Krohn et al. (2026): MiTaS Sensor Fusion (background)

**“Multi-Resolution Tactile Imitation Learning for Contact-Rich Robotic Manipulation.”** arXiv:2606.06281. [Paper and project page](https://mitas-touch.github.io/)

**Review status:** Full preprint and project page reviewed.

**Main point:** MiTaS combines an RGB wrist camera, GelSight Mini, and Evetac on a Franka Panda robot with a two-finger gripper. Separate encoders represent the sensor streams and transformer attention fuses them. A flow-matching imitation-learning policy predicts robot actions for five contact-rich object-manipulation tasks.

The paper reports an average success rate of 80% for its full vision+GelSight+Evetac configuration, compared with 31% for one vision-only baseline and 54% for a visual-tactile baseline, under its own tasks and setup. Its sensor ablations show that the modalities can contribute differently; combining sensors is not guaranteed to help every task.

**Why it matters:** It is the GelSight Mini precedent (the Evetac part is not in our setup). Its most transferable ideas are sensor mounting, timestamped multi-sensor recording, modality ablation, and respecting different temporal resolutions.

**Important difference:** MiTaS studies object manipulation from demonstrations, not robot-to-human release timing. Its transformer and flow-matching architecture are not automatically required for this thesis.

## 5. Marra et al. (2026): Temporal Tactile Encoding for Handover

**“Temporal Tactile Encoding and Compliance for Intent-Aware Robot-to-Human Bimanual Handover.”** arXiv:2609.05282. [Full preprint](https://arxiv.org/abs/2609.05282)

**Review status:** Full preprint reviewed; it is a recent preprint, not settled consensus.

**Main point:** The paper combines vision, proprioception, tactile feedback, and compliant control for a bimanual humanoid robot handing a package to a person. Crucially, its tactile hardware is Xela magnetic fingertip taxels, not GelSight or Evetac. The system estimates fingertip forces and encodes a causal history of those forces, rather than relying only on one instant of contact.

Its evaluation compares a full temporal-tactile-plus-compliance system against variants without tactile history or without compliance. The experiments include both release-expected interactions and “hold” situations such as taps, wrong-direction forces, and transient pulls. The reported results favor the full system on the authors' platform and protocol.

**Why it matters:** It directly motivates temporal evidence and testing when the robot should *not* release. It also separates two ideas: tactile history can improve the decision, while compliance can make the physical exchange smoother.

**Important difference:** The robot, sensors, model, and task scale differ from the proposed lab work. Use its experimental logic, not its performance numbers as a prediction for this thesis.

## 6. IEEE Xplore Figures Link: Still Unidentified

Vignesh shared [IEEE Xplore document 10000227, figures page](https://ieeexplore.ieee.org/document/10000227/figures). The title and metadata could not be verified from the accessible page, so it is not safe to summarize or cite yet. Identify the paper before treating it as one of the research sources.

## 7. GelSight Product Page: Hardware Reference, Not a Paper

The [GelSight Mini product page](https://www.gelsight.com/products/gelsightmini/) describes the product and its general robotics/software features. It is useful for sensor orientation, but product claims are not experimental evidence for the thesis. Verify the exact lab unit, its SDK, and available data against the hardware in the lab.

## Current closest work (from Vignesh's IROS 2027 plan)

The plan extends arXiv 2502.17834 (learning force-aware grip release, but without a proper robotic gripper) to a real setup: xArm 850, Robotiq FT 300-S wrist F/T sensor, Robotiq 2F-140 gripper, one finger with a GelSight Mini on a 3D-printed adapter. Closest prior work:

- **Marra et al. (2026):** humanoid fingertip tactile sensing with learned release (arXiv:2609.05282; see section 5).
- **Li et al. (2026):** probing motions plus wrist F/T detect a firm human grasp.
- **Rayamane et al. (2023):** Robotiq gripper with a vision-based tactile sensor, fixed-threshold release.
- **Khanna (2025, KTH):** wrist-force rules fail for light objects.

None of these learns release on a parallel gripper from GelSight plus wrist F/T. Evetac and MiTaS below are background only (MiTaS = GelSight Mini precedent); Evetac is not part of the current setup.

## What the Papers Collectively Suggest

- A brief touch is not enough evidence that a person has taken an object; consider direction, persistence, support, and context.
- Tactile observations are time-dependent. A short causal history may distinguish a sustained transfer from a tap or transient pull.
- Tactile images (GelSight Mini) and wrist force/torque measure different things. Their combination is a hypothesis to test (H1), not an automatic improvement.
- A release decision and a compliant robot motion are related but distinct components; evaluate them separately where feasible.
- Define readiness labels and success/failure outcomes before training. Split data by whole trial, and by participant if claiming generalization to new people.
- Report premature release, delayed release, handover success, timing, and failures. Accuracy alone is not enough for this safety-sensitive task.
- The most suitable first implementation is likely a simple, interpretable baseline on real recorded data. Add complex models only if data and results justify them and the supervisor agrees.

## Suggested Reading Order for These Shared Links

1. Qin et al. (2024), for the handover and release-timing problem. Obtain the full paper before analyzing its detailed method.
2. Gómez Eguiluz et al. (2019), for tactile sensing in handover. Obtain the full article for its controller and experiment details.
3. Evetac (background), for event-based tactile sensing and signal processing.
4. MiTaS (background), for the GelSight Mini precedent and multi-sensor setup.
5. Marra et al. (2026), for temporal tactile handover evaluation and ablations.
6. Resolve the IEEE Xplore title; then decide where it belongs.
7. Use the GelSight page as a hardware reference alongside the sensor papers.

## Review Boundary

This document summarizes the links Vignesh shared; it does not claim the thesis scope or method is finalized. Full text was reviewed for Evetac, MiTaS, and the 2026 temporal-tactile handover preprint. Qin et al. and Gómez Eguiluz et al. are summarized from abstracts/records available so far, not from a verified full-text review. The IEEE figure link remains unidentified. Confirm the system, trial protocol, safety requirements, and research question with Vignesh before treating any proposed experiment as final.