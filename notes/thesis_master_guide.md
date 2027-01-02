# Tactile-Aware Robot-to-Human Handover: The Complete Guide

**Prepared:** 31 Dec 2026, for the meeting with Rickmer and Vignesh in the first week of January 2027.

**Status:** Everything we know and did up to now, every paper Vignesh and Rickmer pointed us to, the approach we chose and why, and what comes next. Written from the basics. Where something is not verified it says so ("unverified" or "not read yet").

## 0. How to Use This Guide

- Part A (sections 1-3) explains the problem and every basic idea you need: what a handover is, what "release" means, what each sensor measures, and the small amount of mechanics and machine learning you need.
- Part B (sections 4-6) summarises every paper, one by one: what problem it solves, how, how it measures success, the numbers, and what we take from it. Then it groups the papers into families of approaches.
- Part C (sections 7-9) explains our approach: what it is, why we chose it, why we do not use the other approaches, and exactly how we will use it, step by step.
- Part D (sections 10-13) covers what we already built, the plan and timeline, how to prepare for the meeting, and a glossary.

If you only have one hour: read sections 1, 7, 8 and 12.

> One-sentence summary of the thesis: we want a robot arm with a parallel gripper to learn the right moment to open its gripper when a person takes an object from it, using a GelSight Mini tactile sensor on one finger, a force/torque sensor at the wrist and the robot's own joint data, and we want to show that the tactile sensor makes this safer (fewer drops) without making it slower, especially for light objects.

# Part A: The Basics

## 1. The Problem in Plain Language

### 1.1 What is a robot-to-human handover?

A handover is when one agent gives an object to another. In a robot-to-human handover the robot holds an object (a cup, a tool, a box) and a person takes it. It has three phases:

1. **Approach (reach):** the robot moves the object towards the person, to a handover position.
2. **Transfer (shared grasp):** both the robot and the person are holding the object at the same time. The weight slowly moves from the robot to the person.
3. **Release and retreat:** the robot opens its gripper and moves away. The person now carries the object alone.

The thesis is about the end of phase 2: **when exactly should the robot open its gripper?**

### 1.2 Why is the release moment hard?

There are two ways to get it wrong:

- **Too early (false or premature release):** the robot opens before the person really holds the object. The object drops. This is a safety problem (a falling knife, hot coffee) and the worst failure.
- **Too late (late release):** the person is holding the object firmly but the robot keeps gripping. The person has to pull hard against the robot. It feels unnatural, slow and sometimes scary. Not dangerous, but annoying, and it makes people not trust the robot.

So there is a **trade-off between safety and speed**. A robot that waits very long never drops anything but is slow. A robot that releases at the first touch is fast but drops things. A good release method should be both safe and fast.

There are also tricky situations where the robot should **keep holding** even though there is contact:

- the person only **taps** or touches the object briefly,
- the person **pushes** it in the wrong direction or bumps it,
- the person grabs it but does not pull yet (still deciding),
- a short **tug** that is not a real take.

A good method must release when the person really takes it and hold in all these other cases. We call these "hold trials" or "should-hold cases". They are the only way to measure false releases.

### 1.3 How do humans do it?

Studies of human-human handovers (Chan 2012, Khanna 2023, Controzzi 2018) show:

- The giver lowers their grip force while the receiver increases theirs. The two grip forces cross at some point; the giver releases around then.
- The giver feels the **load share**: how much of the object's weight they still carry. When the receiver takes the weight, the giver's load drops.
- The transfer is quick: on average about 500 ms (Khanna 2023).
- Humans use touch: they feel the receiver's fingers pulling through the object (slip, shear at the fingertips).
- Light objects are released faster (Khanna 2025).

Robots copy these cues: the load drop (from a wrist force sensor), the pull force, and (in our case) the contact at the fingertip (from a tactile sensor).

### 1.4 What exactly is our thesis question?

From Vignesh's IROS 2027 plan:

- **Research question:** can a robot with a parallel gripper learn when to release during a robot-to-human handover from tactile (GelSight Mini), wrist force/torque and proprioception (robot joint) data, and is it better than force-only methods?
- **H1 (core):** adding the tactile sensor reduces false releases without making release slower.
- **H2 (core):** it still works for light objects, where wrist-force rules fail (Khanna 2025).
- **H3:** users prefer it (questionnaire).
- **H4 (stretch goal):** how fast the gripper should open.

The paper we extend: Khanna et al. 2025 (arXiv 2502.17834). They learned force-based grip release, but on a Baxter robot with a simple gripper and only a wrist force sensor. Our novelty: a real parallel gripper + GelSight tactile + wrist F/T + proprioception, learned.

## 2. Our Hardware and What Each Sensor Measures

### 2.1 The setup

| Part | What it is | Notes |
| --- | --- | --- |
| UFactory xArm 850 | 6-axis robot arm | Controlled with the xArm Python SDK. Xinyu runs it in the lab. |
| Robotiq FT 300-S | 6-axis force/torque sensor at the wrist | Measures 3 forces (Fx, Fy, Fz) and 3 torques. Read via ROS on the lab PC (Xinyu). |
| Robotiq 2F-140 | Two-finger parallel gripper, 140 mm stroke | Only takes position, speed and force set-points. No live force control. |
| GelSight Mini | Camera-based tactile sensor | On one finger, mounted with a 3D-printed adapter (designed by Vignesh, printed). The other finger is stock. |
| Lab PC | Runs ROS, the SDK and our code | Demo of Xinyu's setup pending. |

Adapter facts (from the CAD): largest object 118.9 mm (stock gripper 140 mm). The grasped object sits 10.5 mm off-centre towards the stock finger, so the tool centre point (TCP) must be offset by 10.5 mm. Print in PETG or nylon-CF (not PLA, the grip force is about 125 N). Not test-printed by the CAD author, but you printed it.

### 2.2 Wrist force/torque sensor (F/T): what it measures

The FT 300-S sits between the robot flange and the gripper. It measures the total wrench (forces + torques) acting on everything below it: the gripper, the object and anything touching the object.

- When the robot holds an object still in the air, the sensor reads the weight of gripper + object (gravity), mostly in the vertical direction.
- We **zero (bias)** the sensor with the empty gripper and **compensate gravity** so we only see the object and the human.
- When a person starts taking the object, they lift some of the weight and pull. The measured vertical load drops (load share goes down) and a pulling force appears in the pull direction.

**Load share** = how much of the object's weight the robot still carries (100% = robot holds everything, 0% = human holds everything).

**Pull force** = the force the human applies in the direction away from the robot.

Why F/T alone is not enough:

- For **light objects** (e.g. 90 g) the change in load is tiny, close to the sensor noise. Khanna 2025 saw false early releases because of this. FT 300-S noise is roughly 0.1-0.2 N (from the datasheet; check our unit). A 90 g object weighs only ~0.9 N in total.
- A **light touch and a firm grasp can give almost the same force** (Li 2026). The F/T sensor sees the total force, not how the person holds the object.
- Bumps, the robot's own accelerations and cable forces also show up in the signal.

### 2.3 GelSight Mini: what it measures

A GelSight is a small camera looking at a soft, transparent gel pad with a reflective (painted) skin and coloured LEDs. When something presses into the gel, the gel deforms and the camera sees the shape of the contact in very high detail.

From the GelSight image we can get:

- **Contact area and shape:** where the object touches the finger.
- **Pressure distribution:** how deep the gel is pressed (with photometric stereo you can even get depth maps).
- **Shear and slip:** if there are markers (dots) on the gel, their movement shows sideways (tangential) forces. When the human pulls the object, the object drags the gel sideways. When it starts to slip, the markers move in a typical pattern.
- **Changes over time:** small vibrations or the start of slip, which come before the object actually moves.

Why this helps with release:

- When the person grasps and pulls, the object is pulled out of the robot's fingers. This shows up as **shear and incipient slip at the fingertip**, even when the wrist force change is small (light objects).
- A tap or a push looks different on the gel (short, different direction) from a real pull.

Limits: GelSight measures only one finger's local contact, it gives images (large data, needs feature extraction or a CNN), its frame rate is limited (~25-30 fps; check our unit), and gel wear and lighting can change readings.

### 2.4 Proprioception (robot state)

Proprioception = the robot's knowledge of its own body: joint angles, joint velocities, end-effector position and velocity, gripper opening. It tells us, for example, whether the arm is being pulled (if the arm is compliant), where the hand is, and whether the gripper is closed on the object. Marra 2026 and Li 2026 both use the robot's own motion as a signal.

### 2.5 Compliance: why the arm should "give way"

If the arm is completely stiff, a person who pulls the object only feels a wall. With **compliance** the arm yields a bit in the direction of the pull, like a human arm. Two ways:

- **Impedance control:** the robot behaves like a spring-damper around a target position (needs torque control).
- **Admittance control:** we measure the force with the F/T sensor and move the arm a bit in that direction (works with position control). The xArm's built-in impedance mode expects UFactory's own F/T sensor, so with the Robotiq sensor we run **admittance from our own loop**. One user reported jitter with this pairing (unverified).

Marra 2026 found compliance was essential: without it, success dropped from 93% to 82% and satisfaction from 6.2 to 4.7.

### 2.6 Hardware limits that shape our design

- The 2F-140 only takes **position, speed and force set-points**. We cannot do fine continuous force control while opening. So "release" is a single command: open at a chosen speed. This makes the problem a **decision problem (when to send "open")** rather than a continuous control problem. H4 (how fast to open) is limited to choosing the speed set-point.
- The GelSight is on **one finger only**.
- The F/T sensor is not the one the xArm firmware expects, so compliance must be our own admittance loop.

## 3. Theory You Need

### 3.1 Forces in a shared grasp

While both hold the object, the object is (almost) still, so all forces balance:

weight of object = robot's vertical force + human's vertical force

As the human lifts, the robot's share goes down. The wrist sensor sees this as a drop in the vertical force. Friction at the fingers: the robot's fingers hold the object by friction. The maximum friction force = friction coefficient x grip (normal) force. If the human pulls with more than that, the object slips. GelSight sees the shear long before full slip.

### 3.2 Time series and windows

Sensors give a stream of values over time (F/T at ~100 Hz, GelSight at ~25 fps, joints at ~100 Hz or more). A single moment is noisy and ambiguous: a tap and a real pull look the same in one frame. So we look at a **window**: the last N samples (e.g. the last 0.2-1 s). Marra 2026 showed this matters: with instantaneous force their system crossed the release threshold 51 times in 10 episodes, with a 0.9 s window only 3 times.

**Causal window:** only use past data, never future data, because the robot must decide in real time.

**Synchronisation:** each sensor has its own clock and rate. We timestamp everything and align the streams (our code: `align_stream`).

### 3.3 Classification, probability, threshold

We train a **classifier**: input = features from the window, output = probability that "it is now safe to release". Then a **threshold**: if the probability > threshold (e.g. 0.6) for long enough, send "open".

- A **higher threshold** means fewer false releases but slower releases.
- A **lower threshold** means faster but more false releases.

So by sweeping the threshold we get a **safety-vs-speed curve**. Comparing methods means comparing curves: method A is better if at the same false-release rate it releases faster. This is how we test H1.

Models in our code so far: **logistic regression** (a simple linear classifier on window features) and a small **MLP** (neural network). Later, if the data allows: temporal models (1D-CNN, GRU/LSTM) or a CNN on GelSight images.

### 3.4 Labels: what is the "right" answer?

To train and evaluate we need a label for each moment: release OK or not yet. Options:

- **From the F/T signal:** release OK when the human carries e.g. 80% of the weight (load share < 20%). Easy and automatic. Problem: then an F/T rule has an unfair advantage, because the label is made from the same signal. We saw exactly this in our simulation.
- **From human-human data:** when a human giver releases (Khanna 2023/2025).
- **From expert video annotation:** experts judge when the person firmly holds the object (Li 2026, Fleiss' kappa 0.80).
- **From teleoperation:** an operator decides when to release (Marra 2026, operator released ~1 s after the person said "pull").
- **From the protocol:** in should-hold trials the right answer is "never release"; in should-release trials "release after the person pulls".

The label source is still an **open decision** for the meeting.

### 3.5 Metrics: how do we measure success?

From the papers (section 5) the useful metrics are:

- **Success rate:** % of trials where the right thing happened (released and the person had it, or held in a hold trial).
- **False release rate:** % of hold trials (or all trials) where the robot released too early.
- **Release delay:** time from the moment the person really holds/pulls to the moment the robot opens. Usually report the median.
- **Success within a time limit:** release counts as a success only if it happened within T seconds (Marra: 2.8 s).
- **Peak pull force:** how hard the person had to pull before the robot let go (lower = smoother).
- **Drop count.**
- **Subjective:** Likert ratings (1-7) for naturalness, safety, ease; workload (NASA-TLX); usability (SUS); which method was preferred.

### 3.6 Splits and fairness

- Split data **by trial** and ideally **by participant**, so the test data really is new.
- Compare all methods on the **same trials, labels and splits**.
- Report **per weight class** (light / medium / heavy) for H2.

# Part B: The Papers

## 4. Every Paper, One by One

Who pointed us to what:

- **Vignesh** (supervisor): the base paper Khanna 2025 (arXiv 2502.17834), the IROS plan with Marra 2026, Li 2026, Rayamane 2023 and the reading list (Khanna 2022, Chan 2012/2013, Medina 2016, Controzzi 2018, Costanzo 2021, Penzotti 2025), plus the earlier links: Qin 2024, Gómez Eguiluz 2019, MiTaS, Evetac, UMI, the Khanna human handover dataset and his Notion page "Multimodal-Intuitive-HRI".
- **Rickmer** (tactile sensors, co-advisor): MiTaS is his paper (with Vignesh). He asked for full BibTeX and a detailed overview of approaches and metrics. That is the LaTeX related-work draft (latex/) and this guide.

Status legend: **Read** = checked in the paper. **Partly** = abstract, HTML or summary only. **Not read** = paywalled or blocked; only what other papers or the plan say about it.

### 4.1 Khanna, Björkman, Smith 2025: Impact of Object Weight in Handovers (the base paper)

- **Reference:** arXiv 2502.17834, KTH Stockholm. Status: Read (release part checked in the PDF).
- **Problem:** their earlier learned release method (Khanna 2022/2023) worked for the object it was trained on, but not for objects of other weights.
- **Human data:** new human-human handovers with the sensor baton at 1.0-2.0 kg (3235 handovers) plus a YCB object set from 8 g to 2.06 kg. Motion capture at 120 Hz, F/T sensors in the baton.
- **Findings from human data:** heavier objects -> slower arm motion and later release; the lightest object always had the fastest release and transfer. Correlation of average acceleration with weight r = -0.60.
- **Robot part 1, adaptive motion:** Baxter robot hands over three identical-looking boxes (0.09 / 0.9 / 1.18 kg) and adapts its arm acceleration to the weight. 20 participants. Measured with 7-point Likert and paired t-tests. Result: people could anticipate the weight (p < 0.001) and found it helpful, but naturalness, safety and confidence did not improve.
- **Robot part 2, learned grip release "GR 2.0":** a VAE-LSTM classifier. Input: a 100-step window (833 ms at 120 Hz) of load share force Fy, pull force Fz and the object weight, from the wrist sensor. Label: 1 if the window ends after the human giver's release start (from human data). Pre-trained on 0.8 and 1.8 kg, fine-tuned on 1.0-2.0 kg. For objects under 0.8 kg (outside training data) it falls back to a pull-force threshold Fy < 4 N.
- **Baselines:** load-share release (release when the robot's share < 50%) and pull-force release (Fy < 4 N).
- **Metrics:** in every handover they log when each of the three strategies would have triggered, so they can say which is fastest; how often a strategy never triggered; 7-point Likert (ease of taking, drop likelihood, naturalness, safety); choice of most natural / preferred / safest. Each object was taken 4 times per strategy.
- **Results:** GR 2.0 was the fastest in 225 handovers (62.3%) for 0.9 kg and 255 (70.8%) for 1.18 kg. The pull-force rule did not trigger at all in 92 / 85 handovers. Most participants preferred GR 2.0 for medium and heavy objects. **For the light 0.09 kg object:** preferences were mixed, and the load-share rule sometimes released before the person had the object, because "the loadshare forces remained below the interaction sensor's noise threshold". No object was actually dropped.
- **What we take:** the problem framing, the window-based classifier idea, the baselines (load share, pull force), and the evidence for **H2**: wrist force is unreliable for light objects.
- **Limits (why we extend it):** Baxter with a simple gripper, wrist force only, no tactile, no hold trials, light objects not solved.

### 4.2 Khanna, Björkman, Smith 2023: A Multimodal Data Set of Human Handovers

- **Reference:** arXiv 2304.02154, dataset on github.com/paragkhanna1/dataset. Status: Read.
- **What:** 26 people (13 pairs) handed over a 3D-printed baton with three F/T sensors (one measures the interaction between the two people, two measure each person's grip force), with motion capture. Settings: normal 0.8 kg, heavy 1.8 kg, giver with eyes closed. **8672 handovers.**
- **Findings:** transfer takes ~500 ms on average; heavier objects -> longer transfer and later release; the load-share shift happens after the grip forces cross.
- **Robot use:** an LSTM on a 833 ms window of the Baxter wrist wrench, labelled "release" in the last 250 ms before the grip forces cross. Tested with 20 participants against load-share and pull-force rules: faster with the training object and ranked most natural by 95% of participants.
- **What we take:** a possible source of labels or pre-training data; typical timing (~500 ms); the design of the baton experiment.

### 4.3 Khanna, Björkman, Smith 2022: Human Inspired Grip-Release Technique for Robot-Human Handovers

- **Reference:** IEEE-RAS Humanoids 2022, pp. 694-701. Status: **Not read** (paywalled). Known from the 2023 and 2025 papers: this is where the first LSTM release strategy and the robot user study come from (the "95% most natural" result). On the reading list.

### 4.4 Li, Shao, Hsu 2026: Active Contact Sensing for Robust Robot-to-Human Object Handover

- **Reference:** arXiv 2605.04610 (NUS). Status: Read (results checked in the PDF).
- **Problem:** with a wrist force sensor, a light accidental touch and a firm grasp can look almost the same.
- **Approach:** Franka FR3 arm, Franka Hand gripper, ATI wrist F/T sensor. Force only, no tactile. Once there is contact, the robot makes **small vertical probing motions** (+/-2 cm) and watches how the human's force responds. It fits an online **Bayesian linear model** (gripper velocity -> human force). It releases when the model says with 99% confidence that the person could both carry the object's weight and push back against the robot. Probing motions are chosen to give the most information. No training data needed.
- **Ground truth:** three experts watch the videos, blind to the method, and judge whether the grasp was firm at release (Fleiss' kappa = 0.80, majority vote).
- **Study:** 12 blindfolded participants, 30 rigid objects (YCB etc.), 10 trials per method per person.
- **Baselines:** ForceThr (release when force > 1 N) and WeightThr (release when the load drops below 20% of the weight or an upward force >= max(0.8 x weight, 0.5 N) appears).
- **Results:** success (firm grasp at release) 97.5% vs 67.5% (ForceThr) and 65.0% (WeightThr). ForceThr released too early, often right after first contact. WeightThr released **light objects too early** (small upward pushes already exceed their weight) and failed to release heavy ones. Questionnaires: RTLX (workload, lower is better) 34.6 vs 28.9 (ForceThr) vs 39.3; SUS (usability, higher is better) 63.5 vs 67.9 vs 56.5. The simple threshold scored slightly better on both, and some people found the probing "takes too long".
- **What we take:** very strong argument for H1/H2 (force thresholds fail on light touches and light objects); the expert-video success definition; RTLX/SUS questionnaires. Their success measure ignores time, and they say themselves that probing slows the handover.
- **Why not our main method:** it needs probing motions (slower, feels odd), it only models the vertical direction, it uses rigid objects only, and it ignores the extra information a tactile sensor gives.

### 4.5 Marra, Berti, Caddeo, Natale 2026: Temporal Tactile Encoding and Compliance for Intent-Aware Bimanual Handover

- **Reference:** arXiv 2609.05282 (IIT Genova). Status: Read (HTML; table numbers verbatim).
- **Approach:** humanoid robot ergoCub holds a box with both hands. Sensors: head camera (RGB), proprioception, and Xela magnetic tactile fingertips (7 taxels each, 3-axis force per fingertip). Policy: the GR00T-N1.5 vision-language-action model (a large pretrained robot foundation model), fine-tuned by imitation learning from teleoperated demonstrations (8 people x 50 demos), which include hold cases.
- **Two key parts:** (1) **Temporal Tactile Encoding:** a separate autoencoder compresses the last ~0.9 s of fingertip forces into 24 numbers. (2) **Compliance:** the hands yield in the direction of the person's pull.
- **Hold cases tested:** grasp without pulling, taps, continuous wrong-direction forces, short transient pulls. Release cases: normal pull, weak or slow pull, repeated pulls, pulls after the robot bends.
- **Metrics:** offline, how often instantaneous force vs temporal encoding crosses the release threshold (51 vs 3 times in 10 hard episodes). User study: 10 new participants, 3 policies, 10 trials each (5 release, 5 hold), 300 trials. Success; success within Tr = 2.8 s (mean + 2 std of human release delays); median release delay; peak pull force; Likert 1-7; preferred; safest.
- **Results (full / no temporal encoding / no compliance):** success 93 / 54 / 82%; success within 2.8 s 92 / 45 / 80%; median delay 1.70 / 2.35 / 2.00 s; peak pull force 4.07 / 4.67 / 4.74 N; satisfaction 6.2 / 3.3 / 4.7; preferred by 9 of 10; rated safest by 10 of 10.
- **What we take:** the **most complete metric set** (we adopt it); the idea that a **time history of tactile data** is key; explicit hold trials; compliance.
- **Why not our main method:** humanoid hands with taxel fingertips (we have a parallel gripper with GelSight); a huge foundation model (needs GPUs and many demos; we will have maybe a few hundred trials); bimanual box task.

### 4.6 Rayamane, Munguia-Galeano, Tafrishi, Ji 2023: Towards Smooth Human-Robot Handover with a Vision-Based Tactile Sensor

- **Reference:** TAROS 2023, Springer LNCS, pp. 431-442 (Cardiff). Status: **Partly** (full text blocked; from search snippets and the plan).
- **Approach:** a two-finger gripper with a low-cost camera-based tactile sensor (a latex skin with markers, a camera tracks the markers). The marker movement is processed and the gripper opens when it passes a **fixed threshold**. Sensitivity is a tuning parameter. Vignesh's plan says the gripper is a Robotiq (**unverified**).
- **Evaluation:** exploratory study, 10 participants, 8 objects (rigid and deformable, e.g. raspberries, dough): **94% success**, lowest for a cable. Users found handovers less difficult when the sensitivity was lowered.
- **What we take:** the closest hardware to ours (gripper + optical tactile). Shows that optical tactile sensing works for release.
- **Why not our main method:** a fixed threshold, not learned; no F/T fusion; no hold trials; small exploratory study.

### 4.7 Gómez Eguiluz, Rañó, Coleman, McGinnity 2019: Reliable Robotic Handovers through Tactile Sensing

- **Reference:** Autonomous Robots 43(7), 1623-1637. Status: Read (local PDF).
- **Approach:** Shadow Hand (humanoid hand) with BioTac tactile fingertips. An effort controller keeps the contact forces near a reference so the grasp survives bumps. When the load changes, the force direction at each finger is estimated (Kalman filter) and classified with a Bayesian classifier into backward / forward / up / down pull or "joint grasp" (both hold, no intended pull). The hand releases only if "backward" (the receiver pulls towards themselves) wins for longer than a time t_th.
- **Evaluation:** no user study; pulls applied by hand on 3 foam objects (2 not seen in training); 48 trials + 12 joint-grasp trials. Metrics: direction classification accuracy vs t_th (81.6% at 0 s, 95.3% at 0.15 s, 96.8% at 0.25 s), time to correct detection (0.27 s mean at t_th = 0.25 s), false positives (1% at 0.15 s, 0% at 0.25 s), confusion matrices.
- **What we take:** the explicit **trade-off between responsiveness and false releases** through a time window, exactly like H1; the idea that the **direction** of the pull matters, not just its size.
- **Why not our main method:** a dexterous hand with BioTac, hand-designed classes, tiny dataset, no real users.

### 4.8 Qin et al. 2024: Exploring the Interaction Strategy and Release Timing for Robot-to-Human Handovers with Manually Guided Motion

- **Reference:** Cognition, Technology & Work 26(4), 639-652 (Southeast University, Nanjing). Status: **Partly** (abstract only; paywalled).
- **Approach:** a domestic service robot. The receiver can pull the object freely to wherever they want (manually guided motion) while the robot keeps holding. The release moment is chosen from changes in the robot's **motion and energy** during this guided motion. No extra sensors, no learning.
- **Evaluation:** a user study (approved by their ethics committee); details not available.
- **What we take:** release can be tied to the human guiding the arm (connects to compliance). Not comparable in detail until we get the PDF.

### 4.9 Costanzo, De Maria, Natale 2021: Handover Control for Human-Robot and Robot-Robot Collaboration

- **Reference:** Frontiers in Robotics and AI 8:672995. Status: Partly (open access, read via HTML summary).
- **Approach:** Kuka iiwa and Yaskawa arms with WSG grippers and SUNTouch force/tactile fingertips (6D contact wrench at 500 Hz). All directions: human-to-robot, robot-to-human, robot-to-robot. An event-driven **state machine** plus a **slip-avoidance grip controller** (keeps the grip just strong enough to avoid slip). Robot-to-human: enter "sharing" when the load drops below a fraction of the weight, back to "wait" if it rises again, release only when a pull condition is also met (neither pull alone nor load alone triggers it).
- **Evaluation:** qualitative only, one run per object, force and slip plots, release ~360-400 ms after the human's cue; 10 volunteers to tune thresholds. No success rate, no baselines.
- **What we take:** combining load share + pull; slip-based grip control with fingertip sensors.
- **Why not our main method:** hand-tuned rules and thresholds, no learning, no quantitative evaluation.

### 4.10 Chan, Parker, Van der Loos, Croft 2012 and 2013

- **2012** (ACM/IEEE HRI 2012, pp. 9-16; Status: abstract): 18 participants in pairs handed over weighted objects while grip and load forces were measured. Giver and receiver both adjust grip force to the load they carry. "Social contract": the **giver is responsible for safety** (not dropping), the **receiver for efficiency**. Handover grip behaviour differs from picking up/placing, so robots need a handover-specific strategy.
- **2013** (IJRR 32(8), 971-983; Status: abstract): a controller on a PR2 robot that **regulates its grip force according to the measured load force**, so it lets go gradually as the person takes the weight. A user study comparing four variants found it human-like and preferred.
- **Why not ours:** needs continuous grip-force control while holding; the 2F-140 only takes position/speed/force set-points, so our release is one "open" command. We take the load-share idea (as a baseline and F/T feature) and "the giver is responsible for safety" (false releases matter most).

### 4.11 Medina, Duvallet, Karnam, Billard 2016: A Human-Inspired Controller for Fluid Human-Robot Handovers

- **Reference:** IEEE-RAS Humanoids 2016, pp. 324-331 (EPFL). Status: abstract.
- Treats approach, passing and retraction as **one continuous process** (not separate phases), with a bi-directional, time-independent dynamical model learned from human-human experiments. 7-DoF arm + 16-DoF humanoid hand. Result: smooth handovers and **lower internal forces** with the human than traditional switching approaches.
- **Why not ours:** dexterous hand and continuous force control; our question is the discrete release moment. Metric we note: interaction (internal) force.

### 4.12 Controzzi, Singh, Cini, Cecchini, Wing, Cipriani 2018

- **Reference:** Experimental Brain Research 236(12), 3363-3377 (open access). Status: Read.
- **Study 1 (human-human):** 14 passers, a 160 g object with two ATI Nano17 F/T sensors, receiver reaching slow/medium/fast, passer with or without vision. With vision the passer starts releasing **in sync with the contact** (4.6 +/- 15.6 ms), regardless of speed; blindfolded the start is **delayed (~108 ms)** and grows with receiver speed. Release speed correlates with receiver speed. So humans release predictively from vision, reactively from touch.
- **Study 2 (robot hand -> human):** IH2 Azzurra hand, release triggered when the **wrist force exceeds 0.34 or 0.8 N** (onset 29 vs 74 ms after contact), release duration 155-800 ms; 11 participants, 12 conditions, 144 trials each. Nine-point scales (satisfied, natural) + "early / coordinated / delayed"; ANOVA. **More reactive, shorter releases were rated better.**
- **What we take:** tens of milliseconds of delay are noticeable (delay is a real metric); the release profile matters (H4); the "early/coordinated/delayed" question. It used one light object and no hold trials, so it says nothing about false releases.

### 4.13 Penzotti and Controzzi 2025: Enhancing Object Release Fluency in Robot to Human Handover Using Proprioceptive and Exteroceptive Information

- **Reference:** International Journal of Social Robotics 17(10), 2123-2132. Status: abstract (full text behind login).
- Two modules on a robot arm with a sensorised artificial hand: a **filter that interprets the interaction forces** to decide when release starts, and a **bio-inspired release law** coordinated with the observed kinematics of the receiver. 15 participants, different reaching dynamics, 180 trials.
- **Results:** no failed handover in 180 trials, coordinated with the receiver, but **did not outperform fast feed-forward releases**.
- **What we take:** simple fast releases are strong baselines; release timing and release profile are separate questions.

### 4.14 MiTaS: Krohn, Helmut, Funk, Peters, Prasad, Chalvatzaki 2026 (Rickmer's paper)

- **Reference:** arXiv 2606.06281, CoRL 2026, mitas-touch.github.io. Status: Read (HTML).
- **Not a handover paper:** multimodal tactile imitation learning for contact-rich manipulation.
- **Approach:** Franka Panda with a Robotis gripper; wrist camera (RealSense), **GelSight Mini** on one finger and **Evetac** on the other. Each sensor gets its own CNN encoder; tokens are fused with a transformer; the policy is flow matching with a diffusion-transformer head. Trained from 30 teleoperated demos per task. "Multi-tactile dropout" lets it work without Evetac at test time.
- **Tasks:** gear assembly, board wiping, lamp installation, key in lock, lightbulb connection. 20 trials per task.
- **Results:** 80% average success vs 35.5% vision-only and 55.5-63% for other fusion methods (Sparsh-X, PolyTouch, Q-Former). Ablations: vision + GelSight 51%, vision + Evetac 37%; which sensor helps depends on the task.
- **What we take:** how to mount, record and encode a GelSight Mini (same sensor, same lab); the lesson that more sensors do not automatically help, which is why we must test H1 with ablations.
- **Why not our main method:** an end-to-end policy for continuous manipulation needs many demos and outputs motions; we need a single, safe release decision with a parallel gripper that only takes position commands.

### 4.15 Evetac: Funk, Helmut, Chalvatzaki, Calandra, Peters 2024

- **Reference:** IEEE Transactions on Robotics 40, 3812-3832 (doi 10.1109/TRO.2024.3428430). Status: abstract.
- An optical tactile sensor that uses an **event camera** instead of a normal camera: it only reports pixel changes, very fast (vibrations up to 498 Hz), low data rate, good for slip detection. **Background only**: we do not have an Evetac in our setup.

### 4.16 Other references from Vignesh

- **UMI (Universal Manipulation Interface, umi-gripper.github.io):** a handheld gripper with a camera to collect human demonstrations without a robot. Possible way to collect handover data later (extension).
- **Khanna human handover dataset (github.com/paragkhanna1/dataset):** the 2023 data set above; possible pre-training or label source.
- **Notion "Multimodal-Intuitive-HRI":** Vignesh's lab page (copied for lit, plan and tracking).
- **Extensions mentioned:** bidirectional handovers (human-to-robot too), end-to-end Transformer or diffusion policy.

## 5. Comparison Tables

### 5.1 How they decide when to release

| Work | Robot / hand | Sensing | Release decision | Labels / data |
| --- | --- | --- | --- | --- |
| Khanna 2023 | Baxter | wrist F/T | LSTM on 833 ms window | human-human grip-force crossing; 8672 handovers |
| Khanna 2025 | Baxter | wrist F/T | VAE-LSTM (GR 2.0); pull-force rule < 0.8 kg | human-human, 0.8-2.0 kg + YCB |
| Li 2026 | Franka FR3 + Franka Hand | wrist F/T + probing | online Bayesian model, 99% confidence | none (model); expert video labels for eval |
| Qin 2024 | service robot | motion/energy | from manually guided motion | unknown |
| Gómez 2019 | Shadow Hand | BioTac | Bayesian pull-direction classifier + time window | 5-10 trials per direction |
| Rayamane 2023 | 2-finger gripper | marker optical tactile | fixed threshold | none (rule) |
| Costanzo 2021 | Kuka iiwa + WSG-50 | fingertip F/T (SUNTouch) | state machine: load share + pull | none (rule) |
| Marra 2026 | ergoCub humanoid | RGB, proprio, Xela taxels | VLA policy + temporal tactile + compliance | 400 teleop demos incl. hold cases |
| **Ours** | xArm 850 + Robotiq 2F-140 | GelSight Mini + wrist F/T + proprio | learned temporal classifier + safety gate | own trials; label source open |

### 5.2 How they measure the outcome

| Work | Metrics | Users / trials | Hold cases | Main result |
| --- | --- | --- | --- | --- |
| Controzzi 2018 | release onset, 9-pt satisfied/natural, early/coordinated/delayed | 11; 144 each | no | reactive, short release preferred |
| Penzotti 2025 | failures, coordination | 15; 180 | ? | 0 failures, not better than feed-forward |
| Khanna 2023 | detection speed, naturalness ranking | 20 | no | most natural for 95% |
| Khanna 2025 | which triggers first, never-triggered, Likert, preference | 20; 4 per object/strategy | no | GR 2.0 fastest 62/71%; early releases at 0.09 kg |
| Li 2026 | success = firm grasp at release, RTLX, SUS | 12; 10 per method | incidental touch | 97.5% vs 67.5/65% |
| Gómez 2019 | accuracy, detection time, false positives | no users; 60 trials | joint grasp | 96.8%, 0.27 s, 0% FP |
| Rayamane 2023 | success, perceived difficulty | 10; 8 objects | ? | 94% |
| Costanzo 2021 | qualitative, delay after cue | 1 run/object | disturbance | 0.36-0.40 s |
| Marra 2026 | success, success within 2.8 s, median delay, peak pull force, Likert, preference | 10; 300 trials | taps, wrong pulls, tugs | 93%, 1.70 s |

**Key observation:** no shared benchmark. Only Marra reports success and delay separately for should-release and should-hold trials. Only Marra and Gómez test hold cases. Nobody reports results per weight class for a tactile method.

## 6. The Families of Approaches

All the papers fall into a few families. This is what Rickmer asked for: how the related work tackles the problem.

| Family | Examples | Idea | Strength | Weakness for us |
| --- | --- | --- | --- | --- |
| 1. Fixed force thresholds | baselines in Khanna, Li | release when load drops or pull exceeds X | simple, fast, no data | fails for light objects and light touches |
| 2. Human-inspired controllers | Chan 2013, Medina 2016, Costanzo 2021 | copy human grip/load behaviour with rules or state machines | smooth, interpretable | hand-tuned; Chan needs continuous grip-force control |
| 3. Learned from human data (force) | Khanna 2022/2023/2025 | classifier on wrist-force window trained on human-human handovers | human-like timing | force only, fails for light objects, Baxter gripper |
| 4. Model-based active sensing | Li 2026 | probe the person and infer firmness | very reliable, no training | slower, odd probing, vertical only |
| 5. Tactile rules/classifiers | Gómez 2019, Rayamane 2023 | tactile signal -> direction class or threshold | sees contact directly | hand-designed, small studies, no fusion |
| 6. End-to-end learned policies | Marra 2026, MiTaS | big multimodal network outputs actions | most capable, handles hold cases | needs many demos and big models |
| 7. Guided motion / energy | Qin 2024 | the person drags the object, robot releases from motion/energy | no extra sensors | details unknown |

# Part C: Our Approach

## 7. What We Do

**In one paragraph:** we record handovers with the xArm + 2F-140, the GelSight Mini on one finger, the FT 300-S at the wrist and the robot's joint data. From short causal time windows of these signals we compute features (tactile: contact area, intensity change, contact centroid motion, i.e. shear/slip; F/T: load share, pull force and their rates; proprio: arm velocity, displacement). A learned classifier gives, at every frame, the probability that release is now safe. A release policy opens the gripper when the probability stays above a threshold for a short time, and a safety gate also checks basic conditions (contact present, arm not moving fast, the gripper is closed on an object). We compare this against force-only methods on the same trials, including hold trials and light objects, and sweep the threshold to get safety-vs-speed curves.

### 7.1 The pipeline, step by step

1. **Sense:** GelSight frames (~25-30 fps), F/T wrench (~100 Hz), joint states. Every sample gets a timestamp.
2. **Align:** resample all streams onto the GelSight frame times (`trial_data.align_stream`).
3. **Baseline:** the first frames after grasping give the "no human" reference (tactile image at rest, F/T with only the object).
4. **Features over a causal window** (e.g. last 5 frames): changes from the baseline and their rates.
5. **Classifier:** logistic regression first (simple, explainable, works with little data); later a small MLP or temporal model if the data supports it.
6. **Release policy:** probability > threshold for k frames -> "release" (`release_policy`), with hysteresis so noise does not flip it.
7. **Safety gate:** extra checks before the command goes out (`safety.SafetyGatedReleasePolicy`).
8. **Act:** send "open" to the 2F-140 (speed set-point; H4 would vary it).
9. **Evaluate:** offline on recorded trials (exactly the same code path as online, `online_release` = offline scoring), then live with participants.

### 7.2 The comparison (needed for H1 and H2)

All on the same trials, labels and splits:

| Method | Inputs | Role |
| --- | --- | --- |
| Force rule: load share | F/T | classic baseline (Khanna, Li, Chan) |
| Force rule: pull force | F/T | classic baseline (Khanna) |
| Learned F/T | F/T window | is learning enough without touch? |
| Learned F/T + proprio | F/T + joints | the strongest non-tactile baseline |
| Learned tactile only | GelSight | what does touch alone give? |
| **Learned tactile + F/T + proprio** | all | our method |
| (optional) tactile threshold | GelSight | Rayamane-style rule |

H1 is supported if our method has fewer false releases than the best non-tactile method at the same release delay (or the same false releases with shorter delay). H2 is supported if this holds for the light objects specifically.

## 8. Why This Approach and Not the Others

### 8.1 Why a learned decision (not only rules)?

- Rules (families 1, 2, 5) need hand-tuned thresholds per object and per person, and the literature shows they fail exactly where we care: light objects and light touches (Khanna 2025, Li 2026).
- Combining three different sensors by hand is hard; a classifier learns how to weigh them.
- But we keep rules as **baselines**, because a tuned rule can be surprisingly strong (in our simulation it matched every learned model).

### 8.2 Why a small model (logistic regression, MLP, small temporal model) and not a big end-to-end policy like Marra or MiTaS?

- **Data:** we will have maybe a few hundred handover trials. Big models (GR00T, diffusion policies) need many demos and GPUs.
- **The output is one decision:** our gripper only takes position/speed/force set-points. The question is "when to send open", a binary decision over time. A full action policy is unnecessary.
- **Safety and explainability:** a small model can be inspected, its threshold tuned for safety, and wrapped in a safety gate.
- **Clean test of H1:** with a small model we can swap sensor inputs in and out (ablation) and see exactly what the tactile sensor adds. In an end-to-end model it is hard to separate the effect of the sensor from everything else.
- End-to-end is a listed **extension** (Transformer or diffusion policy) if the core works.

### 8.3 Why not active probing like Li 2026?

- Probing makes the handover slower and feels odd (their own users said "takes too long", and the simple threshold scored better on workload and usability).
- It models only the vertical direction and rigid objects.
- With a GelSight we can see the grasp directly without moving the object. We may still borrow Li's expert video labels and the success definition.

### 8.4 Why not a human-inspired grip-force controller like Chan 2013?

- It reduces the grip force continuously with the load share. The 2F-140 cannot do continuous force control while holding, so we cannot implement it properly. Our release is a discrete open command.

### 8.5 Why not tactile only, or F/T only?

- **F/T only:** fails for light objects and cannot tell a light touch from a firm grasp (Khanna 2025, Li 2026). This is the gap H2 targets.
- **Tactile only:** sees one finger's local contact; it does not know how much of the total weight has moved to the person. Load share is still the best single signal for "the person is carrying it".
- **Together:** the sensors complement each other. F/T tells "how much is the human carrying", the GelSight tells "is the object being pulled out of my fingers / is it slipping", proprio tells "is the arm being pulled". MiTaS warns that adding sensors does not always help, so we test this with ablations instead of assuming it.

### 8.6 Why a temporal window and not a single frame?

- Marra 2026: instantaneous force crossed the threshold 51 times vs 3 with a time history. Gómez 2019: requiring the estimate to persist for 0.25 s removed all false positives. A tap and a pull only differ over time.

### 8.7 Why include hold trials?

- Without them you cannot measure false releases at all. Only Marra and Gómez test them; it is one of our contributions to report per-condition results for a parallel gripper.

## 9. How We Will Use It (the Study Plan)

### 9.1 Stage 1: get the hardware running (Dec 2026 - Jan 2027)

- GelSight Mini: plug in, `python scripts/check_gelsight.py --list` then `--device N`, press the gel, check resolution and fps against the spec. Fix `hardware.py` GelSightMini settings.
- F/T: get Xinyu's ROS readout, check rate, zero and gravity compensation.
- xArm: Xinyu's SDK admittance demo (compliance from our own loop).
- Mount the adapter, set the 10.5 mm TCP offset, check grasp with real objects.

### 9.2 Stage 2: record a pilot dataset

- `python scripts/record_handover.py` records all streams with timestamps (`--fake` tests without hardware).
- Objects: several weights including very light ones (~50-100 g), medium and heavy (object set: open decision).
- Conditions per object: normal take, slow/weak take, and hold trials (tap, push, wrong-direction pull, short tug, grasp without pull).
- Save object, condition and outcome per trial.

### 9.3 Stage 3: labels

- Candidate: F/T load share for release trials (e.g. person carries > 80%) + "never release" for hold trials + video check. Problem: F/T-based labels favour F/T methods, so we need an independent check (video annotation like Li, or the person's verbal signal like Marra). **Decide with Vignesh and Rickmer.**

### 9.4 Stage 4: offline experiment

- `python scripts/run_release_experiment.py` trains and scores all methods (7.2) on the same split.
- `python scripts/plot_tradeoff.py --trial-dir ...` sweeps thresholds -> safety-vs-speed curves, per weight class.
- Metrics (from Marra and Li): false-release rate on hold trials, success and median release delay on release trials, success within a time limit, peak pull force, per weight class.

### 9.5 Stage 5: live robot experiment and user study

- `python scripts/run_online_release.py` runs the trained model live (dry run by default; `--execute` actually opens the gripper).
- Participants (ethics covered by the lab's existing approval; use the lab's consent form and procedure).
- Within-subject: each person uses our method and the best baseline (order counterbalanced), release + hold trials, several weights.
- Measure objective metrics + Likert (naturalness, safety, ease, "no unexpected release"), preference, maybe RTLX/SUS (H3).

### 9.6 Stage 6: analysis and writing

- Statistics per metric (e.g. paired tests or mixed models across participants), report per weight class (H2).
- Thesis + possibly IROS paper.

# Part D: Status, Plan, Meeting

## 10. What We Already Built

### 10.1 Software (all in the repository, tested)

| Part | File | What it does |
| --- | --- | --- |
| Trial data | `trial_data.py` | TactileTrial: tactile frames + optional wrench + proprio + timestamps; `align_stream` |
| Simulator | `handover_sim.py` | synthetic multimodal handovers (incl. fake/hold trials, object weights) |
| Release experiment | `release_experiment.py` | features, F/T labels, ReleaseModel (logistic regression, saved as .npz), force rules, scoring (false release, early, delay), threshold sweep |
| Online loop | `online_release.py` | per-frame live decisions, identical to offline scoring |
| Policy and safety | `release_policy.py`, `safety.py` | threshold + hysteresis, safety gate |
| Recorder, hardware | `recorder.py`, `hardware.py` | live capture of GelSight, F/T, robot |
| Other | features, temporal_models, robustness, failure_simulation, replay, ROS 2 messages | tests and analysis tools |
| Scripts | `scripts/` | check_gelsight, record_handover, run_release_experiment, run_online_release, plot_tradeoff, ... |

### 10.2 The simulation result and its lesson

- 600 simulated trials: a **tuned F/T load-fraction rule was as good as or better than every learned model**, also on light objects.
- Why: the simulation is **circular**. Both the label and the simulated tactile signal are computed from the load share, so tactile data cannot add anything new. This does not say anything about H1/H2; **only real trials can test them**.
- Lesson for the real study: be careful that the labels are not made from the same signal one method uses (section 9.3).

### 10.3 Documents

- LaTeX draft `latex/` (related work + study design), full BibTeX checked against arXiv/Crossref, comparison tables. Overleaf zip: `latex/related_work_overleaf.zip`.
- Notes in `notes/` (this guide, the older beginner study guide, paper notes, skill roadmap).
- Adapter printed; GelSight bench check script ready.

## 11. Plan and Timeline

| When | What |
| --- | --- |
| 1st week Jan 2027 | Meeting: related work overview (approaches + metrics), confirm label source, object set, metrics |
| Early Jan 2027 | Register the thesis |
| Jan 2027 | GelSight + F/T + xArm running; Xinyu demo; first pilot recordings (more hours from January) |
| Jan - Feb 2027 | Pilot dataset, labels, offline experiment |
| Mid-Feb 2027 | Decide: IROS paper only if results are good |
| ~1 Mar 2027 | IROS 2027 deadline (unconfirmed date) |
| Mar - Apr 2027 | User study, analysis, writing; target finish ~Apr 2027 |

Open decisions:

1. **Label source** (F/T load share vs video annotation vs participant signal vs teleop).
2. **Object set** (weights, especially light ones; rigid vs deformable).
3. **Hold-trial types** and how many trials per condition.
4. **Metrics** (proposal: Marra's set + per weight class).
5. **Compliance** (admittance loop on the xArm with the Robotiq F/T: jitter risk).
6. Get the paywalled full texts via the TU library: Qin 2024, Rayamane 2023, Chan 2012/2013, Medina 2016, Penzotti 2025, Khanna 2022 (abstracts are already in).

## 12. Meeting Preparation

### 12.1 What to present (5 minutes)

1. Related work overview: 7 families of approaches (table in section 6), approach + metrics tables (section 5).
2. The gap: nobody learns release on a parallel gripper from vision-based tactile + wrist F/T + proprio; force methods fail for light objects and light touches; hold trials are rarely tested.
3. Our metric proposal: false-release rate on hold trials, success and median delay on release trials, success within a time limit, peak pull force, per weight class; Likert + preference.
4. Status: software pipeline done and tested on simulation; adapter printed; GelSight check ready; waiting for the lab setup.
5. Questions (12.3).

### 12.2 Questions they may ask, and answers

- **"How do the related works measure success?"** Three groups: objective trial outcomes (success, false releases, delay, pull force), subjective ratings (Likert, NASA-TLX, SUS, preference), and offline classifier metrics (accuracy, detection time, false positives). No shared benchmark; Marra 2026 is the most complete.
- **"Why not just use a force threshold?"** It fails for light objects (load change below sensor noise, Khanna 2025) and cannot tell a light touch from a firm grasp (Li 2026: thresholds 65-67.5% vs 97.5%). But we keep it as a baseline because it is strong.
- **"Why not Li's probing method?"** Slower and odd for users (worse workload and usability than a threshold), vertical only. Tactile sensing can see the grasp without probing.
- **"Why not end-to-end like MiTaS or Marra?"** Too little data, the gripper only needs a release decision, and we want a clean ablation to test H1. End-to-end is an extension.
- **"What does the GelSight give that F/T does not?"** Local contact: area, shear and incipient slip at the fingertip when the person pulls, visible even for light objects where the wrist force change is tiny.
- **"How will you get labels?"** Open; options in 9.3. Main concern: F/T-made labels bias the comparison towards F/T.
- **"What did the simulation show?"** Tuned F/T rule >= learned models, but the simulation is circular, so it only tests the code, not the hypotheses.
- **"What is the difference between your work and Rayamane?"** They use a fixed threshold on marker motion, no F/T, no learning, no hold trials; we learn from three modalities and test hold trials and light objects.
- **"Which sensor rate and synchronisation?"** All streams timestamped, aligned to GelSight frame times; GelSight fps on our unit still to check.

### 12.3 Questions to ask them

1. Which label source do they prefer (and is video annotation by experts feasible)?
2. Which objects and weights? Do we include deformable objects?
3. Are Marra's metrics + per-weight reporting OK as the main metric set?
4. Should the user study be part of the thesis or only the IROS paper?
5. Rickmer: best way to extract GelSight features (markers/shear, depth, CNN embedding)? Can we reuse MiTaS code for recording and encoding?
6. Compliance: is Xinyu's admittance setup usable for handovers?
7. Access to the paywalled papers (TU library) or does the lab have copies?

## 13. Glossary

| Term | Meaning |
| --- | --- |
| Handover | passing an object from one agent to another |
| Release | the robot opens its gripper |
| False / premature release | opening before the person really holds the object (drop risk) |
| Release delay | time between the person holding/pulling and the robot opening |
| Hold trial | a trial where the robot should not release (tap, push, wrong pull) |
| Load share | fraction of the object's weight the robot still carries |
| Pull force | the force the person applies away from the robot |
| F/T sensor | force/torque sensor, measures 3 forces + 3 torques |
| Wrench | the 6 numbers (3 forces + 3 torques) together |
| GelSight | camera-based tactile sensor with a soft gel pad |
| Shear | sideways (tangential) force at the contact |
| Incipient slip | the start of slip before the object visibly moves |
| Taxel | one tactile "pixel" of a tactile sensor (e.g. Xela) |
| Proprioception | the robot's own joint and gripper state |
| Compliance | the arm yields to external forces |
| Admittance control | measure force, then move the arm in response |
| Impedance control | the arm behaves like a spring-damper (torque control) |
| Causal window | the last N samples only (no future data) |
| Logistic regression | a simple linear classifier that outputs a probability |
| MLP | multi-layer perceptron, a small neural network |
| LSTM / GRU | neural networks for sequences (time series) |
| VAE | variational autoencoder, learns a compressed representation |
| VLA | vision-language-action model, a large pretrained robot policy |
| Ablation | removing one input or part to see how much it contributes |
| Threshold sweep | trying many thresholds to get a safety-vs-speed curve |
| Likert scale | questionnaire answer on a 1-7 (or 1-5) scale |
| NASA-TLX / RTLX | workload questionnaire (lower = less workload) |
| SUS | System Usability Scale (higher = more usable) |
| Fleiss' kappa | agreement between several annotators (1 = perfect) |
| TCP | tool centre point, the reference point of the gripper |
| H1-H4 | our hypotheses (section 1.4) |

## Sources and Verification Notes

- Papers verified in full text or PDF: Khanna 2023, Khanna 2025 (release part), Li 2026, Marra 2026, Gómez Eguiluz 2019, MiTaS. BibTeX for all is in `latex/refs.bib`, checked against arXiv and Crossref.
- Also read in full: Controzzi 2018 (open access).
- Abstract only (paywalled): Khanna 2022, Chan 2012, Chan 2013, Medina 2016, Penzotti 2025, Qin 2024; partly: Costanzo 2021 (HTML summary), Rayamane 2023 (snippets), Evetac.
- Hardware facts: Vignesh's plan chat and adapter pages; sensor noise and GelSight fps are datasheet values still to check on our units.
- Timeline: project notes (CLAUDE.md); IROS date unconfirmed.
