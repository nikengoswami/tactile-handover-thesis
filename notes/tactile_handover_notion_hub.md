# Tactile Handover Thesis Hub

> Working thesis hub for Niken Goswami. This is a draft planning page based on the supervisor messages and meeting notes shared so far. The research question, sensor setup, dataset protocol, model, and thesis scope still need Vignesh's confirmation.

## At a Glance

- **Main direction:** tactile and multimodal robot-to-human object handover.
- **Working research question:** Can tactile signals over time, together with robot state, help a robot decide when a person is ready to receive an object and when release is appropriate?
- **Primary task:** robot-to-human handover.
- **Possible extension:** human-to-robot or bidirectional handover, only if the core task and timeline allow it.
- **Longer-term ambition:** collect and annotate an original dataset, then evaluate one or more methods for estimating readiness, grasp state, or release timing.
- **Current status:** open-ended engineering/research topic; exact scope and minimum deliverable are not yet finalized.

## Scope and Evidence Status

### Direction stated in the discussions

- The robot-to-human handover is the main focus.
- Human-to-robot or bidirectional interaction may be explored, but should not displace the core robot-to-human task without supervisor agreement.
- Current plan (Vignesh's IROS 2027 plan): extend arXiv 2502.17834 (force-aware grip release, without a proper gripper) with a real setup: xArm 850, Robotiq FT 300-S wrist F/T, Robotiq 2F-140 gripper, one finger with a GelSight Mini (as in MiTaS) on a 3D-printed adapter, other finger stock. Learn release from GelSight Mini + wrist F/T + proprioception. Earlier GelSight+Evetac discussion has been superseded.
- Hypotheses: H1 tactile cuts false releases without slower release; H2 works for light objects; H3 user preference; H4 (stretch) how fast the gripper should open.
- Limits: the 2F-140 takes only position/speed/force set-points; xArm impedance mode expects UFactory's own F/T sensor, so admittance control runs from our own loop (one user reported jitter; unverified). Ethics: the lab's existing approval covers the study.
- A project-owned handover dataset is a likely goal.
- UMI (Universal Manipulation Interface) was mentioned as a possible way to capture human demonstrations; its suitability and data channels must be verified.
- Potential data may include tactile signals, force/torque, robot internal state, and human-side sensing around the hand/forearm/back of hand. Exact sensors, placement, and availability are open questions.
- Candidate learning approaches range from a modular predictor to an end-to-end Transformer or diffusion policy. No approach has been selected.

### Important limits on current claims

- The existing codebase is an offline prototype with synthetic data; it is not evidence that a learned method works on real sensors or people.
- GelSight Mini tactile data and wrist F/T measure different things. Their fusion is a hypothesis to test (H1, H2), not a guaranteed improvement.
- “Intent” is not directly measured. Prefer an operational target such as contact state, grasp stability, load transfer, readiness, or a release recommendation.
- The exact robot, gripper, sensors, signal rates, and safety constraints must be confirmed from the lab hardware.

## Proposed Thesis Goal

Design and evaluate a safe, data-grounded method for robot-to-human handover that uses tactile and, where available, robot-state information to estimate the transfer state and support a well-timed release decision.

A successful thesis does not require the most complex model or a positive result. It requires a well-defined question, a documented real-data protocol, a fair evaluation, and an honest account of results and limitations. The minimum accepted scope must be agreed with Vignesh and the degree program.

## Candidate System and Data Flow

1. A robot holds and offers an object to a person.
2. Tactile sensors and available robot/human-side signals are recorded with timestamps.
3. The data are synchronized, checked, and annotated by trial and event.
4. A baseline estimates a defined state, such as contact, stable grasp, readiness, or release timing.
5. A separate safety policy decides whether to hold, wait, or permit release.
6. The system is evaluated offline first; live actuation requires lab approval and safety review.

### Candidate trial annotations

- Robot begins offering object.
- First human contact.
- Grasp/contact adjustment.
- Agreed readiness or load-transfer reference, if observable.
- Robot release command and actual gripper release.
- Successful transfer, premature release/drop, delayed release, slip, aborted trial, sensor failure, or protocol deviation.

These labels are proposals. Define them with the supervisor before data collection. Preserve raw sensor data, original timestamps, metadata, and the annotation procedure.

## Candidate Method Ladder

Start with the least complex method that answers the research question.

1. **Rule-based baseline:** a transparent contact/stability or force-direction rule, if the signals support it.
2. **Modular predictor:** use causal windows of sensor and robot-state features to predict a specific state or readiness score; apply a safety-gated hold/wait/release policy.
3. **Sensor comparison:** where feasible, compare tactile modalities separately and together on the same held-out trials.
4. **End-to-end policy:** a Transformer or diffusion policy that maps histories to actions is a stretch option. It needs suitable demonstrations, more engineering, and stronger safety controls.
5. **Approach-to-object behavior:** a possible extension, not part of the minimum unless explicitly agreed.

### Evaluation principles

- Define the target and success criteria before training.
- Split by whole trial at minimum; split by participant if claiming performance on unseen people.
- Compare against a simple baseline with the same held-out data and outcome definitions.
- Report premature/false releases, successful handovers, release timing/delay, failures, and denominators. Accuracy alone is insufficient.
- Keep model recommendation separate from robot actuation until approved by the supervisor and lab safety process.

## Literature Map

### Core reading sequence

1. **Qin et al. (2024), “Exploring the interaction strategy and release timing for robot-to-human handovers with manually guided motion.”** [Publisher page](https://doi.org/10.1007/s10111-024-00773-7). The shared page provided the abstract and bibliographic record, not full text. It motivates continuous support and release timing using robot motion/energy changes; retrieve the full paper before documenting its detailed method or experiments.
2. **Gómez Eguiluz et al. (2019), “Reliable robotic handovers through tactile sensing.”** [DOI](https://doi.org/10.1007/s10514-018-09823-2). Available notes are abstract/metadata level. BioTac and a Shadow Robot hand are used, so transfer the reasoning about tactile evidence and disturbances, not hardware-specific values.
3. **“A Multimodal Data Set of Human Handovers with Design Implications for Human-Robot Interaction.”** [arXiv:2304.02154](https://arxiv.org/abs/2304.02154). Human-human handover dataset reference shared by Niken; review for task design, participants, annotation, and possible data-design lessons. It is not automatically a robot handover dataset.
4. **(Background) Funk et al. (2024), “Evetac: An Event-based Optical Tactile Sensor for Robotic Manipulation.”** [arXiv](https://arxiv.org/abs/2312.01236) | [Evetac project page](https://sites.google.com/view/evetac). Full paper reviewed. Relevant for event-based tactile output, dot tracking, temporal features, slip experiments, and sensor limitations. Slip detection is not handover-readiness prediction.
5. **(Background) Krohn et al. (2026), “Multi-Resolution Tactile Imitation Learning for Contact-Rich Robotic Manipulation” (MiTaS).** [Paper/project page](https://mitas-touch.github.io/). Full preprint reviewed. The GelSight Mini precedent (Evetac is not in our setup); relevant for modality ablations; it studies object manipulation, not human handover.
6. **Marra et al. (2026), “Temporal Tactile Encoding and Compliance for Intent-Aware Robot-to-Human Bimanual Handover.”** [arXiv:2609.05282](https://arxiv.org/abs/2609.05282). Full preprint reviewed. It studies temporal tactile history and compliance on an ergoCub with Xela fingertip taxels, not a parallel gripper with GelSight. It is the closest prior work (learned release); use its evaluation logic, not its platform as an assumption.
7. **IEEE Xplore document 10000227, figures page:** [link](https://ieeexplore.ieee.org/document/10000227/figures). Title remains unidentified; verify before citing or summarizing.

### Hardware and tools (not research papers)

- [GelSight Mini product page](https://www.gelsight.com/products/gelsightmini/) for product orientation; confirm the exact lab unit and SDK.
- [UMI project/tooling] was mentioned in the meeting notes as a possible human-demonstration capture path; exact tool/repository and usable outputs are to be confirmed.
- Also closest prior work (from Vignesh's plan): Li et al. 2026 (probing motions plus wrist F/T detect a firm human grasp), Rayamane et al. 2023 (Robotiq plus vision-based tactile sensor, fixed-threshold release), Khanna 2025 (wrist-force rules fail for light objects). Nobody has learned release on a parallel gripper with GelSight plus wrist F/T.
- MiTaS page and Evetac project page (background) also provide setup/software pointers, but do not assume the lab configuration exactly matches the papers.

### Legacy HRI material in Vignesh's Notion

The existing Literature page mostly covers broader multimodal HRI, speech/gaze/gesture, LLM/VLM communication, task planning, and user studies. Keep it as legacy/background material. Re-tag each paper as **Core tactile handover**, **Useful HRI context**, or **Out of current scope** rather than deleting it.

## Timeline (Tentative)

- **November 2026:** HiWi task, tracked separately: inventory PCs/Jetsons, reproduce the known-good ZED X Jetson-to-PC stream, document tested versions and recovery, and prepare a GitLab README by month end. Fleet-wide updater requires later discussion with Mel.
- **December 2026:** familiarize with available tactile sensors and lab setup; verify signal formats and recording options.
- **January 2027:** register the thesis early in the month; target finish about April 2027. IROS deadline about 1 March 2027 (to confirm); decide mid-February whether to submit.

Dates and deliverables are tentative until Vignesh confirms them.

## Thesis Task Tracker

### Scope and setup

- [ ] Confirm thesis availability, working title, primary research question, and minimum acceptable output with Vignesh.
- [ ] Inventory robot, gripper, GelSight Mini unit, Robotiq FT 300-S, 2F-140 gripper, human-side sensors, PCs, and available robot state.
- [ ] Confirm whether UMI is available and what modalities/timestamps it records.
- [ ] Confirm human-study approvals, safety training, and restrictions before any participant or robot-contact experiments.

### Literature and data design

- [ ] Obtain full text for Qin et al. (2024) and Gómez Eguiluz et al. (2019).
- [ ] Read the human-human handover dataset paper and decide which design lessons transfer.
- [ ] Identify the IEEE Xplore paper by title or DOI.
- [ ] Agree the trial protocol, readiness/load-transfer labels, failure labels, and annotation process.
- [ ] Define timestamp synchronization, metadata, storage, and privacy rules before collecting data.

### Modeling and evaluation

- [ ] Build a simple offline baseline on real recorded data before choosing a large policy model.
- [ ] Agree sensor ablations and comparison methods with Vignesh.
- [ ] Select trial/participant split and safety-relevant metrics before final evaluation.
- [ ] Evaluate failures and uncertainty; document limitations even if the preferred method does not outperform the baseline.

### Thesis completion gate (draft)

- [ ] Agreed research question and defensible method.
- [ ] Reproducible real dataset/protocol with annotations and metadata.
- [ ] At least one baseline and held-out evaluation tied to the research question.
- [ ] Results, failures, limitations, and thesis text reviewed with the supervisor.

## Open Decisions for Vignesh

- What exact handover state/action is the thesis predicting: readiness, load transfer, grasp state, release timing, or a sequence of these?
- Which robot, sensors, human-side signals, and robot internal states are actually available?
- Is the main experiment robot-to-human only? Is human-to-robot/bidirectional work an optional stretch goal?
- What is the approved data-collection setup: UMI demonstrations, robot trials, or both?
- Which baseline is required, and is end-to-end Transformer/diffusion policy necessary or merely optional?
- What are the minimum trial/participant counts, success criteria, ethics approvals, and safety conditions?
- Which older HRI papers should remain in the main literature review, and which belong in background only?

## Decisions Log

- **Confirmed direction from meeting notes:** robot-to-human is the primary focus; possible bidirectional extension; MiTaS is a likely hardware/setup starting point; own data collection is expected; several tactile/force/robot-state inputs and model families are under consideration.
- **Not yet confirmed:** final sensor configuration, UMI usage, labels, baseline, model, evaluation protocol, human-study design, and final thesis scope.

## Workspace Use

This hub is a private working copy. It does not modify Vignesh's shared Notion pages. Preserve the old HRI notes and literature as historical context; move relevant items into the thesis literature map only after checking their connection to tactile handover.
