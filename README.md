# ROS 2 Voice-Controlled Robotic Arm

A complete 4-DOF robotic arm controlled by voice commands through Amazon Alexa, built with ROS 2 Jazzy, MoveIt 2, ros2_control, and an Arduino Mega.

![Robot Setup](media/robot_full_setup.jpg)

![Robot Side View](media/robot_side_view.jpg)

## What This Project Does

Say "Alexa, open activate robot" followed by "pick the pen" — and a physical robotic arm moves to a pick position. The voice command travels from Alexa's cloud through an ngrok tunnel to a Flask server, which sends a ROS 2 action goal to a task server. MoveIt 2 plans the trajectory, ros2_control executes it through a custom hardware interface that communicates over serial with an Arduino Mega, which drives four SG90 servo motors.

The entire pipeline — from voice to physical movement — runs on a single machine using WSL 2 (Ubuntu 24.04) with USB passthrough to the Arduino.


## System Architecture

```
Voice Command (Alexa Simulator)
        │
        ▼
   Amazon Alexa Cloud
        │
        ▼
   ngrok tunnel (HTTPS → localhost:5000)
        │
        ▼
   Flask Server (alexa_interface.py)
        │
        ▼
   ROS 2 Action Client → /task_server
        │
        ▼
   Task Server (C++) → MoveIt 2 Planning
        │
        ▼
   ros2_control (JointTrajectoryController)
        │
        ▼
   ArduinobotInterface (Custom Hardware Interface)
        │
        ▼
   Serial (115200 baud) → /dev/ttyACM0
        │
        ▼
   Arduino Mega 2560 (robot_control.ino)
        │
        ▼
   4x SG90 Servo Motors (Base, Shoulder, Elbow, Gripper)
```
![RViz Simulation](media/rviz_demo.gif)
## Tech Stack

| Layer | Technology |
|-------|-----------|
| Voice Control | Amazon Alexa Skills Kit, Flask, flask-ask-sdk |
| Middleware | ROS 2 Jazzy Jalisco (Ubuntu 24.04) |
| Motion Planning | MoveIt 2, OMPL |
| Robot Control | ros2_control, JointTrajectoryController |
| Hardware Interface | Custom C++ SystemInterface plugin (LibSerial) |
| Firmware | Arduino (C++), Servo.h library |
| Hardware | Arduino Mega 2560, 4x SG90 micro servos |
| Dev Environment | WSL 2 (ARM64), usbipd-win for USB passthrough |

## ROS 2 Packages

| Package | Purpose |
|---------|---------|
| `arduinobot_description` | URDF/Xacro robot model with ros2_control tags |
| `arduinobot_controller` | ros2_control hardware interface plugin, controller configs, slider control |
| `arduinobot_moveit` | MoveIt 2 configuration (SRDF, kinematics, planning pipeline) |
| `arduinobot_remote` | Task server (C++ action server) and Alexa Flask interface |
| `arduinobot_firmware` | Arduino sketches and serial communication nodes (C++ and Python) |
| `arduinobot_bringup` | Launch files for real robot and simulation |
| `arduinobot_msgs` | Custom action message (ArduinobotTask) |
| `arduinobot_utils` | Angle conversion utilities (radians ↔ degrees) |
| `arduinobot_cpp_examples` | ROS 2 concept examples (pub/sub, services, actions, lifecycle nodes) |
| `arduinobot_py_examples` | Python versions of the above examples |

## Hardware Setup

### Wiring

| Servo | Arduino Pin | Wire Colors |
|-------|------------|-------------|
| Base | Pin 8 | Yellow (signal), Red (power), Brown (ground) |
| Shoulder | Pin 9 | Yellow (signal), Red (power), Brown (ground) |
| Elbow | Pin 10 | Yellow (signal), Red (power), Brown (ground) |
| Gripper | Pin 11 | Yellow (signal), Red (power), Brown (ground) |

**Power:** External 6V battery pack (4x AA) connected directly to servo power rails. Arduino powered via USB for serial communication. Do not power 4 servos from USB alone — they will brownout.

### Serial Protocol

The hardware interface sends angle commands in the format:
```
b090,s045,e120,g000,
```
Where `b` = base, `s` = shoulder, `e` = elbow, `g` = gripper, followed by a 3-digit angle in degrees.

## Prerequisites

- Ubuntu 24.04 (native or WSL 2)
- ROS 2 Jazzy Jalisco
- MoveIt 2
- Arduino IDE
- Python 3.12
- LibSerial (`sudo apt install libserial-dev`)

### WSL-Specific Requirements

- [usbipd-win](https://github.com/dorssel/usbipd-win) for USB passthrough
- Arduino appears as `/dev/ttyACM0` (genuine Mega with ATmega16U2)

## Build

```bash
cd ~/arduinobot_ws
colcon build
source install/setup.bash
```

## Usage

### Flash the Arduino

1. Upload `arduinobot_firmware/firmware/robot_control/robot_control.ino` to the Arduino Mega
2. Set board to "Arduino Mega or Mega 2560" and correct COM port

### Launch the Real Robot

```bash
# Terminal 1: Launch everything
ros2 launch arduinobot_bringup real_robot.launch.py

# Terminal 2: Send movement commands
ros2 action send_goal /task_server arduinobot_msgs/action/ArduinobotTask "task_number: 0"  # Home
ros2 action send_goal /task_server arduinobot_msgs/action/ArduinobotTask "task_number: 1"  # Pick
ros2 action send_goal /task_server arduinobot_msgs/action/ArduinobotTask "task_number: 2"  # Sleep
```

### Launch with Alexa Voice Control

```bash
# Terminal 1: Launch robot
ros2 launch arduinobot_bringup real_robot.launch.py

# Terminal 2: Start ngrok tunnel
ngrok http 5000
# Copy the HTTPS URL → paste into Alexa Developer Console → Endpoint

# In Alexa Simulator: "open activate robot" → "pick the pen"
```

### Launch in Simulation (MoveIt Demo Mode)

```bash
ros2 launch arduinobot_moveit demo.launch.py
```

## Built By

**Isaac Glenu** — Systems Design Engineering, University of Waterloo (Biomedical Engineering Option)

- [LinkedIn](https://www.linkedin.com/in/isaac-glenu7/)
- [GitHub](https://github.com/isaaac-afk)

## Acknowledgments

Based on the [Robotics and ROS 2 - Learn by Doing! Manipulators](https://www.udemy.com/course/robotics-and-ros-2-learn-by-doing-manipulators/) course by Antonio Brandi, with significant adaptations for ARM64/WSL 2 environment and genuine Arduino Mega 2560 hardware.
