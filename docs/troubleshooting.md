# 🩺 Troubleshooting Guide

Comprehensive guide for diagnosing and resolving common issues with the RP-LiDAR A1 SLAM stack on ROS 2 Humble.

---

## Quick Diagnostic Commands

Run these commands first to get an overview of the system state:

```bash
# Check all active ROS 2 nodes
ros2 node list

# Check all active topics
ros2 topic list

# Check topic publish rates
ros2 topic hz /scan
ros2 topic hz /map

# Check TF tree status
ros2 run tf2_tools view_frames
```

---

## Issue 1: No LiDAR Device Found

### Symptoms
```
ls /dev/ttyUSB*
# Returns: ls: cannot access '/dev/ttyUSB*': No such file or directory
```

### Diagnosis Steps

```bash
# Step 1: Check if device is visible at OS level
lsusb
# Look for: Bus X Device Y: ID 10c4:ea60 Silicon Laboratories CP210x UART Bridge

# Step 2: Check kernel messages
dmesg | tail -30
# Look for USB connection/disconnection events

# Step 3: Check if cp210x kernel module is loaded
lsmod | grep cp210x
```

### Solutions

**Solution A: Reconnect USB**
```bash
# Physically unplug and replug the USB cable
# Wait 5 seconds between unplug and plug
ls /dev/ttyUSB*
```

**Solution B: Load cp210x driver manually**
```bash
sudo modprobe cp210x
ls /dev/ttyUSB*
```

**Solution C: Try a different USB port**
The USB hub or port may be faulty. Try a direct USB port on the motherboard.

**Solution D: Install/reinstall cp210x**
```bash
sudo apt install linux-modules-extra-$(uname -r)
sudo modprobe cp210x
```

---

## Issue 2: Permission Denied on /dev/ttyUSB0

### Symptoms
```
[sllidar_ros2_node]: Error opening /dev/ttyUSB0: Permission denied
```

### Check Current Permissions
```bash
ls -la /dev/ttyUSB0
# crw-rw---- 1 root dialout 188, 0 Jun 17 10:00 /dev/ttyUSB0
# The 'rw----' means only root and dialout group have access
```

### Solutions

**Solution A: Apply udev rules (Permanent)**
```bash
cd ~/slam_ws/src/sllidar_ros2
source scripts/create_udev_rules.sh
# Unplug and replug the device
```

**Solution B: Add user to dialout group (Permanent)**
```bash
sudo usermod -aG dialout $USER
# Log out and log back in
```

**Solution C: Temporary permission (Session only)**
```bash
sudo chmod 666 /dev/ttyUSB0
```

---

## Issue 3: /scan Topic Not Publishing

### Symptoms
```bash
ros2 topic hz /scan
# WARNING: topic [/scan] does not appear to be published yet
```

### Diagnosis
```bash
# Check if the node is running
ros2 node list | grep sllidar
# Expected: /sllidar_ros2_node

# Check node's output topics
ros2 node info /sllidar_ros2_node
```

### Solutions

**Solution A: Verify USB device before launching**
```bash
ls /dev/ttyUSB*   # Must show /dev/ttyUSB0 FIRST, then launch
ros2 launch sllidar_ros2 view_sllidar_a1_launch.py
```

**Solution B: Check if another process is using the port**
```bash
fuser /dev/ttyUSB0
# If a PID is shown, that process holds the port
kill -9 <PID>
```

**Solution C: Try launching with explicit port**
```bash
ros2 run sllidar_ros2 sllidar_ros2_node \
  --ros-args -p serial_port:=/dev/ttyUSB0
```

---

## Issue 4: No Map in RViz2

### Symptoms
- RViz2 shows "No map received" in the Map display status
- Map display shows nothing / remains black

### Diagnosis Flowchart

```
Is SLAM Toolbox running?
  ros2 node list | grep slam
  
  NO → Launch SLAM Toolbox first:
       ros2 launch slam_toolbox online_async_launch.py
  
  YES ↓
  
Is /map topic publishing?
  ros2 topic hz /map
  
  NO → Check TF tree (see Issue 5)
  
  YES ↓
  
Is RViz2 Fixed Frame = "map"?
  
  NO → Set Fixed Frame to "map" in Global Options
  
  YES ↓
  
Are Map QoS settings correct?
  
  NO → Set Reliability=Reliable, Durability=Transient Local
  
  YES → Check console for error messages
```

---

## Issue 5: TF Transform Errors

### Symptoms
```
[slam_toolbox]: Message Filter dropping message: frame 'laser' at time X for reason 'the timestamp on the message is earlier than all the data in the transform cache'

[rviz2]: Frame [laser] does not exist
```

### Diagnosis
```bash
# Visualize the current TF tree
ros2 run tf2_tools view_frames
# Opens frames.pdf — check for missing connections

# Monitor TF for 5 seconds
timeout 5 ros2 run tf2_ros tf2_monitor

# Check a specific transform pair
ros2 run tf2_ros tf2_echo map base_link
```

### Understanding TF Errors

| Error Message | Meaning | Fix |
|---------------|---------|-----|
| `"Frame X does not exist"` | Frame is not being published | Start the missing TF publisher |
| `"Lookup would require extrapolation"` | TF is too old (time sync issue) | Check system time, reduce publish delay |
| `"Connection between X and Y"` | TF chain is broken | Identify missing link in tree |

### Solution: Start All Required TF Publishers

```bash
# Terminal 1: base_link → laser
ros2 run tf2_ros static_transform_publisher 0 0 0 0 0 0 base_link laser

# Terminal 2: odom → base_link (if no real odometry)
ros2 run tf2_ros static_transform_publisher 0 0 0 0 0 0 odom base_link
```

### Verify the Complete Chain
```bash
ros2 run tf2_ros tf2_echo odom laser
```
Should output the combined transform without errors.

---

## Issue 6: Poor Map Quality / Drift

### Symptoms
- Walls appear as thick blurry lines
- Duplicate walls visible
- Map has obvious "drift" (shifted regions)
- Room doesn't close properly when you return to start

### Causes and Solutions

| Cause | Symptom | Solution |
|-------|---------|---------|
| Moving too fast | Blurry/disconnected walls | Slow down to < 0.5 m/s |
| Tilted LiDAR | Inconsistent ranges | Mount LiDAR level (use a spirit level) |
| Missing loop closure | Drift when returning | Complete full loops, reduce `minimum_travel_distance` |
| Reflective surfaces | "Phantom" walls | Reduce `max_laser_range`, avoid mirrors/glass |
| Insufficient lighting | Random scan noise | Not applicable (LiDAR works in dark) |

### Tuning SLAM Parameters for Better Quality

```yaml
# In slam_params.yaml, try these settings for better accuracy:
minimum_travel_distance: 0.2    # Insert scans more frequently (was 0.5)
minimum_travel_heading: 0.2     # Insert scans on smaller turns
do_loop_closing: true            # Ensure loop closure is enabled
loop_search_maximum_distance: 5.0 # Widen loop closure search radius
```

---

## Issue 7: Queue Full / Dropped Scans

### Symptoms
```
[slam_toolbox]: Time jumped backwards detected. Resetting queue.
[slam_toolbox]: Scan buffer hit maximum capacity!
```

### Causes

```
Scan Rate (7.5 Hz) > Processing Rate (< 7.5 Hz)
         ↓
    Queue fills up
         ↓
   Old scans dropped
         ↓
  Gaps in pose graph
```

### Solutions

**Solution A: Reduce CPU load**
```bash
# Close all unnecessary applications
# Reduce RViz2 update rate
```

**Solution B: Throttle scan processing**
```yaml
# In slam_params.yaml:
throttle_scans: 2    # Process every 2nd scan instead of every scan
```

**Solution C: Reduce map update frequency**
```yaml
map_update_interval: 10.0    # Publish map every 10 seconds (was 5)
```

**Solution D: Disable RViz2 during mapping**
RViz2 can consume significant CPU. Map first, then view:
```bash
# Map without visualization
ros2 launch sllidar_ros2 sllidar_ros2_launch.py &
ros2 run tf2_ros static_transform_publisher 0 0 0 0 0 0 base_link laser &
ros2 launch slam_toolbox online_async_launch.py

# After mapping, save and view
ros2 run nav2_map_server map_saver_cli -f my_map
rviz2
```

---

## Issue 8: LiDAR Motor Running But No Data

### Symptoms
- LiDAR motor spins (you can feel/hear it)
- `/scan` topic publishes but all values are `inf`

### Diagnosis
```bash
ros2 topic echo /scan --once | head -20
# Check if ranges[] contains only 'inf' values
```

### Solutions

```bash
# Check if objects are within 0.15m-12m range
# The RP-LiDAR A1 cannot detect objects closer than 15 cm

# Verify range_min and range_max are correct
ros2 topic echo /scan --once | grep range

# Try the LiDAR in different environment
# (not pointing at open space where nothing is within 12m range)
```

---

## Issue 9: ROS 2 Package Not Found

### Symptoms
```
Package 'slam_toolbox' not found
```

### Solutions

```bash
# Verify package is installed
apt list --installed | grep slam-toolbox

# Reinstall if needed
sudo apt install ros-humble-slam-toolbox

# Source ROS 2 before running
source /opt/ros/humble/setup.bash
source ~/slam_ws/install/setup.bash

# Verify sourcing worked
ros2 pkg prefix slam_toolbox
```

---

## Complete System Reset

If multiple issues occur simultaneously, reset the entire stack:

```bash
# Step 1: Kill all ROS 2 processes
pkill -f ros2
pkill -f rviz2
pkill -f slam_toolbox

# Step 2: Verify LiDAR is detected
ls /dev/ttyUSB*

# Step 3: Source environment
source /opt/ros/humble/setup.bash
source ~/slam_ws/install/setup.bash

# Step 4: Start from scratch in order:

# Terminal 1: LiDAR driver
ros2 run sllidar_ros2 sllidar_ros2_node --ros-args -p serial_port:=/dev/ttyUSB0

# Terminal 2: TF publishers
ros2 run tf2_ros static_transform_publisher 0 0 0 0 0 0 base_link laser
ros2 run tf2_ros static_transform_publisher 0 0 0 0 0 0 odom base_link

# Terminal 3: SLAM Toolbox
ros2 launch slam_toolbox online_async_launch.py

# Terminal 4: RViz2
rviz2
```

---

## Getting Help

If issues persist:

1. **Check ROS 2 Answers**: https://answers.ros.org/
2. **SLAM Toolbox Issues**: https://github.com/SteveMacenski/slam_toolbox/issues
3. **sllidar_ros2 Issues**: https://github.com/Slamtec/sllidar_ros2/issues
4. **ROS Discourse**: https://discourse.ros.org/

When posting for help, include:
```bash
# System information
uname -a
ros2 --version
ros2 pkg xml slam_toolbox | grep version

# Node graph
ros2 node list
ros2 topic list

# Recent log output
journalctl -n 50 | grep ros
```
