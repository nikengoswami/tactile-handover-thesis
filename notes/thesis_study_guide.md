# Tactile-Aware Robot-to-Human Handover

## A Beginner's Study Guide to the Thesis Topic

**Prepared:** 14 October 2026 (sensor setup updated 14 December 2026)  
**Status:** Working study guide, not an approved final thesis specification

> The project in one sentence: use touch signals from a GelSight Mini together with wrist force/torque and the robot's state to study when a robot should let go of an object during a handover to a person.

This guide assumes you are a computer-science student who is new to robotics and tactile sensing. It stays within the proposed thesis: robot-to-human object handover, tactile sensing, release readiness and timing, the available lab robot/sensors, and the experiments needed to evaluate a solution. It is not a general robotics textbook.

## How to Use This Guide

Read Sections 1-5 first to understand the problem and the research boundary. Then study Sections 6-10 for the theory and method. Sections 11-14 cover the practical experiment, software, and literature. The glossary and questions at the end are for revision and for your next meeting with Vignesh.

Some decisions are already supported by the conversation and project notes; others remain proposals. A thesis guide must not silently turn a proposal into an instruction. Whenever this document says **to confirm**, ask Vignesh before treating that detail as fixed.

## 1. The Thesis in Plain Language

Imagine a robot holding a cup and offering it to you. The robot must not let go just because your hand touched the cup. You might be brushing it, adjusting your fingers, pulling in the wrong direction, or not yet supporting its weight. If the robot lets go too early, the cup can fall. If it waits too long, the exchange feels awkward and the robot may resist your movement.

The thesis idea is to investigate whether the robot can use tactile signals during the exchange to estimate whether the person has taken reliable control of the object. The central decision is the timing of release: **when is it safe and appropriate for the robot to open its gripper or otherwise relinquish the object?**

That is a narrower problem than “make a robot hand things to people.” The thesis is about the contact phase of a handover and the release decision. It may involve a complete robot demonstration, but the scientific question should remain focused on readiness and release.

### A simple example

1. The robot holds an object securely and moves it into a handover pose.
2. The person's fingers touch and begin to grasp the object.
3. Contact changes over time: the contact patch may grow, shift, become stable, or begin to slip.
4. The robot observes tactile measurements and relevant robot state.
5. A policy decides whether to continue holding, wait, or release.
6. The robot releases only when its readiness decision and independent safety conditions permit it.
7. The outcome is recorded: successful transfer, premature release, delayed release, slip, or another failure.

The key word is **over time**. One sensor reading is often ambiguous. A short sequence can reveal whether contact is becoming stable or is only a brief accidental touch.

## 2. What Is Known, and What Is Not Yet Settled

### Supported by the messages and current project notes

- Vignesh proposed tactile sensing for **robot-to-human** handovers, specifically learning or engineering when the robot should release an object.
- Vignesh's September 2026 messages first suggested **GelSight and Evetac**. The plan has since moved (IROS plan doc) to **GelSight Mini + wrist force/torque + robot proprioception**; Evetac and MiTaS are now background only.
- The IROS framing extends arXiv 2502.17834 (force-aware grip release, but without a real gripper). The novelty is a learned release on a parallel gripper from GelSight + wrist F/T + proprioception.
- He said some of the hardware or setup already exists and suggested starting with it directly.
- He shared MiTaS as relevant work and said that setup would be a useful starting point.
- The repository contains an offline software prototype: synthetic sequence generation, preprocessing/features, baseline and temporal models, evaluation utilities, safety/replay components, and ROS 2 interface/message scaffolding.
- The local README and code identify **real sensor recordings and live robot integration as pending**. The current synthetic benchmark results are not evidence that the system works on real people, real sensors, or a real robot.

### Must be decided with Vignesh

- The precise research question, hypotheses, and contribution expected for this thesis.
- Whether the robot should learn a release classifier, use a rule-based policy, learn a full policy, or compare a small number of these.
- Which GelSight Mini, F/T and robot-state channels and rates are available in the lab setup, and whether they can all be recorded simultaneously during handover.
- Which computer, operating system, ROS/ROS 2 version, and sensor software are actually in use (the lab PC with the xArm SDK and ROS F/T readout is the likely start; check with Xinyu).
- No camera is currently in scope. If an RGB camera is later wanted for context or labeling, that is a separate decision.
- How readiness and a safe release will be defined and labeled.
- Which objects, participants, trial counts, conditions, and outcome measures are feasible.
- Whether a human-participant study is required, what ethics approval applies, and which safety protocol governs robot motion.
- What the minimum acceptable thesis result is if one sensor, a learned model, or live deployment proves unreliable.

Treat the current implementation as **a software starting point**, not as an agreed methodology or validated result. In particular, the current code's generic sensor interface uses numeric values; it does not itself demonstrate a working GelSight Mini or Robotiq F/T vendor adapter.

## 3. The Research Problem and the Likely Study

### The practical problem

During a handover, the robot and person may both hold the object for a short period. This shared-control interval creates uncertainty. The robot needs to avoid two broad mistakes:

- **Premature release:** the human is not yet supporting the object, so it may drop or move unexpectedly.
- **Late release:** the human is ready, but the robot continues to hold on, making the transfer uncomfortable or obstructing the next action.

There are ambiguous cases between these extremes: incidental contact, weak or partial grasp, changing hand position, object motion, a pull in an unexpected direction, and a pause in the interaction. The robot must interpret evidence, not merely react to “contact detected.”

### Candidate research question

> Does adding GelSight Mini tactile signals to wrist force/torque and robot state help a robot make a safer or better-timed object-release decision during robot-to-human handover than wrist-force-only rules or models?

This is a **candidate**, not an approved question. The supervisor may prefer a more engineering-focused question about integration and release timing, or a comparison focused on temporal tactile representations.

### Candidate hypotheses

- **H1:** Tactile sensing cuts false (premature) releases without making release slower, compared with wrist-force-only rules/models.
- **H2:** The approach works for light objects, where wrist-force rules fail (Khanna 2025).
- **H3:** Users prefer the resulting handovers.
- **H4 (stretch):** How fast the gripper opens affects the handover.

These hypotheses are testable but not guaranteed to be true. A negative result can still be useful if the protocol is sound and the limitation is explained.

### What counts as a contribution

A suitable master's/bachelor's-scale contribution could be a reproducible real-sensor pipeline, a defensible readiness label and trial protocol, and a controlled comparison of release approaches. A contribution does not have to be a large neural network. It can be the careful evidence that a temporal tactile signal helps, does not help, or helps only under specific conditions.

## 4. The System We Expect to Use

| Element | Why it matters | Status |
| --- | --- | --- |
| Robot: UFactory xArm 850 | Holds, presents, and releases the object; provides joint/TCP state | Lab robot; admittance control runs from our own loop (xArm SDK) |
| Gripper: Robotiq 2F-140 (parallel) | Grasps and releases; reports width/current | Takes only position, speed and force set-points (no live force control) |
| GelSight Mini (one finger, 3D-printed adapter) | Image-based tactile measurement of local contact/deformation | The other finger is stock; adapter is CAD-checked, not yet test-printed |
| Wrist F/T: Robotiq FT 300-S | 6-axis wrench (force + torque) at the wrist | Rate and readout details: check the lab unit |
| Robot state (proprioception) | Joint/TCP state, gripper width/current | Signals and rates to confirm |
| Timestamps and trial metadata | Align sensor streams with the robot and annotations | Required for sound analysis; exact logger to build/confirm |

### The data path, conceptually

```text
GelSight Mini stream -\
                      +--> timestamp/alignment --> trial record --> features/model
Wrist F/T (wrench) ---+                                         --> readiness estimate
Robot state ----------/                                                  |
                                                                         v
                                                           safety checks --> hold/release
                                                                         |
                                                           outcome + annotations
```

The learning system should not directly command the robot without a safety layer. Initially it should run offline or in a supervised, non-actuating mode. Live actuation should only be enabled after the lab's robot-safety process and the supervisor approve it.

## 5. What the Sensors Measure

### Tactile sensing, from first principles

Vision measures light arriving from the scene. After the robot's gripper or the person's hand touches the object, important information can be hidden at the contact surface. A tactile sensor measures effects of that physical contact, such as deformation, pressure-related changes, shear, or movement of the contact pattern.

No sensor directly reads “the person intends to take the object.” Each measures physical consequences of contact. The system must infer readiness from signals and context, and that inference can be wrong.

### GelSight

GelSight is a vision-based tactile sensor. In general, a camera observes a deformable sensing surface as it is pressed against another surface. The observed image changes with the contact geometry and deformation. Depending on the model, lighting, calibration, and software, processing can estimate or visualize local surface/contact properties.

For this thesis, GelSight may reveal whether the contact patch is growing, shifting, or becoming stable. Do not assume a particular force unit or physical interpretation for raw pixel intensity: the sensor's SDK, calibration, and installed model determine what the output means. The GelSight Mini product page describes digital 2D/3D mapping and ROS/ROS 2 compatibility, but the lab's exact sensor version and data API still need checking.

### Wrist force/torque sensor (Robotiq FT 300-S)

The FT 300-S sits at the wrist and measures a 6-axis wrench: three force and three torque components. It measures the **total load** at the wrist, including the object's weight and the gripper's own weight, so the signal must be bias-zeroed and gravity-compensated (check how the lab unit is configured). When the person takes weight, the load at the wrist drops; that load transfer is the main cue.

Limits: it cannot tell **where** contact happens or whether a hand is only touching versus supporting the object, and it is weak for light objects, where the change in load is small (Khanna 2025). Motion of the arm also adds inertial forces. Do not assume rate, noise or units beyond the vendor sheet; check the lab unit.

### Robot state

Joint/TCP state and gripper width/current come from the xArm and the 2F-140. They show how fast the arm moves and whether the gripper is closed on an object. They are context for the other two sensors, not evidence of what the person is doing. The 2F-140 accepts only position, speed and force set-points, so release is an open command, not a force-controlled action.

### Why combine tactile and wrist F/T?

The point is not to collect more data for its own sake. The wrist F/T sensor sees total load but not where contact is; GelSight sees local contact (patch growth, shift, slip) but not the total load. The thesis can test whether adding tactile evidence improves one focused handover decision over wrist-force-only approaches.

The simplest scientific comparison is:

1. GelSight-only predictor.
2. Wrist-F/T-only predictor.
3. GelSight + F/T (+ proprioception) fused predictor.
4. A force-threshold rule on the wrist F/T signal (the standard baseline).

All comparisons must use the same trials, split strategy, labels, and evaluation protocol. If one sensor is unavailable or unsynchronized, report that as an engineering constraint rather than pretending the fusion result exists.

## 6. Theory You Need Before Building the Model

### 6.1 Contact, normal force, and shear

At a contact surface, a force can be decomposed into:

- **Normal component:** perpendicular to the surface. It often reflects how strongly the surfaces press together.
- **Tangential/shear component:** parallel to the surface. It is associated with pulling, sliding, and many slip events.

This decomposition depends on knowing the local contact surface orientation. A sensor may estimate some components or provide image features from which a model learns correlates. Do not interpret a generic score as Newtons unless the sensor is calibrated to produce Newtons.

### 6.2 Friction and slip intuition

Friction helps a grasp resist tangential forces. In a simplified Coulomb-friction model, a contact can resist a tangential force up to roughly `mu * normal_force`, where `mu` is the coefficient of friction. If demand exceeds available friction, sliding or slip can begin. Real soft contacts are more complex, but this model explains why a grasp with too little normal force may fail when the object is pulled.

During a handover, movement of the contact pattern, high-frequency vibration, or changing shear can be evidence of slip or instability. But a moving contact patch is not automatically a failure: the human may simply be adjusting their grip. Signals must be interpreted in the trial context and labeled against outcomes.

### 6.3 Grasp stability and transfer of support

“The human touched the object” and “the human can support the object” are different states. A stable transfer requires enough support and suitable force direction for the object and task. A robust readiness definition should be observable and operational, for example: the human has established a grasp, the object is not slipping beyond an agreed tolerance, and release can occur without a drop under the protocol.

The exact definition must be agreed with the supervisor. A human annotator's judgment, an external force/position reference, a robot event, and successful completion are not interchangeable labels. Each measures a different aspect of readiness.

### 6.4 Intent, readiness, and outcome are not the same label

- **Intent:** what a person means or plans to do. It is latent and cannot be read directly from touch.
- **Readiness:** whether the physical interaction appears sufficient for the robot to release under a defined rule.
- **Outcome:** what actually happened after a release or delay, such as success, drop, or slip.

The thesis should predict an operational readiness state or action, not claim to read a person's mind. Use careful wording such as “readiness estimate” or “release-safety decision,” and define how it is measured.

### 6.5 Compliance and interaction force

A stiff robot tries to follow a position command despite external contact. A compliant controller yields to interaction forces, making physical exchange less confrontational. A common conceptual model is an impedance relation between position error and force, for example:

```text
interaction_force ~= stiffness * position_error + damping * velocity_error
```

This equation is an intuition, not an instruction to implement a controller. The controller details, force limits, and approved robot commands are hardware- and lab-specific. The 2026 handover preprint couples a VLA model with a compliance controller; this does **not** mean the thesis must reproduce its VLA system.

### 6.6 Time-series evidence

Let `x[t]` denote the tactile and robot observations at time `t`. The robot can consider a recent history `x[t-W+1 : t]` of length `W` rather than just the current observation. A time window may capture:

- average contact level and variability;
- whether contact is increasing or decreasing;
- changes in contact area or location;
- wrench changes (load transfer) and image-derived contact features;
- whether the signal stays stable for a minimum duration.

The important design choices are window length, update rate, prediction horizon, synchronization, and what happens when signals are missing or delayed. These should be measured and selected from the real hardware/data, not chosen because a synthetic benchmark happened to work.

### 6.7 Supervised learning in this project

If every recorded window has a label such as `not_ready` or `ready`, a supervised classifier can learn a mapping from sensor features to a readiness probability. A logistic-regression classifier is a reasonable baseline: it is fast, relatively interpretable, and helps test whether the data contains useful signal. A sequence model such as an MLP over a window or a small temporal architecture can be compared later.

Start with the simplest model that answers the research question. A complex neural network can memorize people, objects, or sessions when the dataset is small. Model complexity does not substitute for good labels or a valid test split.

### 6.8 Probability, thresholds, and action policy

A model probability is not itself a robot action. If the model estimates `P(ready | observations)`, a policy still chooses a threshold and may require readiness to persist over several updates. A higher threshold can be more conservative but may cause longer delays. Hysteresis can prevent a decision from rapidly toggling as the probability fluctuates near a cutoff.

Thresholds must be tuned on validation data and safety-reviewed. The local code has example thresholds for software testing; they are placeholders, not calibrated values for the lab robot or a person.

### 6.9 A More Careful Mechanics Picture

Consider the object as a body held by the robot and touched by a person. While both contribute forces, the object's motion depends on the combined forces and torques. In a slow, approximately static handover, the forces and moments should roughly balance. If the person's support is insufficient when the robot removes its grasp, gravity and motion can accelerate the object downward. If the person pulls sideways, friction and the grasp geometry determine whether the object transfers, slips, rotates, or remains attached to the robot.

At one contact, split the interaction force into a surface-normal component and a tangential component. A simplified friction model says tangential force magnitude must remain below `mu * normal_force` to avoid gross sliding, where `mu` depends on the surfaces and conditions. This relation explains why equal pull forces can produce different outcomes for different objects, sensor gels, hand positions, and contact directions. It is an intuition rather than a calibration recipe: real soft, distributed contacts are more complex, and this thesis may not directly measure all these forces.

The object can be supported in more than one way. A person may support its weight through an upward grasp, pinch it securely while the robot still carries most of the load, or make contact without taking its weight at all. Therefore a readiness label needs an operational rule and ideally a reference measurement of load transfer or successful release. A touch event by itself cannot establish support.

### 6.10 What Counts as a Wrist F/T Signal

The wrist sensor reports a wrench `(Fx, Fy, Fz, Tx, Ty, Tz)` in the sensor frame. Four things make it hard to read:

1. **Load transfer:** when the person takes the object's weight, the load seen at the wrist drops. This is the cue for readiness, but it is a proxy: a pull in the wrong direction also changes the wrench.
2. **Drift/bias:** the zero point drifts with temperature and time. Re-zero before trials and record the bias used.
3. **Gravity:** the object and gripper weight appear in the wrench and change with orientation. Compensate for them using the tool pose and a known or measured mass.
4. **Inertial effects:** accelerating the arm adds forces that look like contact. Keep arm motion in the features (robot state) so these can be separated.

GelSight provides dense frame observations of gel deformation; the F/T sensor provides a low-dimensional wrench time series. To combine them, document both raw representations and any transformation into a common time grid. Preserve original timestamps and raw data so a different alignment/windowing approach can be tested later.

### 6.11 Sampling, Synchronization, and Causal Windows

Every measurement needs a time. Sensor timestamps may use different clocks; drivers may buffer samples; and robot state may be published at another rate. Starting two recorders at nearly the same wall-clock time does not guarantee sample alignment. Measure clock offsets and latency where possible, store the original clocks and arrival times, and document any resampling.

If one stream is at 25 Hz and another at 1000 Hz, forcing all data into the high rate may create huge duplication without adding information. A simpler baseline can aggregate high-rate features into short bins and align them to the lower-rate observation steps. Choose bins based on the decision's latency requirements and measured robot loop, not because the number is convenient. An empty bin can be a meaningful observation; a dropped packet is missing data and must be represented separately.

A causal prediction at decision time `t` may only use samples observed by `t`. A feature built from future frames creates look-ahead leakage. Offline labels can use future information to mark when readiness eventually occurred, but the model input for each decision must remain past-only. Record whether timestamps refer to acquisition time or message-arrival time; a late-arriving sample may not have been available to the controller when it made the decision.

Window size controls a trade-off. A longer window can reveal persistence and direction but delays the response and may mix different phases. A shorter window reacts quickly but can mistake a tap for taking intent. Evaluate the trade-off using both false-release behavior and time-to-release, not just classification F1.

### 6.12 Readiness as a Sequential Decision

The system observes an evolving interaction and repeatedly chooses among actions such as continue holding, wait, and release. This differs from a one-time classification. A useful conceptual state machine is:

```text
HOLDING -> CONTACT OBSERVED -> POSSIBLE TAKE -> READY CANDIDATE -> RELEASE
    ^             |                 |                 |
    +-------------+-----------------+-----------------+
                unsafe/ambiguous evidence: keep holding
```

The states are not required software objects; they help make assumptions explicit. For example, a policy might require evidence of human contact, a stable grasp signal for a minimum duration, no severe robot motion, and valid sensor streams before it arms release. Hysteresis or persistence checks reduce rapid toggling, but add delay. The exact gate must be agreed with the supervisor and reviewed for the particular robot.

Thinking sequentially also exposes a limitation of labels. The “ideal release time” may be an interval, not one exact frame. A participant may be ready slightly before the release command and still complete a comfortable transfer. Define acceptable timing tolerance before evaluation. Report the distribution of release delay and false releases; do not make arbitrary frame-level labels appear more precise than the experiment allows.

### 6.13 From Raw Measurements to a Prediction

A supervised learning pipeline has a sequence of separate transformations:

1. **Raw measurement:** image frames, wrench samples, timestamps, robot state, and trial metadata.
2. **Preprocessing:** correct known invalid values, handle sensor-specific calibration (F/T bias and gravity compensation), align timestamps, and normalize using training data only.
3. **Representation:** retain raw images/events, calculate interpretable summaries, or create a learned embedding.
4. **Window construction:** make causal input histories ending at a decision time.
5. **Target/label:** define readiness or the action required at that decision time, using an annotation protocol.
6. **Model:** map the available input to a class, score, probability, or action.
7. **Policy:** apply the model output over time and combine it with safety conditions to recommend hold/wait/release.
8. **Evaluation:** test on independent trials/participants and compare with fixed baselines.

Keep these steps separate in code and in the thesis. A model can be sound while a label is wrong; a classifier can be accurate while the threshold policy is too eager; a release policy can be sensible while sensor timestamps are misaligned. Separate components make each failure diagnosable.

Normalization means changing feature scales so values are comparable or numerically manageable. For example, pixel values may be rescaled to a fixed range, while a force feature may be standardized by subtracting a mean and dividing by a standard deviation. Fit such transformations on the training set only, then apply the stored transform to validation/test data. Fitting on all data lets information from the test set leak into the training pipeline.

Feature engineering is not automatically inferior to deep learning. A small set of mean, range, slope, contact-area, or wrench-change features may make a good first baseline because a researcher can inspect whether a feature behaves sensibly. Deep image/sequence models can be explored if the raw data volume and labels support them. Compare models on the same grouped splits and report the compute and tuning effort.

### 6.14 Classification Scores Are Not Safety Guarantees

For a binary `ready` / `not ready` classifier, every held-out example falls into one of four categories:

| Actual state | Model says ready | Model says not ready |
| --- | --- | --- |
| Actually ready | True positive (TP) | False negative (FN) |
| Not actually ready | False positive (FP) | True negative (TN) |

In this application, a false positive may lead to a premature release, while a false negative may keep the robot holding after readiness. These have different costs. Report counts and the underlying confusion matrix alongside rates; “95% accuracy” hides which mistake occurred and how many trials support the estimate.

- `precision = TP / (TP + FP)`: when the system says ready, how often is that label correct?
- `recall = TP / (TP + FN)`: among truly ready examples, how many did it recognize?
- `F1 = 2 * precision * recall / (precision + recall)`: a single summary balancing precision and recall.
- `specificity = TN / (TN + FP)`: among not-ready examples, how many did it correctly keep as not ready?

If premature release is the main hazard, report false-release events per trial and the false-positive rate on hold-expected trials. Do not optimize only for F1 if doing so accepts too many false releases. Any weighting or threshold choice must be specified in advance and checked with the supervisor/safety process.

A classifier's probability is often not a calibrated probability. If it outputs 0.8, that need not mean that exactly 80 out of 100 comparable predictions are ready. Calibration can be checked by grouping predictions into probability bins and comparing predicted confidence to observed frequency, but small thesis datasets make such estimates noisy. The release policy may use a validation-tuned score threshold, but describe it as a score unless calibration has been demonstrated.

### 6.15 Splitting Data and Estimating Uncertainty

Suppose one 20-second trial produces hundreds or thousands of overlapping sensor windows. Those windows share most of their frames. Randomly assigning windows to training and test sets can put near-duplicates on both sides, making performance look excellent even though the model cannot generalize to a new trial. Therefore split at the level that matches the claim:

- “Works on another attempt in the same recording setup”: split by trial.
- “Works for a person not seen during training”: hold out whole participants.
- “Works on a new object”: hold out whole objects.
- “Works after a different recording session”: hold out sessions/days.

State the generalization claim first; then choose the split. With few participants, use participant-grouped folds or leave-one-participant-out evaluation if the supervisor agrees, and report that the estimates are uncertain. Never tune model/threshold choices on the final test set. Use training data to fit; validation data to select; held-out test data for the final estimate.

Results from a small number of trials are uncertain. For a success rate, report the numerator and denominator (for example, 18/20, not only 90%) and an interval where appropriate. When trials from the same participant are correlated, simple independent-trial confidence intervals can be too optimistic; participant-level summaries or cluster-aware methods may be more appropriate. The exact statistical analysis should be agreed with the supervisor or a methods expert before a human study.

An ablation is a controlled “remove one ingredient” comparison. To claim that adding tactile sensing helps, the F/T-only and F/T+GelSight systems should use the same held-out trials, comparable model capacity and tuning, and the same outcome definitions. Otherwise differences in splits, objects, labels, or tuning budget can masquerade as a sensor benefit.

## 7. Labels and Evaluation: The Most Important Research Design

### Define the target before training

There are at least three plausible learning targets:

1. **Readiness classification:** at each time, classify whether the person has a sufficiently stable grasp.
2. **Release-event prediction:** predict that the desired release time is approaching within a chosen horizon.
3. **Action policy:** choose hold, wait, or release based on current evidence and safety state.

These are related but not identical. A label based on “after the human took the object” can leak future information if used to train a current-time predictor. The annotation protocol must state when the evidence becomes available and when the decision is allowed.

### Trial timeline and annotations

For every trial, record timestamps for whatever events the protocol can reliably identify: robot begins offering, first human contact, stable grasp according to the agreed criterion, robot release, and end/outcome. Also record failures and unusual behavior. Do not create labels by reading values that occur after the prediction time unless the task is explicitly offline retrospective analysis.

Possible outcomes include successful transfer, premature release/drop, delayed release, slip, missed grasp, aborted trial, sensor failure, and protocol deviation. The supervisor and lab safety procedure decide which are relevant and how they are annotated.

### Avoid data leakage

Frames and windows from one trial are highly correlated. If random frames from the same trial appear in both training and test sets, a model can appear accurate by recognizing the trial rather than learning a general readiness signal. Split data by trial at minimum. If the claim is about new people, reserve entire participants for testing. If the claim is about new objects or sessions, split those groups too.

This is one of the most important methodological rules in the thesis: **the split unit must match the generalization claim.**

### Metrics that match the safety goal

Accuracy alone is inadequate, especially if most windows are `not_ready`. Report a small, justified set:

- **Premature/false-release rate:** how often the system recommends release before the agreed safe condition. This is a critical safety measure.
- **Successful handover rate:** proportion of trials meeting the success definition.
- **Release timing error:** difference between system release time and the reference or annotated acceptable time.
- **Delay after readiness:** how long the system continues holding after the readiness criterion is met.
- **Precision/recall/F1:** useful classification summaries, but not a replacement for trial outcomes.
- **Failure counts and uncertainty:** show the number and type of failures, not just averages.

The acceptable trade-off between early release and waiting is a research/supervisor decision. A predictor with a high F1 score can still be unsuitable if it causes a dangerous false release.

### Trial-level and timing interpretation

For example, imagine a trial where the person first touches at 2.0 seconds, establishes the agreed stable grasp at 3.2 seconds, and the robot releases at 3.8 seconds. Touch-detection latency is measured from 2.0 seconds; release delay after the readiness reference is 0.6 seconds. These are different quantities. A model can detect initial contact immediately and still wait appropriately to release. Define the reference event, decision event, and end/outcome separately in each metric.

For each trial, preserve the time series and annotate the reference points before aggregation. Useful views include: tactile channels over time; robot speed/gripper state; model readiness score; safety gate state; release command; and outcome/annotation. Plotting a few successful and failed trials often reveals an incorrect timestamp, label, or threshold that a summary metric conceals.

### Human-participant protocol and safety

Any experiment involving people and a robot must follow the lab's approvals and operating rules. This guide does not authorize human trials or robot motion. Before collecting human data, confirm the responsible supervisor, ethics/consent requirements, safety training, risk assessment, approved object and robot limits, emergency stop procedure, operator roles, and data/privacy plan. A pilot should be supervised and should not bypass required approvals.

Separate stages reduce risk and make problems easier to isolate: inspect stored data offline; test live sensors without commanding motion; show recommendations in shadow mode while the approved controller remains in charge; then consider robot actuation only after explicit safety review. Define stop conditions for unexpected forces, object instability, lost sensor streams, timestamp failure, or any behavior outside the approved envelope. Log aborts and safety interventions as outcomes, not as data to silently discard.

If video or identifiable participant information is recorded, store only what is approved, restrict access, use participant codes rather than names in analysis files, and follow the lab's retention/deletion procedure. Do not upload raw human/robot recordings to external AI services unless policy explicitly permits it.

## 8. A Sensible Experimental Plan

This is a starting sequence, not a frozen protocol. Safety, ethics, hardware availability, and the supervisor's decision come first.

### Stage 1: Reproduce and document the setup

- Identify robot, gripper, sensors, computer(s), cables, firmware/SDK versions, and mounting.
- Verify each sensor independently using the lab-approved startup procedure.
- Save example raw recordings and document units, shape/format, timestamps, rate, dropped samples, and calibration.
- Confirm whether both sensors can record simultaneously and whether their mounting interferes with grasping.

**Gate:** the team can reproduce sensor startup and inspect a short recording without handover actuation.

### Stage 2: Synchronize and inspect signals

- Record sensor timestamps and robot state from the available interfaces.
- Estimate clock offsets and sample delays; do not assume streams align just because they start together.
- Visualize raw GelSight frames and the wrist wrench (after bias and gravity compensation) using approved tools.
- Test contact, release, and simple controlled disturbances on a safe setup before involving human participants.

**Gate:** signals are interpretable, time-aligned sufficiently for the intended analysis, and safely stored.

### Stage 3: Pilot data and labeling

- Agree the operational readiness/success definition and annotation procedure.
- Run a small supervised pilot with a limited object set and low-risk conditions.
- Review trial videos/records, sensor quality, timing, and ambiguous labels with Vignesh.
- Adjust the protocol before collecting a larger dataset.

**Gate:** a pilot dataset contains usable examples of both readiness states and the relevant failure/variation cases.

### Stage 4: Baselines and controlled comparisons

Possible baselines, pending approval:

- A force-threshold rule on the wrist F/T signal (the baseline to beat), and a simple hand-designed contact/stability rule.
- GelSight-only temporal features plus a simple classifier.
- Wrist-F/T-only temporal features plus the same classifier.
- Fused GelSight + F/T + proprioception features/model.

Keep preprocessing, split strategy, and tuning budget fair across comparisons. Tune only on training/validation groups and evaluate once on held-out trials/participants.

### Stage 5: Carefully staged robot evaluation

Begin with recommendations displayed or logged while the existing safe policy remains in control. Only progress toward automatic release after the supervisor and robot-safety process approve it. Compare the approved baseline and candidate method under the same protocol. Log every decision and outcome. A rollback/stop mechanism and operator oversight are required.

### Stage 6: Analysis and thesis writing

Report the protocol, sensor/calibration details, splits, metrics, failures, and limitations. Explain which comparisons support or do not support each hypothesis. Do not claim human intent recognition if the labels only indicate a physical readiness proxy.

## 9. Proposed Software Architecture and Current Repository

The repository has been structured around an offline-first sequence:

1. Load a tactile sequence or trial archive.
2. Preprocess it and derive features or windows.
3. Train/evaluate a baseline readiness model.
4. Convert its estimate to a hold/release recommendation.
5. Apply a separate safety gate.
6. Replay saved trials to inspect decisions and failures.

Relevant modules currently present include:

| Area | Local implementation | What it is for |
| --- | --- | --- |
| Synthetic data | `src/tactile_handover/dataset.py` | Generate artificial sequences for pipeline testing |
| Feature extraction | `src/tactile_handover/features.py` | Basic contact summaries and temporal statistics |
| Baseline model | `src/tactile_handover/models.py` | Logistic-regression classifier and common metrics |
| Trial records/windows | `src/tactile_handover/trial_data.py` | Store sequences/timestamps and construct windows/labels |
| Release policy | `src/tactile_handover/release_policy.py` | Convert a probability to a threshold/hysteresis decision |
| Safety gate | `src/tactile_handover/safety.py` | Require model and robot/contact checks before a release command |
| Interfaces/replay | `src/tactile_handover/interfaces.py`, `replay.py` | Hardware-neutral records and offline decision replay |
| Experiments | `scripts/` and other package modules | Run synthetic comparisons, perturbations, and reports |
| ROS 2 contract | `ros2/` | Future integration message/schema scaffold |

### The current prototype's limits

- Current synthetic sequences are generated by code. They do not represent recorded GelSight Mini or Robotiq F/T measurements or validated human behavior.
- Synthetic labels are assigned by the generator, so high scores only show that a model can recover generator patterns.
- The current feature extractor is compact and generic; it is not a verified GelSight image pipeline or F/T calibration pipeline.
- The generic interface and ROS 2 files are contracts/scaffolding, not a confirmed driver or robot deployment.
- A probability threshold and rules such as “robot speed below a limit” need calibration and safety review before hardware use.
- Synthetic tests can verify code behavior and catch regressions. They cannot verify physical safety, comfort, sensor synchronization, or thesis hypotheses.

The immediate software task after hardware inventory is to adapt real sensor streams to the existing trial representation without throwing away raw data, timing, or calibration metadata. Preserve raw records so later analyses can be reproduced.

## 10. Papers and Links Vignesh Shared

The first four research links came with the initial thesis suggestion. MiTaS and sensor resources were shared later as practical and methodological context. The summaries below are study guides, not substitutes for reading the papers.

### 10.1 Core proposed handover paper

**Qin et al. (2024), “Exploring the interaction strategy and release timing for robot-to-human handovers with manually guided motion.”** *Cognition, Technology & Work*, 26(4), 639-652. [DOI / paper page](https://doi.org/10.1007/s10111-024-00773-7)

This paper studies robot-to-human handover with manually guided motion. It designs a controller that supports motion through the transfer and considers motion and energy changes to choose release timing, without adding new sensors or a learned model. Its experiments and user study are useful for understanding that release is part of a continuous physical interaction, not merely a gripper command.

**Read for:** the handover phases, how release timing is operationalized, what signals indicate the human is pulling, the baselines and outcome measures, and what assumptions differ from a GelSight + wrist F/T study.

### 10.2 Recent tactile-aware handover preprint

**Marra, Berti, Caddeo, and Natale (2026), “Temporal Tactile Encoding and Compliance for Intent-Aware Robot-to-Human Bimanual Handover.”** arXiv:2609.05282, submitted 4 September 2026. [arXiv paper](https://arxiv.org/abs/2609.05282)

The paper frames handover as multimodal. It combines RGB observations, temporally encoded tactile feedback, and proprioception in a fine-tuned vision-language-action model, alongside a compliance controller. Important hardware distinction: this paper uses a bimanual ergoCub humanoid and Xela magnetic fingertip taxels, not GelSight. It compares a full system against no-tactile and no-compliance variants in a human-subject study. The authors report complementary benefits from temporal tactile information and compliance. It is a recent preprint; treat it as a timely research direction, not settled consensus or a recipe that this thesis must reproduce.

**Read for:** the definition of taking intent/readiness, how tactile history is encoded, what compliance contributes separately, the study design, and whether their hardware/sensors and task match the local lab.

### 10.3 Tactile handover precedent

**Gómez Eguiluz, Raño, Coleman, and McGinnity (2019), “Reliable robotic handovers through tactile sensing.”** *Autonomous Robots*, 43(7), 1623-1637. DOI: [10.1007/s10514-018-09823-2](https://doi.org/10.1007/s10514-018-09823-2). The repository link Vignesh shared points to this work.

The paper presents a reliable handover mechanism on a Shadow Robot hand using BioTac tactile sensing and an effort controller. Its core idea is to use tactile force/contact information to distinguish a purposeful pull from other perturbing forces, maintain a grasp during disturbances, and release when the person pulls as intended. It is a close conceptual predecessor, but its BioTac sensor and robot-hand setup differ from GelSight and the local setup.

**Read for:** what the sensor can measure, how pull direction is distinguished from disturbance, how force/effort control is used, what failure cases are tested, and how the authors validate release reliability.

### 10.4 IEEE Xplore figures link: metadata still needs checking

Vignesh also shared [IEEE Xplore document 10000227, figures page](https://ieeexplore.ieee.org/document/10000227/figures). The page metadata could not be retrieved in this preparation, so this guide does not assign a title or claim about its findings. Open the link from the lab/network or ask Vignesh for the paper title. Do not cite it in a thesis until its exact bibliographic record is verified.

### 10.5 MiTaS: multimodal precedent (background only)

**Krohn et al. (2026), “Multi-Resolution Tactile Imitation Learning for Contact-Rich Robotic Manipulation.”** arXiv:2606.06281. [Paper and project page](https://mitas-touch.github.io/)

MiTaS combines an Intel RealSense D435 wrist camera, GelSight Mini, and Evetac on a Franka Panda with a ROBOTIS RH-P12-RN gripper. Separate convolutional encoders represent modalities; transformer-based fusion combines them; the resulting representation conditions a flow-matching policy. The paper evaluates five contact-rich manipulation tasks and reports an 80% average success rate for its full vision+GelSight+Evetac setup, compared with 31% for one vision-only baseline and 54% for a visual-tactile baseline, in its own tasks and protocol. It is valuable as evidence that this sensor combination has been run in a lab setup and that modalities can contribute at different task phases. It is an arXiv preprint, and its manipulation-policy results do not establish handover performance.

**Do not infer:** that the handover thesis must use MiTaS's full imitation-learning/flow-matching architecture, has the same robot or sensors (MiTaS uses Evetac and a Franka; our setup does not), or should repeat its five tasks. Vignesh called the setup a starting point; the handover task still needs its own focused design.

### 10.6 Evetac sensor paper (background only, not part of the current setup)

**Funk et al. (2024), “Evetac: An Event-based Optical Tactile Sensor for Robotic Manipulation.”** *IEEE Transactions on Robotics*, 40, 3812-3832. DOI: [10.1109/TRO.2024.3428430](https://doi.org/10.1109/TRO.2024.3428430). [Paper](https://arxiv.org/abs/2312.01236) and [project page with supplementary videos/software/design links](https://sites.google.com/view/evetac)

This paper explains the event-based tactile sensor, marker tracking, online touch processing, vibration/shear measurements, and learning-based slip detection/control. It is kept as background for event-based sensing, history windows, labeling discipline and timing metrics. Its slip-detection task is not the same as predicting human handover readiness.

### 10.7 Sensor and compute documentation

- [GelSight Mini product page](https://www.gelsight.com/products/gelsightmini/): product-level overview and software/robotics compatibility claims. Confirm those details against the exact lab unit and installed version.

### 10.8 What the Papers Actually Establish

These papers address neighboring questions, not one identical system. Keep their evidence separate:

| Work | Robot / sensing | Decision studied | Useful transfer to this thesis | Not evidence for |
| --- | --- | --- | --- | --- |
| Qin et al. (2024) | Domestic service robot; manually guided motion; no added tactile sensor | Motion/energy-aware release timing | Handover phases, force/motion cues, release timing and user-facing outcomes | GelSight + F/T fusion |
| Gómez Eguiluz et al. (2019) | Shadow Robot hand with BioTac tactile sensors | Detect intended pull vs. disturbance and release/maintain grasp | Directional contact cues, grasp effort, tactile release precedent | Optical sensors or the local robot |
| Funk et al. (2024), background | Franka Panda, gripper and Evetac | Event-based tactile sensing, slip detection/prediction, grasp control | Contact features, temporal evaluation, real-time issues | Human handover readiness; our sensors |
| Krohn et al. (2026), MiTaS, background | Franka Panda, RH-P12-RN gripper, RealSense D435, GelSight Mini and Evetac | Contact-rich object manipulation by imitation learning | Multimodal tactile setup, rates, fusion ablations | Human-subject release timing; our robot/sensors |
| Marra et al. (2026) | ergoCub humanoid, RGB, Xela taxels and proprioception | Learned bimanual handover release with compliance | Temporal evidence, negative/hold trials, ablation and human study metrics | GelSight + F/T performance or this lab's hardware |

The strongest thesis logic is not “paper X already solved our exact problem.” It is: earlier work studies release timing and tactile handover using other sensors; force-aware release (arXiv 2502.17834) exists but without a real gripper; the new work tests a learned release on a parallel gripper from GelSight + wrist F/T + proprioception, with careful hold-vs-release tests. Your thesis contribution should be defined at the intersection that the supervisor approves.

### 10.9 Detailed Reading Notes: Release-Timing Paper

The 2024 paper's useful conceptual contribution is that a handover can be treated as a continuous exchange with robot support maintained during guided motion, rather than a robot moving to a fixed pose and opening the gripper. The person can pull the object toward a useful location. Release timing must work with this motion and should avoid forcing the receiver to fight the robot.

When reading it, make a one-page diagram of the controller's phases and list every signal used to trigger or delay release. Separate three kinds of evidence: the human's pull, the robot/object motion response, and the controller's internal effort/energy. Ask whether each can distinguish a deliberate take from a bump or an incorrectly directed force. Then note how that method differs from a tactile-history classifier and what metrics make “smooth” or “appropriate timing” observable.

Questions for your notes:

- Is the person's hand guiding the robot, or is the robot following a planned trajectory?
- Is the decision an explicit readiness probability, a threshold/rule, or a force/motion event?
- What happens when the person's movement is weak, interrupted, or in an unexpected direction?
- How is the acceptable release time defined and evaluated?
- What additional sensing would help, and what complexity would it add?

### 10.10 Detailed Reading Notes: Tactile Handover Precedent

The 2019 BioTac work is particularly valuable because it separates a purposeful pull from other perturbing forces. A force acting on the object does not automatically mean “the person is taking it.” The controller estimates contact applied to the object and uses direction/effort logic to decide whether to keep a stable grasp or release. This gives a concrete precedent for why direction, persistence, and context matter more than a single force magnitude.

Compare it with your candidate system on: sensor type and placement; whether it estimates physical force; how it distinguishes pull from disturbance; how it maintains grasp before release; what the control loop does after release; and the failure cases. BioTac is a different sensor and the Shadow hand is a different platform, so transfer the research ideas, not numeric thresholds or implementation settings.

### 10.11 Detailed Reading Notes: Evetac (background only)

The Evetac work has two layers: a sensor contribution (sparse events from an event camera behind a dotted gel, dot tracking, low-dimensional features) and a slip application (a learned detector used in a closed-loop grasp controller). Its 1000 updates per second come from grouping events into 1 ms intervals, not from a 1000 fps camera. Take the method lesson only (validate the sensor output, define labels, test new objects, then close the loop); do not read its slip results as expected handover accuracy, and note that Evetac is not part of the current setup.

### 10.12 Detailed Reading Notes: MiTaS

MiTaS (background only) uses a Franka Panda, a two-finger Robotis gripper, one GelSight Mini and one Evetac on separate fingers, and an Intel RealSense D435 wrist camera. It records 30 teleoperated demonstrations per task and evaluates policies over 20 episodes in five contact-rich tasks. Its control rate is 15 Hz. In that paper, observations are sampled at 25 Hz for RGB and GelSight and Evetac is represented as a 16-frame history from a 200 Hz stream for each policy observation. These are paper-specific settings.

MiTaS uses convolutional stems to encode each modality, transformer attention to fuse their tokens, and a flow-matching policy to predict chunks of end-effector motion. The paper asks what sensor combination helps manipulation and how attention changes during task stages. That is different from a low-dimensional release decision. For this thesis, the valuable parts may be the sensor mounting, data capture, synchronization, modality ablation, and the principle of preserving different temporal resolutions. The large policy should be treated as optional and likely out of scope unless the supervisor explicitly requests it.

The paper itself reports failures and limitations; the average does not guarantee every task succeeds. Evetac alone was weak on some tasks requiring in-hand localization; GelSight and Evetac were complementary. Co-training helped selected tasks and hurt others. This is a good reminder that sensor fusion is a hypothesis to test, not an automatic improvement.

### 10.13 Detailed Reading Notes: 2026 Temporal Tactile Handover Preprint

This paper is the closest recent match to the research question, but its hardware is not the proposed local pairing. Its tactile input comes from Xela fingertip sensors: magnetic taxels are processed to estimate three-axis fingertip force. Those estimates are available at about 70 Hz; a force-calibration dataset is collected per finger using an indenter and a force-controlled robot. The policy receives RGB, proprioception and tactile information. Eight people provide demonstrations; 10 different participants take part in evaluation. The robot is the bimanual ergoCub humanoid, and the policy is a fine-tuned GR00T VLA model at 10 Hz.

The key representation is temporal tactile encoding (TTE). Rather than feed the current estimated force only, it encodes a causal window of 64 samples across two hands and 12 force values per hand, covering about 0.9 seconds, into a 24-dimensional embedding. A separate ablation on held-out disturbance episodes found far fewer false opening-threshold crossings with TTE than with instantaneous forces. In the human study, the full TTE+compliance condition reported 93% trial success, 92% within the 2.8-second timing criterion, 1.70-second median release delay, and 4.07 N peak pull force; those are this paper's results, not forecasts for your project.

The clean scientific logic is its ablation: keep the broader policy/task stable while comparing (1) tactile history plus compliance, (2) compliance without tactile, and (3) tactile history without compliance. This separates the release-decision contribution from the physical interaction contribution. For a smaller engineering thesis, one might simplify the policy while retaining the ablation logic. The study also contains difficult hold trials: accidental contact, taps, wrong-direction pushes, brief transient pulls, and disturbances. These test whether a system can correctly **not** release.

Limitations to discuss: it is a recent preprint, the task is a package handover on a specific humanoid, the tactile sensors are not GelSight Mini + wrist F/T, participant counts are limited, and the learned large policy may not be feasible or necessary locally. Its metrics and trial design are useful references, not a mandate to copy its equipment, model, or exact protocol.

### Recommended reading order

1. Read the 2024 manually guided release-timing paper for the core handover control problem.
2. Read “Reliable robotic handovers through tactile sensing” for a direct tactile handover precedent.
3. Skim the Evetac sensor paper (background only).
4. Read MiTaS for a multimodal tactile setup (background; it uses Evetac, which we do not).
5. Read the 2026 handover preprint for a recent alternative using tactile history and compliance.
6. Verify and then read IEEE Xplore document 10000227 once its title is known.

For each paper, write down: task, robot, sensors, target/label, policy/model, baselines, participants/trials, metrics, failures, limitations, and the one idea relevant to your thesis. Do not copy reported success rates across different tasks as if they were directly comparable.

## 11. Theory and Skills to Learn, in Priority Order

### Learn before the first data collection

- **Python and NumPy:** arrays, shapes, timestamps, plotting, file I/O, and debugging.
- **Linux/terminal and Git:** launch the lab software, record exact versions, and keep changes reversible.
- **Basic ROS/ROS 2 concepts if used by the lab:** nodes, topics, messages, timestamps, recording/playback. Learn the version actually installed rather than studying every ROS feature.
- **Sensor fundamentals:** image-based tactile deformation for GelSight; 6-axis wrench, bias and gravity compensation for the wrist F/T sensor.
- **Experimental safety and protocol:** operate only under the lab's training and supervision.

### Learn as the dataset takes shape

- **Signal processing:** normalization, filtering only when justified, sliding windows, time alignment, missing samples, and sampling rate.
- **Supervised classification:** labels, train/validation/test roles, class imbalance, precision/recall, calibration, and grouped splits.
- **Evaluation design:** ablations, baselines, uncertainty, repeated trials, and reporting failures.

### Learn only if the chosen method needs it

- **Computer vision:** image features or learned encoders for GelSight images.
- **Deep temporal models:** CNN/RNN/transformer models if the real data and sample size justify them.
- **Robot control:** compliance/impedance concepts and robot APIs only to the level required by the approved lab implementation.
- **Advanced imitation learning / VLA / flow matching:** not a prerequisite unless Vignesh explicitly selects it as part of the thesis question.

You do not need to master all of robotics before starting. You need enough foundations to safely operate the existing setup, understand what the signals mean, make a valid experiment, and explain what your model can and cannot conclude.

## 12. Questions to Resolve at the Next Supervisor Meeting

1. Is the thesis topic formally available and approved for me, and what is its working title?
2. What is the single main research question and the expected thesis contribution?
3. Which GelSight Mini adapter print, Robotiq FT 300-S and gripper setup are ready to use? Who can onboard me to them?
4. What does “combine” mean in the first experiment: simultaneous fusion of GelSight + F/T + proprioception, or separate comparisons first?
5. Which computer, operating system, SDKs, ROS/ROS 2, and repository should I use? Is any camera needed at all?
6. Which robot and sensor signals can be recorded, at what rates, and with what synchronization support?
7. How should we define and annotate readiness, safe release, successful transfer, and premature release?
8. What is the safe first pilot: object, motion, operator, number of trials, and conditions?
9. Is a human-subject study planned? What ethics approval and safety training are prerequisites?
10. Which baselines and metrics will satisfy the thesis, and what is the fallback if a sensor/model is unreliable?
11. What are the milestones, submission date, meeting cadence, and expected thesis format?

## 13. Glossary

| Term | Beginner-friendly meaning |
| --- | --- |
| Handover | Transfer of an object between a robot and a person |
| Robot-to-human | The robot initially holds the object and offers it to a person |
| Tactile sensing | Measuring physical interaction at a contact surface |
| Vision-based tactile sensor | A camera observes deformation of a sensing surface to infer contact |
| Wrench (wrist F/T) | Six numbers from a force/torque sensor: force along x, y, z and torque about x, y, z |
| Contact patch | The region where two surfaces touch |
| Normal force | Force perpendicular to a contact surface |
| Shear force | Force parallel to a contact surface |
| Slip | Relative sliding at a contact, often indicating an unstable grasp |
| Proprioception | The robot's internal state, such as joint positions or motion |
| Compliance | The robot yields to physical interaction rather than behaving rigidly |
| Temporal window | A short recent sequence used to interpret how a signal changes |
| Readiness label | The agreed annotation that the physical transfer is ready for release |
| Baseline | A simple/reference method used to judge whether a new method adds value |
| Ablation | A controlled comparison that removes one component, such as one sensor |
| Data leakage | Information from the test data or future time accidentally influencing training/evaluation |
| False release | A release recommendation made before the accepted safe condition |
| Hysteresis | Different thresholds for entering and leaving a state to reduce rapid toggling |
| ROS 2 | Middleware commonly used to connect robot components, sensors, and programs |
| VLA | Vision-language-action model; a model family, not automatically required for this thesis |

## 14. What Is Outside This Thesis Unless the Supervisor Expands It

- Supermarket shelf restocking. That was not the topic Vignesh proposed in the messages included here.
- General object recognition, navigation, or autonomous mobile manipulation.
- Rebuilding the entire MiTaS flow-matching imitation-learning system.
- A general-purpose human-intent detector or claims about a person's mental state.
- A commercial-ready or certified safety system.
- A specific GelSight + F/T fusion model, VLA model, deep architecture, or ROS 2 deployment before the experiment is agreed.
- Adding a camera (e.g., ZED/stereo) to the setup; none is currently in scope.

Keep the thesis narrow: **measure tactile/robot evidence during object transfer, define a release-readiness problem, test a safe baseline and a small number of justified alternatives, and report real experimental outcomes and limitations.**

## Sources and Verification Notes

- Vignesh Prasad's messages dated 13-21 September 2026, as provided in the conversation: proposed robot-to-human release timing; first suggested GelSight+Evetac; start from existing lab hardware; MiTaS as a setup reference. The plan has since moved to GelSight Mini + wrist F/T (Robotiq FT 300-S) + proprioception on an xArm 850 with a Robotiq 2F-140 (project notes, IROS plan doc).
- Local project files: `README.md`, `papers_reading_summary.md`, `config.yaml`, and modules under `src/tactile_handover/`. These describe the present software prototype and its synthetic-data boundary.
- Bibliographic details and abstracts checked against the linked publisher/arXiv pages where available. The IEEE Xplore document page did not expose metadata in this preparation and remains intentionally unidentified.
- The MiTaS reported results describe the specific paper's tasks and protocol. They are not expected performance for this handover thesis.