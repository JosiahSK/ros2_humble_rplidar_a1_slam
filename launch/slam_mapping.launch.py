#!/usr/bin/env python3
"""
slam_mapping.launch.py
======================
All-in-one launch file for RP-LiDAR A1 SLAM mapping with ROS 2 Humble.

This launch file starts:
  1. sllidar_ros2_node  — RP-LiDAR A1 driver (publishes /scan)
  2. static_transform_publisher — base_link → laser TF
  3. static_transform_publisher — odom → base_link TF
  4. slam_toolbox (online_async) — 2D SLAM mapping
  5. rviz2 — visualization (optional, set launch_rviz:=false to disable)

Usage:
  ros2 launch ros2_humble_rplidar_a1_slam slam_mapping.launch.py

Optional Arguments:
  serial_port:=/dev/ttyUSB0     USB port for RP-LiDAR (default: /dev/ttyUSB0)
  launch_rviz:=true             Open RViz2 (default: true)
  slam_params_file:=<path>      Custom SLAM Toolbox params YAML
  rviz_config_file:=<path>      Custom RViz2 config file
  use_sim_time:=false           Use simulation time (default: false)

Examples:
  # Standard mapping session
  ros2 launch ros2_humble_rplidar_a1_slam slam_mapping.launch.py

  # Map without opening RViz2 (for lower CPU usage)
  ros2 launch ros2_humble_rplidar_a1_slam slam_mapping.launch.py launch_rviz:=false

  # Use a different USB port
  ros2 launch ros2_humble_rplidar_a1_slam slam_mapping.launch.py serial_port:=/dev/ttyUSB1

  # Custom SLAM parameters
  ros2 launch ros2_humble_rplidar_a1_slam slam_mapping.launch.py \\
    slam_params_file:=/home/user/slam_ws/config/custom_slam.yaml
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    LogInfo,
    TimerAction,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    LaunchConfiguration,
    PathJoinSubstitution,
    PythonExpression,
)
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """Generate the launch description for RP-LiDAR A1 SLAM mapping."""

    # ─────────────────────────────────────────────────────────────────────────
    # Package Directories
    # ─────────────────────────────────────────────────────────────────────────
    slam_toolbox_dir = get_package_share_directory("slam_toolbox")
    this_package_dir = get_package_share_directory("ros2_humble_rplidar_a1_slam") \
        if os.path.exists(os.path.join(
            get_package_share_directory("slam_toolbox"), "..", "ros2_humble_rplidar_a1_slam"
        )) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Default file paths
    default_slam_params = os.path.join(
        slam_toolbox_dir, "config", "mapper_params_online_async.yaml"
    )
    default_rviz_config = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "rviz", "mapping.rviz"
    )

    # ─────────────────────────────────────────────────────────────────────────
    # Launch Arguments
    # ─────────────────────────────────────────────────────────────────────────
    declare_serial_port = DeclareLaunchArgument(
        name="serial_port",
        default_value="/dev/ttyUSB0",
        description="USB serial port for RP-LiDAR A1 (e.g., /dev/ttyUSB0)",
    )

    declare_serial_baudrate = DeclareLaunchArgument(
        name="serial_baudrate",
        default_value="115200",
        description="Baud rate for RP-LiDAR A1 serial communication",
    )

    declare_frame_id = DeclareLaunchArgument(
        name="frame_id",
        default_value="laser",
        description="TF frame ID for the LiDAR scan data",
    )

    declare_launch_rviz = DeclareLaunchArgument(
        name="launch_rviz",
        default_value="true",
        description="Launch RViz2 visualization (true/false)",
    )

    declare_slam_params_file = DeclareLaunchArgument(
        name="slam_params_file",
        default_value=default_slam_params,
        description="Full path to SLAM Toolbox parameters YAML file",
    )

    declare_rviz_config_file = DeclareLaunchArgument(
        name="rviz_config_file",
        default_value=default_rviz_config,
        description="Full path to RViz2 configuration file",
    )

    declare_use_sim_time = DeclareLaunchArgument(
        name="use_sim_time",
        default_value="false",
        description="Use simulation time from /clock topic",
    )

    # ─────────────────────────────────────────────────────────────────────────
    # Launch Configuration References
    # ─────────────────────────────────────────────────────────────────────────
    serial_port = LaunchConfiguration("serial_port")
    serial_baudrate = LaunchConfiguration("serial_baudrate")
    frame_id = LaunchConfiguration("frame_id")
    launch_rviz = LaunchConfiguration("launch_rviz")
    slam_params_file = LaunchConfiguration("slam_params_file")
    rviz_config_file = LaunchConfiguration("rviz_config_file")
    use_sim_time = LaunchConfiguration("use_sim_time")

    # ─────────────────────────────────────────────────────────────────────────
    # Node 1: RP-LiDAR A1 Driver
    # Publishes: /scan (sensor_msgs/LaserScan)
    # ─────────────────────────────────────────────────────────────────────────
    rplidar_node = Node(
        package="sllidar_ros2",
        executable="sllidar_ros2_node",
        name="sllidar_ros2_node",
        output="screen",
        parameters=[
            {
                "serial_port": serial_port,
                "serial_baudrate": serial_baudrate,
                "frame_id": frame_id,
                "inverted": False,
                "angle_compensate": True,
                "scan_mode": "Standard",
                "use_sim_time": use_sim_time,
            }
        ],
    )

    # ─────────────────────────────────────────────────────────────────────────
    # Node 2: Static TF Publisher — base_link → laser
    # This tells ROS that the LiDAR is at the center of the robot (no offset)
    # For a real robot, adjust x y z roll pitch yaw to match physical placement
    # ─────────────────────────────────────────────────────────────────────────
    static_tf_base_to_laser = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        name="static_tf_base_link_to_laser",
        output="screen",
        arguments=[
            # x     y     z     roll  pitch  yaw    parent       child
            "0",  "0",  "0",  "0",  "0",   "0",   "base_link", "laser"
        ],
        parameters=[{"use_sim_time": use_sim_time}],
    )

    # ─────────────────────────────────────────────────────────────────────────
    # Node 3: Static TF Publisher — odom → base_link
    # NOTE: For a real robot with encoders/IMU, this TF is published by your
    # robot's odometry node. This static publisher is for LiDAR-only setups
    # where the robot doesn't move (or for testing/demonstration).
    # ─────────────────────────────────────────────────────────────────────────
    static_tf_odom_to_base = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        name="static_tf_odom_to_base_link",
        output="screen",
        arguments=[
            "0",  "0",  "0",  "0",  "0",   "0",   "odom", "base_link"
        ],
        parameters=[{"use_sim_time": use_sim_time}],
    )

    # ─────────────────────────────────────────────────────────────────────────
    # Node 4: SLAM Toolbox — Online Async Mode
    # Subscribes: /scan, /tf
    # Publishes: /map, /map_metadata, /pose
    # ─────────────────────────────────────────────────────────────────────────
    slam_toolbox_node = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(slam_toolbox_dir, "launch", "online_async_launch.py")
        ),
        launch_arguments={
            "slam_params_file": slam_params_file,
            "use_sim_time": use_sim_time,
        }.items(),
    )

    # ─────────────────────────────────────────────────────────────────────────
    # Node 5: RViz2 — 3D Visualization (conditional)
    # Delayed 2 seconds to allow other nodes to initialize first
    # ─────────────────────────────────────────────────────────────────────────
    rviz2_node = TimerAction(
        period=2.0,
        actions=[
            Node(
                package="rviz2",
                executable="rviz2",
                name="rviz2",
                output="screen",
                arguments=["-d", rviz_config_file],
                parameters=[{"use_sim_time": use_sim_time}],
                condition=IfCondition(launch_rviz),
            )
        ],
    )

    # ─────────────────────────────────────────────────────────────────────────
    # Startup Logs
    # ─────────────────────────────────────────────────────────────────────────
    log_start = LogInfo(
        msg=[
            "\n",
            "=" * 60, "\n",
            " RP-LiDAR A1 SLAM Mapping — ROS 2 Humble\n",
            "=" * 60, "\n",
            "  LiDAR Port  : ", serial_port, "\n",
            "  Baud Rate   : ", serial_baudrate, "\n",
            "  Frame ID    : ", frame_id, "\n",
            "  RViz2       : ", launch_rviz, "\n",
            "  Sim Time    : ", use_sim_time, "\n",
            "=" * 60, "\n",
            "\n",
            "Starting nodes in order:\n",
            "  1. sllidar_ros2_node   → /scan\n",
            "  2. static_tf (base_link → laser)\n",
            "  3. static_tf (odom → base_link)\n",
            "  4. slam_toolbox        → /map\n",
            "  5. rviz2 (in 2s)       → visualization\n",
            "\n",
            "To save the map when done:\n",
            "  ros2 run nav2_map_server map_saver_cli -f my_map\n",
            "=" * 60,
        ]
    )

    # ─────────────────────────────────────────────────────────────────────────
    # Assemble Launch Description
    # ─────────────────────────────────────────────────────────────────────────
    return LaunchDescription(
        [
            # Declare arguments
            declare_serial_port,
            declare_serial_baudrate,
            declare_frame_id,
            declare_launch_rviz,
            declare_slam_params_file,
            declare_rviz_config_file,
            declare_use_sim_time,
            # Log startup info
            log_start,
            # Launch nodes
            rplidar_node,
            static_tf_base_to_laser,
            static_tf_odom_to_base,
            slam_toolbox_node,
            rviz2_node,
        ]
    )
