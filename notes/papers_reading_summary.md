# Reading Summary: Tactile Sensing for Contact-Rich Robot Manipulation

## Introduction

My main understanding from the recent tactile-robotics material is that tactile sensing is becoming useful not only for detecting whether a robot is touching an object, but also for understanding what is happening during contact. Vision can tell the robot where an object is and can support reaching, but it becomes less reliable when the important part of the task is hidden inside the contact: insertion, sliding, screwing, grasp adjustment, or deciding whether another person has taken enough of an object to allow a release.

This is directly relevant to my thesis on tactile-aware robot-to-human handover. A handover is not a single event. The robot approaches with the object, contact begins, the human changes their grip, forces are transferred, and only then should the robot release. The important information is therefore the change in contact over time. A single tactile frame or a single force value may be ambiguous, while a sequence can reveal increasing contact, stable support, slipping, or an interrupted handover.

The key direction I took from the material is that sensors should be treated as complementary measurement devices. GelSight Mini provides a detailed visual representation of deformation and contact geometry, while the wrist force/torque sensor gives the overall load on the object. Combining them is more promising than assuming that one signal will solve every contact situation. Evetac, used in MiTaS, is background reading only; the current setup does not include it.

## What I understood from MiTaS

The MiTaS work, *Multi-Resolution Tactile Imitation Learning for Contact-Rich Robotic Manipulation*, is particularly relevant because it studies a real robot using multiple sensing modalities. The setup combines an RGB camera, GelSight Mini, and Evetac sensors mounted on a robotic gripper (background: MiTaS is the GelSight Mini precedent; our setup has no Evetac). The central idea is not simply to add more sensors, but to use their information at appropriate temporal resolutions and allow the policy to learn when each modality is most useful.

The system uses separate neural network encoders for the different modalities. The RGB, GelSight, and Evetac inputs are first converted into learned representations, and these representations are then combined using transformer-based attention. This is an important design choice because the sensors do not describe exactly the same thing. The camera is useful for global information such as reaching and object location. Evetac can be especially useful during contact events such as insertion, where the robot needs to know whether contact has occurred and how it is changing. GelSight can provide detailed local information about the contact patch, including deformation and changes that may be important for precise manipulation.

The attention analysis shown for the manipulation tasks made this point especially clear to me. The relative importance of the sensors changes during a task. Vision is more useful during the approach phase, Evetac can become more important during insertion, and GelSight can contribute strongly during fine contact operations such as screwing. This suggests that sensor fusion should not mean treating all inputs as equally important at every time step. A good policy should learn which signal is informative for the current stage of the task.

Another important aspect is the use of different temporal resolutions. Some observations, especially visual ones, may not need to be processed at exactly the same rate as fast tactile changes. Tactile signals can change quickly around contact, slip, or impact, while slower information may be sufficient for the overall task context. The multi-resolution idea therefore seems useful for reducing unnecessary computation while preserving the short-term information needed for contact control.

The policy in MiTaS uses flow matching to predict robot actions from the sensor representations. I do not yet see this as something I need to reproduce immediately for the handover thesis. The more important lesson for me is the overall structure: encode each sensing modality separately, fuse them in a time-aware way, and evaluate the contribution of each sensor rather than assuming that the largest neural model is automatically better.

MiTaS reports real-world evaluation on five contact-rich tasks, including gear assembly, lamp installation, key insertion, board wiping, and lightbulb connection. The reported average success rate is substantially higher for the combined vision-plus-tactile system than for the vision-only and simpler visual-tactile baselines. For me, the significance is not only the numerical improvement. The experiments show that tactile sensing can improve performance specifically in situations where visual information is incomplete or where the robot must react to physical contact.

## Current closest work (from Vignesh's plan)

Vignesh's IROS 2027 plan extends arXiv 2502.17834 (force-aware grip release, but without a proper robotic gripper). The hardware is a UFactory xArm 850 with a Robotiq FT 300-S wrist F/T sensor and a Robotiq 2F-140 gripper, with one finger carrying a GelSight Mini on a 3D-printed adapter. The closest prior work is Marra et al. 2026 (humanoid fingertip tactile sensing, learned release; arXiv 2609.05282), Li et al. 2026 (probing motions plus wrist F/T detect a firm human grasp), Rayamane et al. 2023 (Robotiq gripper with a vision-based tactile sensor, fixed-threshold release) and Khanna 2025 (wrist-force rules fail for light objects). None of them learns release on a parallel gripper from GelSight plus wrist F/T, which is the gap for the thesis.

## GelSight and wrist F/T as complementary signals (Evetac as background)

GelSight is an image-based tactile sensor. A deformable surface changes shape when it contacts an object, and a camera observes this deformation. With suitable processing, the sensor can provide information about the contact area, local geometry, pressure-related deformation, and changes in the contact pattern. This makes GelSight attractive for detailed contact analysis. It may be especially helpful when the handover depends on the exact shape or position of the contact patch, or when small changes in grip need to be detected.

The wrist force/torque sensor is not a duplicate of GelSight. It measures the net load transfer on the object and responds differently from the local contact patch. The practical advantage of having both is that one signal may remain informative when the other is noisy, saturated, or less suitable for a particular contact geometry. Khanna 2025 suggests wrist-force rules alone fail for light objects, which is where tactile data should help.

For my thesis, this leads to a sensible experimental question: does combining GelSight Mini tactile data with wrist F/T and proprioception improve release prediction compared with either alone (H1, H2)? This can be tested systematically. I can first build a wrist-F/T-only baseline and a GelSight-only baseline, then compare them with a combined model. The comparison should use the same trials, labels, train-test split, and evaluation metrics. Otherwise, an apparent improvement could come from a difference in data or preprocessing rather than from sensor fusion.

It is also important to record the timing and alignment between the sensors. If the GelSight Mini, the F/T sensor and the robot state are sampled at different rates or their clocks are offset, the combined model may receive mismatched observations. A useful data record should therefore contain sensor timestamps, robot state, object information, trial condition, and the annotated release event. This is one of the practical lessons I take from the multi-sensor setup: good synchronization and metadata are part of the research contribution, not just engineering details.

## Connection to the handover thesis

The handover problem can be formulated as a readiness prediction problem. At each time step, the system observes a recent tactile window and estimates whether release is safe. The label should represent a meaningful event, such as the point at which the human has established a sufficiently stable grasp and the robot can withdraw without dropping the object. This is different from simply detecting contact.

The current software prototype already follows this temporal viewpoint. It extracts statistics such as mean contact, variation, maximum and minimum values, contact location, contact area, and temporal change. These features are a reasonable starting point because they are interpretable. For example, an increase in contact strength together with a stable contact region may indicate that the human is taking the object. A sudden decrease or unstable pattern may indicate that release is unsafe.

I think the first real experiment should therefore be deliberately simple. Before collecting full human handovers, I should verify that the GelSight Mini and the F/T sensor can be operated and recorded reliably with the existing robot setup. The robot can perform controlled contacts and grasps with a small number of objects. This would help answer basic questions: what does each sensor output look like, what is the noise level, how quickly does each signal change, and can the streams be synchronized?

After that, the experiment can move to supervised handover trials. Each trial should contain a clear beginning, approach, contact, shared holding phase, release decision, and outcome. The data should include successful handovers as well as intentionally difficult cases such as weak contact, partial grasp, changed hand position, delayed human response, or object movement. These failure cases are important because a release predictor should be evaluated primarily on whether it avoids unsafe releases, not only on its average classification accuracy.

The main lesson I take from the papers is that the thesis should remain experimentally grounded. It would be premature to begin with a large deep-learning architecture before knowing whether the real sensors provide stable and useful signals. A classical temporal-feature baseline can establish whether the problem is learnable. More complex sequence models can then be added if the data supports them. This also makes the comparison more informative: I can show whether an improvement comes from the tactile modality, from temporal modeling, or simply from model capacity.

## Proposed next steps

My immediate plan is to reproduce the existing laboratory setup and document the hardware and software configuration. I would first test the GelSight Mini and the F/T sensor separately, then together, using the same controlled contact motions. Next, I would create a small synchronized dataset with timestamps and metadata. I would inspect raw frames and simple contact statistics before training any model.

The first analysis should compare three conditions: F/T only, GelSight only, and GelSight plus F/T and proprioception. The initial model can remain simple, for example logistic regression on temporal features. Evaluation should include precision, recall, F1 score, false-release rate, delayed-release rate, and handover success. In a safety-critical interaction, false releases deserve particular attention even if they reduce overall accuracy.

Overall, I understand the MiTaS work as evidence that tactile sensing becomes most valuable when the robot is physically interacting with the world and vision alone is insufficient. I do not need to copy its full imitation-learning architecture to benefit from its ideas. For my thesis, the most relevant contribution is the experimental logic: combine complementary tactile modalities, preserve temporal information, analyze when each sensor is useful, and evaluate the system on real contact events. That gives me a concrete path from the existing hardware setup to a focused release-prediction study.

## Sources and scope of this summary

- Krohn et al., *Multi-Resolution Tactile Imitation Learning for Contact-Rich Robotic Manipulation*, 2026. MiTaS project page and linked manuscript: https://mitas-touch.github.io/
- Evetac and MiTaS are background; the current direction comes from Vignesh Prasad's IROS 2027 plan ("Tactile-Aware Grip Release for Robot-to-Human Handovers").
- The final thesis should add the exact bibliographic details and additional sensor papers after the original PDFs or links have been reviewed directly.
