# 🔧 RP-LiDAR A1 Hardware Setup

Complete guide for connecting, configuring, and verifying the RP-LiDAR A1 sensor on Ubuntu 22.04 with ROS 2 Humble.

---

## Hardware Overview

```
RP-LiDAR A1 Physical Components:

┌─────────────────────────────────────────────────────────┐
│                     RP-LiDAR A1                         │
│                                                         │
│   ┌─────────────────┐         USB Adapter               │
│   │   Rotating      │              │                    │
│   │   Laser Head    │◀─── Flat Flex Cable ───▶ [USB-A] │
│   │   (360° scan)   │                                   │
│   └─────────────────┘                                   │
│          │                                              │
│    Bearing/Motor                                        │
└─────────────────────────────────────────────────────────┘
```

**Components included:**
- Rotating LiDAR scan head (motor + laser + photodetector)
- Flexible ribbon cable
- USB interface adapter (TTL-to-USB converter)
- Mounting plate

---

## Physical Connection

### Step 1: Assemble the LiDAR

1. Attach the ribbon cable from the scan head to the USB adapter
2. Ensure the cable is firmly seated (gently push until it clicks)
3. The adapter has a micro-USB or USB-A connector on the other end

### Step 2: Connect to Computer

```bash
# BEFORE plugging in, check existing USB devices
ls /dev/ttyUSB*
# (may return "no such file" — that's okay)

# NOW plug in the RP-LiDAR USB cable

# Check again
ls /dev/ttyUSB*
```

**Expected after connection:**
```
/dev/ttyUSB0
```

### Step 3: Monitor dmesg for Connection Confirmation

```bash
dmesg | tail -20
```

**Expected output includes:**
```
[12345.678] usb 1-1.2: new full-speed USB device number 5 using xhci_hcd
[12345.890] usb 1-1.2: New USB device found, idVendor=10c4, idProduct=ea60
[12345.901] usb 1-1.2: Product: CP2102 USB to UART Bridge Controller
[12345.912] cp210x 1-1.2:1.0: cp210x converter detected
[12345.934] usb 1-1.2: cp210x converter now attached to ttyUSB0
```

---

## Configure USB Permissions (udev Rules)

By default, only `root` users can access `/dev/ttyUSB*`. The udev rules script fixes this permanently.

### Method 1: Official Script (Recommended)

```bash
cd ~/slam_ws/src/sllidar_ros2
source scripts/create_udev_rules.sh
```

### Method 2: Manual udev Rule

If the script fails, create the rule manually:

```bash
# Create udev rule
sudo nano /etc/udev/rules.d/rplidar.rules
```

Add the following line:
```
KERNEL=="ttyUSB*", ATTRS{idVendor}=="10c4", ATTRS{idProduct}=="ea60", MODE="0666", GROUP="dialout"
```

Save, then apply:
```bash
sudo udevadm control --reload-rules
sudo udevadm trigger
```

### Method 3: Add User to dialout Group

```bash
sudo usermod -aG dialout $USER
# Log out and log back in for changes to take effect
```

### Verify Permissions

```bash
ls -la /dev/ttyUSB0
```

**Expected:**
```
crw-rw-rw- 1 root dialout 188, 0 Jun 17 10:00 /dev/ttyUSB0
```
The `rw-rw-rw-` means all users have read/write access.

---

## Reconnect the LiDAR

After applying udev rules:

1. **Unplug** the USB cable from the computer
2. Wait 3 seconds
3. **Plug back in** the USB cable
4. Verify detection: `ls /dev/ttyUSB*`

---

## Test LiDAR Communication

### Quick Connectivity Test

```bash
source /opt/ros/humble/setup.bash
source ~/slam_ws/install/setup.bash

# Launch with RViz2
ros2 launch sllidar_ros2 view_sllidar_a1_launch.py
```

**Expected terminal output:**
```
[sllidar_ros2_node]: RPLIDAR running on /dev/ttyUSB0 at 115200 bps
[sllidar_ros2_node]: RPlidar health status : 0 Good
[sllidar_ros2_node]: RPlidar S/N: XXXXXXXXXXXXXXXXXXXXX
[sllidar_ros2_node]: Firmware Ver: 1.29
[sllidar_ros2_node]: Hardware Rev: 7
```

### Verify Scan Topic

In a separate terminal:

```bash
ros2 topic list | grep scan
```

Expected:
```
/scan
```

```bash
ros2 topic hz /scan
```

Expected:
```
average rate: 7.504
  min: 0.126s max: 0.141s std dev: 0.00234s window: 25
```

---

## LiDAR Node Parameters

The `sllidar_ros2` node accepts these parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `serial_port` | `/dev/ttyUSB0` | USB device path |
| `serial_baudrate` | `115200` | Communication baud rate |
| `frame_id` | `laser` | TF frame name for LaserScan |
| `inverted` | `false` | Invert scan (for upside-down mounting) |
| `angle_compensate` | `true` | Enable angle compensation |
| `scan_mode` | `Standard` | Scan resolution mode |

To override parameters:
```bash
ros2 run sllidar_ros2 sllidar_ros2_node \
  --ros-args \
  -p serial_port:=/dev/ttyUSB0 \
  -p frame_id:=laser
```

---

## Common Hardware Issues

### LiDAR Motor Not Spinning

```bash
# Check if the node started but motor isn't spinning
ros2 topic hz /scan
# If rate is 0, check power supply

# RPLidar requires clean 5V USB power
# Try a different USB port or powered USB hub
```

### Multiple USB Devices

If you have other USB-serial devices:
```bash
ls /dev/ttyUSB*
# /dev/ttyUSB0
# /dev/ttyUSB1   ← could be another device

# Identify which is the LiDAR
udevadm info -a -n /dev/ttyUSB0 | grep idProduct
# Look for: idProduct=="ea60" (CP2102 chip used by RP-LiDAR)
```

Update the launch parameter:
```bash
ros2 launch sllidar_ros2 view_sllidar_a1_launch.py serial_port:=/dev/ttyUSB1
```

---

## Next Steps

→ Continue to [SLAM Toolbox Configuration](slam_toolbox.md)
