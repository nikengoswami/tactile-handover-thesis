# ROS2 Integration Contract

This folder defines the software contract for connecting the tactile pipeline to
ROS2 later. The core Python package remains ROS-independent so it can be tested
on Windows and offline.

## Expected topics

- `/tactile/frames` publishes `tactile_handover_msgs/msg/TactileFrame`
- `/robot/state` publishes the robot pose, joint state, and gripper state
- `/handover/release` publishes the release decision and readiness probability

## Recording contract

Each trial recorder should persist:

- tactile frame data
- sensor timestamp and receive timestamp
- robot state timestamp and values
- trial ID, object ID, participant ID, and scenario metadata
- annotated release event when available

The resulting archive should be convertible into
`src/tactile_handover.trial_data.TactileTrial`.

## Integration sequence

1. Create a ROS2 workspace and build the message package.
2. Replace the placeholder frame payload with the sensor driver's encoding.
3. Record synchronized topics into a rosbag.
4. Export each trial into the repository's `.npz` trial format.
5. Run `scripts/build_window_dataset.py` for offline evaluation.

The release command must remain disabled until the sensor, robot state, and
emergency-stop behavior have been validated on the physical system.