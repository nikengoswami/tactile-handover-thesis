# Tasks and Timeline

## Thesis Track

### Before thesis registration

- [ ] Confirm thesis availability, supervisor, working title, research question, and minimum deliverable.
- [ ] Inventory robot, gripper, sensors, compute, SDKs, middleware, mounting, and lab access.
- [ ] Decide whether UMI fits the proposed human-demonstration/data pipeline.
- [ ] Define candidate readiness/transfer labels and safe pilot with Vignesh.

### Dataset and method

- [ ] Reproduce sensor startup and capture short test recordings.
- [ ] Verify timestamp synchronization and document data formats/calibration.
- [ ] Run a small supervised pilot; review annotation ambiguity and signal quality.
- [ ] Freeze trial-level/participant-level data splits before final evaluation.
- [ ] Build a simple baseline on real data.
- [ ] Run the approved comparison/ablation and analyze failures.

### Thesis completion gate (draft)

- [ ] Agreed question, method, and protocol.
- [ ] Reproducible real dataset or clearly justified approved data source, with annotations.
- [ ] Baseline and held-out evaluation that directly answer the question.
- [ ] Results, failure analysis, limitations, and thesis write-up reviewed by supervisor.

## HiWi Track (Separate from Thesis)

### November 2026 target

- [ ] Get GitLab repository access and confirm whether to create/use a project.
- [ ] Inventory each PC/Jetson: model, Ubuntu/JetPack, ROS, ZED camera, SDK.
- [ ] Reproduce known-good ZED X sender on AGX Orin over SSH and receiver on host PC.
- [ ] Document exact tested commands, network requirements, and logs.
- [ ] Reproduce receiver-hang failure safely; verify sender restart recovery.
- [ ] Create GitLab README and troubleshooting guide by month end.
- [ ] Discuss fleet-wide update script with Mel later; not a current deliverable.

## Tentative Dates

- November: HiWi baseline setup and README.
- December: explore thesis sensors and lab setup.
- January: begin focused thesis work; target registration by end of month.

Confirm dates and dependencies with Vignesh. Do not assume planned dates are final approvals.
