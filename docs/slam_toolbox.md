# 🗺️ SLAM Toolbox — Configuration & Usage

Comprehensive guide for using SLAM Toolbox with the RP-LiDAR A1 for 2D occupancy grid mapping.

---

## What is SLAM Toolbox?

SLAM Toolbox is a production-grade ROS 2 SLAM package developed by Steve Macenski. It supports:

- **Online SLAM** — Real-time mapping as the robot moves
- **Lifelong Mapping** — Continuous map updates over long periods
- **Map Serialization** — Save/load map sessions with full pose graph
- **Loop Closure** — Detect when the robot returns to a visited location
- **Localization Mode** — Localize on an existing map without modifying it

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    SLAM Toolbox Pipeline                    │
│                                                             │
│  ┌──────────┐   /scan    ┌────────────────────────────┐    │
│  │RP-LiDAR  │──────────▶ │    Scan Preprocessor       │    │
│  │   Node   │            │  (filtering, voxelization) │    │
│  └──────────┘            └────────────┬───────────────┘    │
│                                       │                    │
│  ┌──────────┐   /tf      ┌────────────▼───────────────┐    │
│  │ TF Tree  │──────────▶ │   Scan Matcher (CSM/ICP)   │    │
│  │          │            │  (current vs. prior scans) │    │
│  └──────────┘            └────────────┬───────────────┘    │
│                                       │                    │
│                          ┌────────────▼───────────────┐    │
│                          │    Pose Graph Optimizer    │──▶ /map
│                          │  (loop closure detection)  │    │
│                          └────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

---

## Operating Modes

### Online Async (Recommended for Beginners)

```bash
ros2 launch slam_toolbox online_async_launch.py
```

**How it works:**
- Processes incoming `/scan` messages asynchronously
- Maintains a queue of scans to process
- Does not block sensor input while matching
- Best for real-time mapping on typical hardware

### Online Sync

```bash
ros2 launch slam_toolbox online_sync_launch.py
```

**How it works:**
- Waits for each scan to be fully processed before accepting the next
- More accurate but may drop scans on slower hardware
- Best for post-processing or high-accuracy requirements

---

## TF Requirements

SLAM Toolbox requires specific TF frames to function:

```
Required TF Chain:
odom ──▶ base_link ──▶ laser

SLAM Toolbox produces:
map ──▶ odom
```

**Start TF publisher first:**

```bash
# Terminal 1: Static TF (base_link → laser)
ros2 run tf2_ros static_transform_publisher \
  0 0 0 0 0 0 base_link laser

# Terminal 2: Static TF (odom → base_link, if no odometry source)
ros2 run tf2_ros static_transform_publisher \
  0 0 0 0 0 0 odom base_link
```

> **Note:** On a real robot with encoders or IMU, the `odom → base_link` transform is published by your robot's odometry node, not a static publisher.

---

## Verify SLAM is Running

```bash
# Check slam_toolbox node is active
ros2 node list | grep slam

# Check map topic
ros2 topic hz /map

# Check published topics
ros2 topic list | grep -E "map|pose"
```

**Expected topics:**
```
/map
/map_metadata
/pose
/slam_toolbox/scan_visualization
```

---

## SLAM Toolbox Configuration Parameters

The default config file is located at:
```
/opt/ros/humble/share/slam_toolbox/config/mapper_params_online_async.yaml
```

### Key Parameters

```yaml
slam_toolbox:
  ros__parameters:

    # --- Solver Settings ---
    solver_plugin: solver_plugins::CeresSolver
    ceres_linear_solver: SPARSE_NORMAL_CHOLESKY
    ceres_preconditioner: SCHUR_JACOBI
    ceres_trust_strategy: LEVENBERG_MARQUARDT
    ceres_dogleg_type: TRADITIONAL_DOGLEG
    ceres_loss_function: None

    # --- Map Parameters ---
    odom_frame: odom
    map_frame: map
    base_frame: base_link
    scan_topic: /scan
    mode: mapping           # mapping | localization

    # --- Processing ---
    debug_logging: false
    throttle_scans: 1       # process every Nth scan (1 = all scans)
    transform_publish_period: 0.02   # seconds between TF publishes
    map_update_interval: 5.0         # seconds between map publishes

    # --- Resolution ---
    resolution: 0.05                  # map cell size in meters (5 cm)
    max_laser_range: 12.0             # max LiDAR range to use
    minimum_travel_distance: 0.5      # meters before new scan added
    minimum_travel_heading: 0.5       # radians before new scan added

    # --- Scan Matching ---
    scan_buffer_size: 10
    scan_buffer_maximum_scan_distance: 10.0
    link_match_minimum_response_fine: 0.1
    link_scan_maximum_distance: 1.5
    loop_search_maximum_distance: 3.0

    # --- Loop Closure ---
    do_loop_closing: true
    loop_match_minimum_chain_size: 10
    loop_match_maximum_variance_coarse: 3.0
    loop_match_minimum_response_coarse: 0.35
    loop_match_minimum_response_fine: 0.45
```

### Tuning Tips

| Parameter | Increase | Decrease |
|-----------|----------|----------|
| `resolution` | Coarser map, faster | Finer map, slower |
| `minimum_travel_distance` | Fewer scan inserts | More scan inserts (more accurate) |
| `map_update_interval` | Less frequent map publishes | More frequent map updates |
| `max_laser_range` | Larger area per scan | Filter out distant noisy readings |

---

## Custom Configuration File

Create a custom parameter file:

```bash
mkdir -p ~/slam_ws/src/ros2_humble_rplidar_a1_slam/config
nano ~/slam_ws/src/ros2_humble_rplidar_a1_slam/config/slam_params.yaml
```

```yaml
# config/slam_params.yaml
slam_toolbox:
  ros__parameters:
    odom_frame: odom
    map_frame: map
    base_frame: base_link
    scan_topic: /scan
    mode: mapping
    
    # Optimized for RP-LiDAR A1
    max_laser_range: 12.0
    resolution: 0.05
    minimum_travel_distance: 0.3
    minimum_travel_heading: 0.3
    map_update_interval: 2.0
    
    do_loop_closing: true
    debug_logging: false
```

Launch with custom config:
```bash
ros2 launch slam_toolbox online_async_launch.py \
  params_file:=$HOME/slam_ws/src/ros2_humble_rplidar_a1_slam/config/slam_params.yaml
```

---

## SLAM Services

SLAM Toolbox exposes ROS 2 services for map management:

```bash
# List available services
ros2 service list | grep slam_toolbox
```

**Key services:**

| Service | Purpose |
|---------|---------|
| `/slam_toolbox/save_map` | Save map as PGM + YAML |
| `/slam_toolbox/serialize_map` | Save full pose graph session |
| `/slam_toolbox/deserialize_map` | Load a serialized session |
| `/slam_toolbox/clear_changes` | Discard recent unsaved changes |
| `/slam_toolbox/toggle_interactive_mode` | Enable interactive map editing |

### Save Map via Service

```bash
ros2 service call /slam_toolbox/save_map slam_toolbox/srv/SaveMap \
  "name: {data: 'my_slam_map'}"
```

---

## Performance Monitoring

Monitor SLAM Toolbox CPU and memory usage:

```bash
# CPU/memory for slam_toolbox
top -p $(pgrep -f slam_toolbox) 

# Or use htop
htop

# Monitor transform latency
ros2 run tf2_ros tf2_monitor map base_link
```

**Typical resource usage on Ubuntu 22.04 (i7, 8GB RAM):**

| Metric | Value |
|--------|-------|
| CPU Usage | 15–30% (single core) |
| Memory | 200–500 MB |
| Map Publish Rate | 0.2 Hz (every 5s) |
| Scan Processing Rate | 7.5 Hz (matching LiDAR) |

---

## Next Steps

→ Continue to [RViz2 Setup](rviz_setup.md)
