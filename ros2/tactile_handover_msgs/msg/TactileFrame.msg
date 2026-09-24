# ROS2-facing tactile frame contract.
# The payload can represent a flattened grayscale/contact map.
builtin_interfaces/Time sensor_stamp
string trial_id
uint32 height
uint32 width
float32[] values