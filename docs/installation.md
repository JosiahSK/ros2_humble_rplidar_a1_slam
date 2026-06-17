# 📦 Installation Guide

Complete step-by-step installation guide for setting up the ROS 2 Humble RP-LiDAR A1 SLAM stack on Ubuntu 22.04 LTS.

---

## Prerequisites

Before beginning, ensure you have:

- ✅ Ubuntu 22.04 LTS (Jammy Jellyfish) installed
- ✅ Administrative (sudo) privileges
- ✅ Internet connection
- ✅ RP-LiDAR A1 hardware (with USB cable)

---

## Step 1: Install ROS 2 Humble

If ROS 2 Humble is not yet installed, follow this condensed installation:

```bash
# Set locale
locale  # check for UTF-8
sudo apt update && sudo apt install locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8

# Add ROS 2 repository
sudo apt install software-properties-common
sudo add-apt-repository universe

# Add ROS 2 GPG key
sudo apt update && sudo apt install curl -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
  -o /usr/share/keyrings/ros-archive-keyring.gpg

# Add repository to sources
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
  http://packages.ros.org/ros2/ubuntu \
  $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | \
  sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

# Install ROS 2 Humble Desktop (includes RViz2, rqt, demos)
sudo apt update
sudo apt install ros-humble-desktop

# Install colcon build tool
sudo apt install python3-colcon-common-extensions
```

---

## Step 2: Install SLAM and Navigation Dependencies

```bash
sudo apt update

# Core SLAM algorithm
sudo apt install ros-humble-slam-toolbox -y

# TF2 transform tree tools
sudo apt install ros-humble-tf2-tools -y

# 3D visualization (included in ros-humble-desktop, but explicit install)
sudo apt install ros-humble-rviz2 -y

# Nav2 map saving/loading utilities
sudo apt install ros-humble-nav2-map-server -y

# Optional: Full Nav2 stack (for future navigation use)
sudo apt install ros-humble-nav2-bringup -y
```

---

## Step 3: Install System Dependencies

```bash
# Git (for cloning driver)
sudo apt install git -y

# Python3 pip (for additional tools)
sudo apt install python3-pip -y

# USB serial utilities
sudo apt install usbutils -y
```

---

## Step 4: Create Workspace

```bash
mkdir -p ~/slam_ws/src
cd ~/slam_ws/src
```

---

## Step 5: Clone Slamtec Driver

```bash
cd ~/slam_ws/src
git clone https://github.com/Slamtec/sllidar_ros2.git
```

---

## Step 6: Build

```bash
cd ~/slam_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install
```

---

## Step 7: Configure Environment

Add source commands to your shell profile:

```bash
# For bash users:
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
echo "source ~/slam_ws/install/setup.bash" >> ~/.bashrc
source ~/.bashrc

# For zsh users:
echo "source /opt/ros/humble/setup.bash" >> ~/.zshrc
echo "source ~/slam_ws/install/setup.bash" >> ~/.zshrc
source ~/.zshrc
```

---

## Verification

Run these commands to verify the installation:

```bash
# Check ROS 2 version
ros2 --version

# Check slam_toolbox is available
ros2 pkg prefix slam_toolbox

# Check sllidar driver is available
ros2 pkg prefix sllidar_ros2

# Check RViz2
rviz2 --help
```

**Expected:**
```
ros2, version 0.18.x
/opt/ros/humble
/home/user/slam_ws/install/sllidar_ros2
```

---

## Package Version Reference

| Package | Humble Version |
|---------|---------------|
| `slam-toolbox` | 2.6.x |
| `sllidar_ros2` | Latest (GitHub) |
| `nav2-map-server` | 1.1.x |
| `tf2-tools` | 0.25.x |
| `rviz2` | 11.2.x |

---

## Next Steps

→ Continue to [LiDAR Setup](lidar_setup.md)
