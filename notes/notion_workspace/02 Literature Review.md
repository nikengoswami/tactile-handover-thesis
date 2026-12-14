# Literature Review

## Reading Status Key

- **Full text reviewed**: full paper was available and examined.
- **Abstract/record only**: current notes rely on the supplied abstract or bibliographic record; obtain the full paper before writing detailed method claims.
- **Unidentified**: link metadata is not confirmed; do not cite until identified.
- Reported results belong to the paper's own platform and protocol; they are not expected performance for this thesis.

## Core Papers

### 1. Qin et al. (2024)

**Exploring the interaction strategy and release timing for robot-to-human handovers with manually guided motion.** *Cognition, Technology & Work*, 26(4), 639-652. [DOI](https://doi.org/10.1007/s10111-024-00773-7)

**Status:** Abstract/record only. The supplied page did not include the full methods or results.

**Relevance:** Motivates handover as continuous shared physical interaction, with the robot supporting the object while a person guides/pulls it. The abstract describes exploring release timing through motion and energy changes, without extra sensors or learned models.

**Next:** Obtain full text. Extract controller phases, signals, trial design, metrics, and limitations.

### 2. Gomez Eguiluz et al. (2019)

**Reliable robotic handovers through tactile sensing.** *Autonomous Robots*, 43(7), 1623-1637. [DOI](https://doi.org/10.1007/s10514-018-09823-2)

**Status:** Abstract/record only.

**Relevance:** Tactile handover precedent using BioTac sensors on a Shadow Robot hand. The abstract describes distinguishing intended pulling from other perturbing forces and using a joint-effort controller.

**Difference:** BioTac and the Shadow Robot hand are not the proposed GelSight Mini plus wrist F/T setup.

**Next:** Obtain full text; extract contact/force features, control logic, failure conditions, and evaluation.

### 3. Multimodal human-human handover dataset (2023)

**A Multimodal Data Set of Human Handovers with Design Implications for Human-Robot Interaction.** [arXiv:2304.02154](https://arxiv.org/abs/2304.02154)

**Status:** Abstract/link supplied by Niken; full-text review pending.

**Relevance:** Potential reference for human-human handover data collection and annotations. Treat it as a dataset-design precedent, not robot-handover evidence.

**Next:** Examine recorded modalities, timing, annotation definitions, participant protocol, and what can transfer to the lab.

### 4. Funk et al. (2024) (background)

**Evetac: An Event-based Optical Tactile Sensor for Robotic Manipulation.** *IEEE Transactions on Robotics*, 40, 3812-3832. [arXiv](https://arxiv.org/abs/2312.01236) | [Evetac project page](https://sites.google.com/view/evetac)

**Status:** Full text reviewed.

**Relevance:** Explains event-camera tactile output, dot tracking, temporal features, vibration/shear experiments, slip detection, and grasp-control evaluation. Event counts are not direct force measurements; sparse events require temporal context.

**Difference:** Its primary application is slip detection in object grasping, not human handover readiness.

### 5. Krohn et al. (2026), MiTaS (background)

**Multi-Resolution Tactile Imitation Learning for Contact-Rich Robotic Manipulation.** [Paper and project page](https://mitas-touch.github.io/)

**Status:** Full preprint reviewed.

**Relevance:** Background: the GelSight Mini precedent (it also uses Evetac and RGB, which are not in our setup). It uses modality-specific encoders, transformer fusion, and a flow-matching imitation policy across five manipulation tasks.

**Difference:** Studies object manipulation, not handover. Its model architecture is not automatically required for this thesis.

### 6. Marra et al. (2026)

**Temporal Tactile Encoding and Compliance for Intent-Aware Robot-to-Human Bimanual Handover.** [arXiv:2609.05282](https://arxiv.org/abs/2609.05282)

**Status:** Full preprint reviewed; recent work, not settled consensus.

**Relevance:** Closest recent handover method. Compares temporal tactile history and compliance; includes both release-expected and hold-expected trials, including brief/wrong-direction disturbances.

**Difference:** Uses Xela fingertip taxels on an ergoCub humanoid, not a parallel gripper with GelSight. Closest prior work (learned release, per Vignesh's plan). Transfer its ablation and evaluation logic, not its hardware or reported performance.

### 7. IEEE Xplore document 10000227

[Figures page](https://ieeexplore.ieee.org/document/10000227/figures)

**Status:** Unidentified. Confirm title/authors before reading or citing.

## Hardware and Data-Collection References

- [GelSight Mini product information](https://www.gelsight.com/products/gelsightmini/) is a hardware reference, not a research result.
- Current closest work (Vignesh's IROS plan): Li et al. 2026 (probing motions plus wrist F/T detect a firm human grasp), Rayamane et al. 2023 (Robotiq plus vision-based tactile sensor, fixed-threshold release), Khanna 2025 (wrist-force rules fail for light objects); base paper arXiv 2502.17834.
- MiTaS and Evetac pages (background) include project/setup pointers. Verify the exact lab versions and software.
- UMI was mentioned as a possible demonstration/data-capture path. Identify the exact repository and verify which sensors and timestamps it can record before selecting it.

## Legacy Literature in the Shared HRI Notion

The older literature database includes multimodal HRI, speech/gaze/gesture, LLM/VLM communication, user studies, and task planning. Preserve it as background history. For this thesis, tag each entry **Core handover**, **Useful context**, or **Out of scope** rather than deleting it.

## Reading Notes Template

For each paper, record: task; robot and sensors; target/label; method/controller; data and trial design; baselines; evaluation metrics; failures and limitations; relevance to this thesis; full-text status.
