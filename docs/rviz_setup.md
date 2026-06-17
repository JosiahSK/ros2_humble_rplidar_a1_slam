# 🖥️ RViz2 Setup — SLAM Visualization Guide

Step-by-step guide for configuring RViz2 to visualize RP-LiDAR A1 scan data and SLAM Toolbox mapping.

---

## Launching RViz2

```bash
# Basic launch
rviz2

# With pre-configured layout (from this repository)
rviz2 -d ~/slam_ws/src/ros2_humble_rplidar_a1_slam/rviz/mapping.rviz
```

---

## RViz2 Interface Overview

```
┌──────────────────────────────────────────────────────────┐
│  File  Edit  View  Window  Help          [Toolbar]       │
├──────────────┬───────────────────────────────────────────┤
│              │                                           │
│   Displays   │              3D Viewport                  │
│   Panel      │                                           │
│  ┌─────────┐ │   (Map, LaserScan, TF frames              │
│  │ Map     │ │    displayed here)                        │
│  │ Laser.. │ │                                           │
│  │ TF      │ │                                           │
│  └─────────┘ │                                           │
│              │                                           │
├──────────────┴──────────────────────────────┬────────────┤
│  Global Options     Fixed Frame: [map    ▼] │   Views    │
└─────────────────────────────────────────────┴────────────┘
```

---

## Step 1: Set Fixed Frame

The **Fixed Frame** defines the coordinate reference for everything displayed in RViz2.

1. In the bottom-left **"Global Options"** section
2. Click the **"Fixed Frame"** dropdown
3. Type or select: `map`

> **⚠️ Critical:** If Fixed Frame is not set to `map`, nothing will display correctly. The map SLAM Toolbox publishes is in the `map` frame.

---

## Step 2: Add Map Display

### Method A: By Topic (Easiest)

1. Click **"Add"** button (bottom of Displays panel)
2. Select tab: **"By Topic"**
3. Find `/map` → `Map` → Click **OK**

### Method B: By Display Type

1. Click **"Add"**
2. Select tab: **"By Display Type"**
3. Select **"Map"** → Click **OK**
4. In the Map display properties, set:
   - **Topic**: `/map`

### QoS Settings (Critical for Map Display)

Expand the Map display → click **"Topic"** → **"QoS"**:

| Setting | Value | Why |
|---------|-------|-----|
| **Reliability** | `Reliable` | Ensure no map packets are dropped |
| **Durability** | `Transient Local` | Receive the last map immediately on startup |
| **History** | `Keep Last` | Use most recent map data |

Without `Transient Local`, you'll need to wait for the next map publish to see anything.

---

## Step 3: Add LaserScan Display

1. Click **"Add"** → **"By Topic"** → `/scan` → **LaserScan** → **OK**

### LaserScan Properties

| Property | Recommended Value | Notes |
|----------|------------------|-------|
| **Topic** | `/scan` | The LiDAR scan topic |
| **Size (m)** | `0.03` | Point size in RViz (3 cm) |
| **Color Transformer** | `Intensity` or `FlatColor` | Color by signal strength |
| **Color** | Cyan (`0, 255, 255`) | High visibility against dark map |
| **Alpha** | `1.0` | Fully opaque |
| **Decay Time** | `0.0` | Show only current scan (0 = no decay) |

---

## Step 4: Add TF Display

1. Click **"Add"** → **"TF"** → **OK**

### TF Properties

| Property | Recommended Value |
|----------|------------------|
| **Show Axes** | ✅ Enabled |
| **Show Names** | ✅ Enabled |
| **Frame Timeout** | `15.0` seconds |
| **Marker Scale** | `0.3` (30 cm axis length) |

To reduce clutter, uncheck specific frames you don't need under **"Frames"** → uncheck all except `map`, `base_link`, `laser`.

---

## Step 5: Add Robot Model (Optional)

If you have a URDF robot description:

1. Click **"Add"** → **"RobotModel"** → **OK**

For a simple LiDAR-only setup without a URDF, skip this step.

---

## Full RViz Display Configuration

```
Global Options:
  Fixed Frame: map
  Background Color: [48, 48, 48]  # Dark gray

Displays:
├── Map
│   ├── Topic: /map
│   ├── QoS Reliability: Reliable
│   ├── QoS Durability: Transient Local
│   ├── Color Scheme: map
│   └── Alpha: 0.7
│
├── LaserScan
│   ├── Topic: /scan
│   ├── Size (m): 0.03
│   ├── Color Transformer: FlatColor
│   ├── Color: [0, 220, 255]
│   └── Decay Time: 0.0
│
└── TF
    ├── Show Axes: true
    ├── Show Names: true
    └── Marker Scale: 0.3
```

---

## Navigating the 3D Viewport

| Action | Mouse/Keyboard |
|--------|---------------|
| **Rotate view** | Left-click + drag |
| **Pan view** | Middle-click + drag (or Shift + Left-click) |
| **Zoom in/out** | Scroll wheel |
| **Reset view** | Press `R` |
| **Top-down view** | Press `2` (Numpad) |
| **Select object** | Press `S`, then left-click |

> **💡 Tip:** For 2D SLAM mapping, use the **top-down orthographic view** (press `2` or set camera type to "Top-Down Orthographic" in the Views panel). This shows the map as a floor plan.

---

## Setting Top-Down View

For 2D mapping, a top-down view is most intuitive:

1. In the **Views** panel (right side), click the dropdown
2. Select **"TopDownOrtho"**
3. Set:
   - **Near Clip Distance**: `0.01`
   - **Scale**: adjust until the full map is visible

---

## Saving Your RViz Configuration

Save the current configuration for reuse:

```
File → Save Config As → ~/slam_ws/rviz/mapping.rviz
```

Or save directly:
```
File → Save Config (Ctrl+S)
```

Load saved config:
```bash
rviz2 -d ~/slam_ws/rviz/mapping.rviz
```

---

## Troubleshooting RViz

### "No map received"
- Verify Fixed Frame is `map`
- Check: `ros2 topic hz /map` — should be ~0.2 Hz
- Verify QoS Durability is `Transient Local`

### LaserScan not visible
- Verify Fixed Frame matches `frame_id` from `/scan` (should be `laser`)
- Check: `ros2 topic hz /scan` — should be ~7.5 Hz
- Try increasing the point size

### TF tree errors in RViz
- Look for yellow warning icons in the TF display
- Run `ros2 run tf2_tools view_frames` to diagnose

### RViz crashes or freezes
- Reduce the number of active displays
- Increase GPU drivers / use `--opengl21` flag:
  ```bash
  LIBGL_ALWAYS_SOFTWARE=1 rviz2
  ```

---

## Next Steps

→ Continue to [Map Saving](map_saving.md)
