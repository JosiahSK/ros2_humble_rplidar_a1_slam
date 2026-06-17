# 🤖 ROS 2 Humble — RP-LiDAR A1 SLAM Mapping

<div align="center">

![ROS 2 Humble](https://img.shields.io/badge/ROS_2-Humble-blue?style=for-the-badge&logo=ros)
![Ubuntu](https://img.shields.io/badge/Ubuntu-22.04_LTS-orange?style=for-the-badge&logo=ubuntu)
![SLAM Toolbox](https://img.shields.io/badge/SLAM_Toolbox-2D_Mapping-green?style=for-the-badge)
![LiDAR](https://img.shields.io/badge/RP--LiDAR_A1-360°_Scanner-red?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

**A complete beginner-to-intermediate guide for performing 2D SLAM mapping  
using an RP-LiDAR A1 sensor on ROS 2 Humble running Ubuntu 22.04 LTS.**

[📦 Installation](docs/installation.md) • [🔧 LiDAR Setup](docs/lidar_setup.md) • [🗺️ SLAM Toolbox](docs/slam_toolbox.md) • [🖥️ RViz Setup](docs/rviz_setup.md) • [💾 Map Saving](docs/map_saving.md) • [🩺 Troubleshooting](docs/troubleshooting.md)

</div>

---

## 📋 Table of Contents

1. [What is SLAM?](#1-what-is-slam)
2. [RP-LiDAR A1 Overview](#2-rp-lidar-a1-overview)
3. [System Requirements](#3-system-requirements)
4. [Workspace Creation](#4-workspace-creation)
5. [Install ROS 2 Humble Dependencies](#5-install-ros-2-humble-dependencies)
6. [Clone the LiDAR Driver](#6-clone-the-lidar-driver)
7. [Build Workspace](#7-build-workspace)
8. [Source Workspace](#8-source-workspace)
9. [Configure LiDAR Permissions](#9-configure-lidar-permissions)
10. [Verify LiDAR Detection](#10-verify-lidar-detection)
11. [Visualize RP-LiDAR A1](#11-visualize-rp-lidar-a1)
12. [Verify Laser Data](#12-verify-laser-data)
13. [Create Static TF](#13-create-static-tf)
14. [Verify TF Tree](#14-verify-tf-tree)
15. [Launch SLAM Toolbox](#15-launch-slam-toolbox)
16. [RViz Mapping Configuration](#16-rviz-mapping-configuration)
17. [Mapping Procedure](#17-mapping-procedure)
18. [Verify Map Generation](#18-verify-map-generation)
19. [Save Map](#19-save-map)
20. [Load Saved Map](#20-load-saved-map)
21. [Troubleshooting Guide](#21-troubleshooting-guide)
22. [Future Extensions](#22-future-extensions)

---

## 1. What is SLAM?

### Simultaneous Localization and Mapping

**SLAM** stands for **Simultaneous Localization and Mapping** — a computational technique that allows a robot to:

- **Build a map** of an unknown environment in real time
- **Track its own position** (localize) within that map simultaneously

These two tasks are deeply interdependent: you need a map to know where you are, but you need to know where you are to build a consistent map. SLAM algorithms solve this "chicken-and-egg" problem using probabilistic estimation.

```
┌─────────────────────────────────────────────────────────────────┐
│                        SLAM Loop                                │
│                                                                 │
│   Sensor Data ──▶  Feature Extraction ──▶  Data Association    │
│       ▲                                          │              │
│       │                                          ▼              │
│   Robot Motion ◀── Position Update ◀── Map Update              │
└─────────────────────────────────────────────────────────────────┘
```

### Why Do Robots Need SLAM?

| Challenge | Without SLAM | With SLAM |
|-----------|-------------|-----------|
| Navigation | Requires pre-made map | Can explore autonomously |
| Localization | GPS-dependent | Works indoors and in GPS-denied areas |
| Obstacle Avoidance | Limited awareness | Real-time environment understanding |
| Task Execution | Requires human guidance | Fully autonomous operation |

### Occupancy Grid Maps

SLAM Toolbox generates **occupancy grid maps** — a 2D grid where each cell holds a probability value representing whether the space is:

| Cell Value | Meaning | Color in RViz |
|------------|---------|---------------|
| `0` (0%) | Free space — navigable | ⬜ White |
| `100` (100%) | Occupied — obstacle/wall | ⬛ Black |
| `-1` (unknown) | Unmapped | 🔲 Gray |

```
Resolution: each cell = 0.05 meters (5 cm) by default

Example grid (5×5):
 ■ ■ ■ ■ ■   ← Wall (black)
 ■ □ □ □ ■   ← Free floor (white)
 ■ □ □ □ ■
 ■ □ □ □ ■
 ■ ■ ■ ■ ■   ← Wall (black)
```

### LiDAR-Based Mapping

The RP-LiDAR A1 generates 360° range measurements by rotating a laser:

```
         Laser Beam
              │
    ┌─────────┼─────────┐
    │    Reflected  ◀───┼──── Wall
    │         │         │
    │    RP-LiDAR A1    │
    │    (spinning) ────┼──── Beam
    │         │         │
    └─────────┼─────────┘
              │
         Free Space
```

Each scan produces a `LaserScan` message containing hundreds of distance measurements. SLAM Toolbox matches successive scans to detect movement (odometry) and progressively builds the occupancy grid.

---

## 2. RP-LiDAR A1 Overview

The **RP-LiDAR A1** by Slamtec is a low-cost 2D LiDAR sensor designed for robotics applications.

### Hardware Specifications

| Parameter | Value |
|-----------|-------|
| **Model** | RP-LiDAR A1M8 |
| **Laser Wavelength** | 785 nm (near-infrared, Class 1 Eye-Safe) |
| **Detection Range** | 0.15 m – 12 m |
| **Scan Rate** | 5.5 Hz – 10 Hz (typical: 7.5 Hz at 4000 samples/sec) |
| **Angular Resolution** | ~1° (up to 0.9°) |
| **Sample Rate** | Up to 8,000 samples/second |
| **Interface** | USB (via TTL-to-USB adapter) |
| **Operating Voltage** | 5V DC (USB-powered) |
| **Laser Class** | Class I (Eye-Safe) |
| **Weight** | ~170 g |

### Applications

- **Indoor Robot Navigation** — wheeled robots, AMRs
- **Floor Plan Generation** — building layout mapping
- **Obstacle Detection** — real-time environment sensing
- **Research Platforms** — TurtleBot, custom robots
- **Education** — robotics courses and SLAM demonstrations

### Why RP-LiDAR A1 for Beginners?

- ✅ USB plug-and-play connection
- ✅ Official ROS 2 driver (`sllidar_ros2`)
- ✅ Affordable (~$100 USD)
- ✅ Sufficient for indoor SLAM applications
- ✅ Excellent community support

---

## 3. System Requirements

| Component | Requirement |
|-----------|------------|
| **OS** | Ubuntu 22.04 LTS (Jammy) |
| **ROS Distribution** | ROS 2 Humble Hawksbill |
| **CPU** | Intel/AMD x86_64 (dual-core or better) |
| **RAM** | 4 GB minimum (8 GB recommended) |
| **USB Port** | USB-A (for LiDAR adapter) |
| **Disk Space** | ~5 GB for ROS 2 + workspace |

> **⚠️ Important:** ROS 2 Humble must already be installed on your system. If not, follow the [official installation guide](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debians.html) first.

---

## 4. Workspace Creation

Create a dedicated ROS 2 workspace for this project:

```bash
mkdir -p ~/slam_ws/src
cd ~/slam_ws/src
```

**Explanation:**
- `~/slam_ws` — the root of your colcon workspace
- `~/slam_ws/src` — where all ROS 2 packages (source code) live
- `colcon build` will later generate `build/`, `install/`, and `log/` directories automatically

```
slam_ws/
├── src/          ← Clone packages here
├── build/        ← Generated by colcon build
├── install/      ← Generated by colcon build
└── log/          ← Generated by colcon build
```

---

## 5. Install ROS 2 Humble Dependencies

Update your package list and install the required ROS 2 packages:

```bash
sudo apt update

# SLAM algorithm
sudo apt install ros-humble-slam-toolbox

# TF2 diagnostic tools
sudo apt install ros-humble-tf2-tools

# 3D visualization
sudo apt install ros-humble-rviz2

# Map saving/loading utility
sudo apt install ros-humble-nav2-map-server
```

### Package Descriptions

| Package | Purpose |
|---------|---------|
| `ros-humble-slam-toolbox` | The core SLAM algorithm — builds occupancy grid maps from LiDAR data |
| `ros-humble-tf2-tools` | Utilities for inspecting and visualizing the TF transform tree |
| `ros-humble-rviz2` | The ROS 2 3D visualization tool for viewing maps, scans, and TF frames |
| `ros-humble-nav2-map-server` | Tools for saving and loading occupancy grid maps (`.pgm` + `.yaml`) |

---

## 6. Clone the LiDAR Driver

Clone the official Slamtec ROS 2 driver into your workspace `src/` directory:

```bash
cd ~/slam_ws/src

git clone https://github.com/Slamtec/sllidar_ros2.git
```

This driver provides:
- Serial communication with the RP-LiDAR hardware
- Publishing `sensor_msgs/LaserScan` on the `/scan` topic
- Pre-built launch files for different RP-LiDAR models

---

## 7. Build Workspace

Source ROS 2 Humble and build the workspace with colcon:

```bash
cd ~/slam_ws

source /opt/ros/humble/setup.bash

colcon build --symlink-install
```

**Build flags explained:**

| Flag | Effect |
|------|--------|
| `--symlink-install` | Creates symbolic links instead of copying files. This means you can edit Python launch files without rebuilding. |

**Expected output:**
```
Starting >>> sllidar_ros2
Finished <<< sllidar_ros2 [10.5s]

Summary: 1 package finished [10.9s]
```

---

## 8. Source Workspace

After building, source the workspace so ROS 2 can find your packages:

```bash
source ~/slam_ws/install/setup.bash
```

> **💡 Tip:** Add this to your `~/.bashrc` to avoid running it every terminal session:
> ```bash
> echo "source ~/slam_ws/install/setup.bash" >> ~/.bashrc
> source ~/.bashrc
> ```

---

## 9. Configure LiDAR Permissions

By default, Linux restricts access to USB serial devices (`/dev/ttyUSB*`). Run the provided udev rules script to grant permanent access:

```bash
cd ~/slam_ws/src/sllidar_ros2

source scripts/create_udev_rules.sh
```

**What this does:**
- Creates a udev rule in `/etc/udev/rules.d/`
- Grants read/write permission on `/dev/ttyUSB*` to non-root users
- Persists across reboots

**After running the script:** Physically disconnect and reconnect the RP-LiDAR USB cable.

---

## 10. Verify LiDAR Detection

After reconnecting the LiDAR, verify the device appears:

```bash
ls /dev/ttyUSB*
```

**Expected output:**
```
/dev/ttyUSB0
```

If you see `/dev/ttyUSB0`, the operating system has successfully detected the RP-LiDAR A1. If nothing appears, see the [Troubleshooting Guide](#21-troubleshooting-guide).

---

## 11. Visualize RP-LiDAR A1

Launch the RP-LiDAR A1 with RViz2 using the built-in launch file:

```bash
ros2 launch sllidar_ros2 view_sllidar_a1_launch.py
```

**What happens:**

| Component | Action |
|-----------|--------|
| `sllidar_ros2_node` | Starts, connects to `/dev/ttyUSB0`, begins spinning the LiDAR motor |
| `/scan` topic | `sensor_msgs/LaserScan` messages begin publishing at ~7.5 Hz |
| RViz2 | Opens automatically displaying a live 360° point cloud |
| Health Status | Terminal prints: `RPlidar health status : 0 Good` |

**In RViz2, you should see:**
- A colorful 360° ring of dots representing the LaserScan data
- Distances to surrounding walls and objects

---

## 12. Verify Laser Data

In a new terminal, inspect the raw `/scan` topic:

```bash
ros2 topic echo /scan
```

**Sample output:**
```yaml
header:
  stamp:
    sec: 1718000000
    nanosec: 123456789
  frame_id: laser
angle_min: -3.141592653589793     # -180° (radians)
angle_max: 3.141592653589793      #  180° (radians)
angle_increment: 0.017453292519   # ~1° per step
time_increment: 0.00020833        # time between measurements
scan_time: 0.13333333             # time for full 360° scan
range_min: 0.15000000596046448    # minimum valid range (15 cm)
range_max: 12.0                   # maximum valid range (12 m)
ranges:                           # array of distances in meters
  - 1.2300000190734863
  - 1.2399998903274536
  - inf                           # inf = out of range or no reflection
  ...
intensities:                      # signal strength (0-255)
  - 47.0
  - 52.0
  ...
```

### LaserScan Field Explanations

| Field | Description |
|-------|-------------|
| `frame_id` | TF frame this scan is attached to (must be `laser`) |
| `angle_min/max` | Angular sweep range in radians |
| `angle_increment` | Angular step size between samples |
| `range_min/max` | Valid measurement window (readings outside = `inf` or `nan`) |
| `ranges[]` | Distance to nearest surface at each angle (meters) |
| `intensities[]` | Laser return signal strength at each angle |

---

## 13. Create Static TF

SLAM Toolbox requires a TF (Transform) tree to know the spatial relationship between reference frames. Without this, the map cannot be generated.

### Why TF is Required

The `/scan` topic data is in the `laser` frame, but SLAM needs to reason about the robot's body (`base_link`) and the global reference (`map`). The **TF tree** provides this chain of relationships.

Run the static transform publisher to connect `base_link` → `laser`:

```bash
ros2 run tf2_ros static_transform_publisher \
  0 0 0 0 0 0 base_link laser
```

**Arguments explained:**

| Argument | Value | Meaning |
|----------|-------|---------|
| `x y z` | `0 0 0` | No translation (LiDAR at robot center) |
| `roll pitch yaw` | `0 0 0` | No rotation (LiDAR level, forward-facing) |
| `parent_frame` | `base_link` | The robot body frame |
| `child_frame` | `laser` | The LiDAR sensor frame |

> **📌 Note:** On a real robot, `x y z` would reflect the physical offset of the LiDAR from the robot center (e.g., `0.1 0 0.2` if the LiDAR is 10 cm forward and 20 cm above the robot base).

---

## 14. Verify TF Tree

Verify all transforms are correctly connected:

```bash
ros2 run tf2_tools view_frames
```

This generates a `frames.pdf` file. Open it to see the tree structure.

**Expected TF Tree:**

```
map
 └── odom
      └── base_link
           └── laser
```

![TF Tree Diagram](images/tf_tree.png)

### Frame Descriptions

| Frame | Description |
|-------|-------------|
| `map` | Global fixed reference frame. The occupancy grid is published in this frame. |
| `odom` | Odometry frame. Continuously tracks robot motion (may drift over time). |
| `base_link` | Robot body center frame. All robot components are defined relative to this. |
| `laser` | LiDAR sensor frame. All `LaserScan` data is in this frame. |

> **⚠️ Warning:** If the TF tree is broken (missing links), SLAM Toolbox will fail silently. Always verify the tree before launching SLAM.

---

## 15. Launch SLAM Toolbox

Start the SLAM Toolbox in online asynchronous mode:

```bash
ros2 launch slam_toolbox online_async_launch.py
```

### Understanding the Modes

| Mode | Description | Use Case |
|------|-------------|----------|
| `online_async` | Processes scans asynchronously in real time | **← Use this for live mapping** |
| `online_sync` | Synchronous processing — waits for each scan | Slower, more accurate |
| `offline` | Processes a pre-recorded bag file | Post-processing |
| `lifelong` | Continuous long-term mapping with loop closure | Large environment mapping |

### What SLAM Toolbox Does

```
                    ┌──────────────────────────────────┐
                    │         SLAM Toolbox              │
  /scan ──────────▶ │                                  │
                    │  1. Receive LaserScan             │
                    │  2. Scan Matching (ICP/CSM)       │──▶  /map topic
  /tf   ──────────▶ │  3. Pose Estimation               │
                    │  4. Loop Closure Detection        │──▶  /pose topic
                    │  5. Graph Optimization            │
                    │  6. Occupancy Grid Update         │
                    └──────────────────────────────────┘
```

**Key processes:**
- **Scan Matching** — Compares current scan to previous scans to estimate robot motion
- **Loop Closure** — Detects when the robot returns to a previously visited location and corrects accumulated drift
- **Occupancy Grid** — Updates the probability grid map at each step

---

## 16. RViz Mapping Configuration

Open RViz2 (if not already open):

```bash
rviz2
```

### Step-by-Step RViz Configuration

**Step 1: Set Fixed Frame**
- In the left panel, find **"Global Options"**
- Set **"Fixed Frame"** to: `map`

**Step 2: Add Map Display**
- Click **"Add"** → **"By Topic"** → Select `/map`
- Alternatively: **"Add"** → **"Map"** → set Topic to `/map`
- Set QoS: `Reliability = Reliable`, `Durability = Transient Local`

**Step 3: Add LaserScan Display**
- Click **"Add"** → **"By Topic"** → Select `/scan`
- Adjust **"Size"** to `0.03` for better visibility

**Step 4: Add TF Display**
- Click **"Add"** → **"TF"**
- Uncheck frames you don't need to reduce clutter

**QoS Settings for Map:**

| Setting | Value | Reason |
|---------|-------|--------|
| Reliability | `Reliable` | Ensures no map updates are dropped |
| Durability | `Transient Local` | Receives the last published map immediately on subscribe |

![RViz2 Mapping Session](images/rviz_mapping.png)

### Save RViz Configuration

```bash
File → Save Config As → ~/slam_ws/rviz/mapping.rviz
```

Or use the pre-configured file from this repository:
```bash
rviz2 -d ~/slam_ws/src/ros2_humble_rplidar_a1_slam/rviz/mapping.rviz
```

---

## 17. Mapping Procedure

Good mapping technique significantly affects map quality. Follow these guidelines:

### ✅ Correct Mapping Technique

```
Movement Pattern for Best Results:

  1. Start at room center        2. Sweep walls slowly
  
      ┌──────────────┐               ┌──────────────┐
      │              │               │→→→→→→→→→→→→→│
      │     START    │               │              │
      │      ★       │               │              │
      │              │               │              │
      └──────────────┘               └──────────────┘

  3. Complete room outline       4. Navigate through doors
  
      ┌──────────────┐               ┌──────┬───────┐
      │↑            ↓│               │      │       │
      │↑            ↓│               │      │  ★──▶│
      │↑     ★──▶  ↓│               │      │       │
      │↑↑↑↑↑↑↑↑↑↑↑↑↑│               └──────┴───────┘
      └──────────────┘
```

### Mapping Guidelines

| ✅ Do | ❌ Don't |
|------|---------|
| Hold LiDAR level (parallel to floor) | Tilt LiDAR at steep angles |
| Move slowly and deliberately | Move quickly or jerk the sensor |
| Pause briefly in corners | Skip corners and narrow corridors |
| Complete closed loops through rooms | Map only one direction through a corridor |
| Maintain ~1 m/s max speed | Run or move faster than 1.5 m/s |
| Map in good lighting conditions | Map in direct sunlight (reflections cause errors) |

### Why Slow Movement Matters

The RP-LiDAR A1 scans at ~7.5 Hz. At 1 m/s speed:
```
Distance between scans = 1.0 m/s ÷ 7.5 Hz = 0.133 m between each scan
```
This ~13 cm gap is manageable for scan matching. At 2 m/s:
```
Distance between scans = 2.0 m/s ÷ 7.5 Hz = 0.266 m between each scan
```
Larger gaps make scan matching harder, increasing drift.

### Loop Closure

When you return to a previously mapped area:
```
  First pass:              Return pass:
  ┌──────────────┐         ┌──────────────┐
  │  →→→→→→→    │         │  ←←←←←←←    │
  │             │         │             │
  │  START      │         │         END  │
  └──────────────┘         └──────────────┘
                    Loop Closure!
                    SLAM detects the match and
                    corrects accumulated drift ✓
```

---

## 18. Verify Map Generation

Confirm the map is being generated by checking its metadata:

```bash
ros2 topic echo /map_metadata
```

**Expected output:**
```yaml
map_load_time:
  sec: 0
  nanosec: 0
resolution: 0.05000000074505806   # 5 cm per cell
width: 384                        # grid width in cells
height: 384                       # grid height in cells
origin:
  position:
    x: -9.600000381469727
    y: -9.600000381469727
    z: 0.0
  orientation:
    x: 0.0
    y: 0.0
    z: 0.0
    w: 1.0
```

### Interpreting Map Metadata

| Field | Meaning |
|-------|---------|
| `resolution` | Real-world size of each grid cell (0.05 m = 5 cm) |
| `width × height` | Grid dimensions in cells |
| `origin` | Real-world position of the bottom-left corner of the map |

**Map coverage calculation:**
```
Physical size = width × resolution = 384 × 0.05 m = 19.2 m × 19.2 m
```

---

## 19. Save Map

When satisfied with your map, save it using nav2_map_server:

```bash
ros2 run nav2_map_server map_saver_cli -f my_map
```

**Generated files:**

```
my_map.pgm    ← Portable Gray Map image (the actual map pixels)
my_map.yaml   ← Map configuration/metadata file
```

### Map YAML Contents

```yaml
image: my_map.pgm
mode: trinary
resolution: 0.05
origin: [-9.6, -9.6, 0]
negate: 0
occupied_thresh: 0.65   # cells with probability > 65% = occupied
free_thresh: 0.25       # cells with probability < 25% = free
```

### The PGM Map Image

![Example Occupancy Grid Map](images/map_example.png)

| Pixel Color | Meaning | Probability |
|-------------|---------|-------------|
| White (255) | Free space | < 25% occupied |
| Black (0) | Wall/Obstacle | > 65% occupied |
| Gray (128) | Unknown | 25%–65% |

> **💡 Tip:** Save maps frequently during mapping. Use descriptive names:
> ```bash
> ros2 run nav2_map_server map_saver_cli -f ~/maps/office_map_v1
> ```

---

## 20. Load Saved Map

Use `nav2_map_server` to reload a previously saved map:

```bash
# Source ROS 2
source /opt/ros/humble/setup.bash
source ~/slam_ws/install/setup.bash

# Start map server with saved map
ros2 run nav2_map_server map_server --ros-args \
  -p yaml_filename:=my_map.yaml

# In a new terminal, activate the map server lifecycle
ros2 lifecycle set /map_server configure
ros2 lifecycle set /map_server activate
```

**Verify the map is published:**
```bash
ros2 topic echo /map --once
```

You should see the map metadata appear. Visualize in RViz2 by subscribing to `/map`.

---

## 21. Troubleshooting Guide

See the detailed guide: 📄 [docs/troubleshooting.md](docs/troubleshooting.md)

### No Map Received in RViz2

**Symptoms:** RViz2 shows "No map received" or a blank viewport.

**Checklist:**
- [ ] Is Fixed Frame set to `map`?
- [ ] Is `slam_toolbox` running? Check: `ros2 node list | grep slam`
- [ ] Is the `/map` topic publishing? Check: `ros2 topic hz /map`
- [ ] Is the TF tree complete? Check: `ros2 run tf2_tools view_frames`
- [ ] Are QoS settings correct? (Reliability: Reliable, Durability: Transient Local)

### No LiDAR Data

```bash
# Check USB detection
ls /dev/ttyUSB*

# Check scan topic
ros2 topic echo /scan --once

# Check topic frequency
ros2 topic hz /scan
```

**Expected:** `/dev/ttyUSB0` present, `/scan` publishing at ~7.5 Hz.

### Queue Full Warnings

**Symptom:** Terminal shows `"Warning: Time jump detected"` or `"Message queue full"`.

**Causes and Solutions:**

| Cause | Solution |
|-------|---------|
| High CPU load | Close unnecessary applications |
| Too many RViz displays | Remove unused displays |
| LiDAR rate too high | Reduce scan rate in SLAM Toolbox params |
| Underpowered hardware | Increase `--symlink-install` cache |

### TF Transform Errors

```bash
# View current TF tree
ros2 run tf2_tools view_frames

# Monitor TF for errors (run for 5 seconds)
ros2 run tf2_ros tf2_monitor

# Check a specific transform
ros2 run tf2_ros tf2_echo map base_link
```

**Common error:** `"No connection between 'map' and 'laser'"` — means a TF link is missing. Ensure `static_transform_publisher` is running.

---

## 22. Future Extensions

After mastering basic SLAM mapping, extend your system with:

### 🧭 Nav2 Navigation Stack
Use your saved map to enable autonomous robot navigation:
```bash
sudo apt install ros-humble-nav2-bringup
ros2 launch nav2_bringup navigation_launch.py map:=my_map.yaml
```

### 📍 AMCL Localization
Adaptive Monte Carlo Localization — localize a robot on a known map:
```bash
sudo apt install ros-humble-nav2-amcl
```
AMCL uses a particle filter to estimate robot position on a pre-built map without SLAM.

### 🛣️ Path Planning
Nav2's path planners (A*, Dijkstra, NavFn) compute optimal paths:
```bash
ros2 topic pub /goal_pose geometry_msgs/PoseStamped "..."
```

### 🚧 Obstacle Avoidance
The Nav2 costmap layers add inflation around obstacles:
- **Static Layer** — uses saved map
- **Obstacle Layer** — detects real-time LiDAR obstacles
- **Inflation Layer** — safety buffer around obstacles

### 🏠 Multi-Room Mapping
For large environments, use SLAM Toolbox's `lifelong` mode:
```bash
ros2 launch slam_toolbox lifelong_launch.py
```

### 🤖 Autonomous Mobile Robot (AMR)
Complete AMR system stack:
```
Sensors → SLAM → Map → AMCL → Path Planner → Controller → Actuators
```

---

## 📁 Repository Structure

```
ros2_humble_rplidar_a1_slam/
│
├── README.md                    ← This file
├── docs/
│   ├── installation.md          ← Detailed installation guide
│   ├── lidar_setup.md           ← LiDAR hardware setup
│   ├── slam_toolbox.md          ← SLAM Toolbox configuration
│   ├── rviz_setup.md            ← RViz2 setup and usage
│   ├── map_saving.md            ← Map saving and loading
│   └── troubleshooting.md       ← Common problems and fixes
│
├── launch/
│   └── slam_mapping.launch.py   ← All-in-one launch file
│
├── rviz/
│   └── mapping.rviz             ← Pre-configured RViz2 layout
│
└── images/
    ├── tf_tree.png              ← TF tree diagram
    ├── rviz_mapping.png         ← RViz2 mapping screenshot
    └── map_example.png          ← Example occupancy grid map
```

---

## 📚 Further Reading

- [ROS 2 Humble Documentation](https://docs.ros.org/en/humble/)
- [SLAM Toolbox Wiki](https://github.com/SteveMacenski/slam_toolbox)
- [sllidar_ros2 Driver](https://github.com/Slamtec/sllidar_ros2)
- [Nav2 Documentation](https://navigation.ros.org/)
- [Slamtec RP-LiDAR A1 Datasheet](https://www.slamtec.com/en/Lidar/A1)

---

## 📄 License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

**Made with ❤️ for the ROS 2 robotics community**  
*Happy Mapping! 🗺️🤖*

</div>
