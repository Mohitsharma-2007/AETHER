"""AETHER Learning System — Curriculum definitions and lesson content."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
import structlog

logger = structlog.get_logger()


class Track(Enum):
    ROS2 = "ros2"
    EMBEDDED = "embedded"
    COPPELIASIM = "coppeliasim"
    EYRC = "eyrc"
    AI_ROBOTICS = "ai_robotics"


@dataclass
class Exercise:
    code: str
    language: str  # "python", "cpp", "bash"
    expected_output_contains: list[str] = field(default_factory=list)
    hints: list[str] = field(default_factory=list)
    timeout_seconds: int = 30


@dataclass
class Lesson:
    id: str
    title: str
    track: Track
    order: int
    duration_minutes: int
    content: str  # Markdown content
    exercise: Optional[Exercise] = None
    prerequisites: list[str] = field(default_factory=list)


# ═══════════════════════════════════════════════════════════
# TRACK A: ROS2 Fundamentals (10 lessons, ~6 hours)
# ═══════════════════════════════════════════════════════════

ROS2_LESSONS = [
    Lesson(
        id="ros2_01",
        title="What is ROS2?",
        track=Track.ROS2,
        order=1,
        duration_minutes=30,
        content="""# Lesson 1: What is ROS2 and Why Does It Exist?

## The Problem ROS2 Solves
Building a robot means writing code for: sensors, motors, navigation, vision,
communication between all of these, plus handling errors, timing, and hardware
differences. Without a framework, you'd rewrite this for every robot.

ROS2 (Robot Operating System 2) is the standard middleware that solves this.
Think of it as the "Linux for robots."

## Key Concepts

| Term | What it is | Analogy |
|------|-----------|---------|
| **Node** | A program that does one thing | App on your phone |
| **Topic** | A data stream (one-way) | Radio broadcast |
| **Message** | Data sent on a topic | The radio signal |
| **Service** | Request → Response | Phone call |
| **Action** | Long-running task with feedback | Pizza delivery tracker |
| **Package** | Collection of related nodes | App bundle |

## Your First ROS2 Commands

```bash
# Check ROS2 is installed
ros2 --version

# List all running nodes
ros2 node list

# List all active topics
ros2 topic list

# See what data a topic is publishing
ros2 topic echo /scan

# Get info about a topic
ros2 topic info /scan

# Run a node
ros2 run turtlesim turtlesim_node
```

## Exercise
Type in AETHER: "start turtlesim and list all topics"
""",
        exercise=Exercise(
            code='import subprocess\nresult = subprocess.run(["ros2", "topic", "list"], capture_output=True, text=True, timeout=5)\nprint(result.stdout)\nprint("TOPICS_LISTED" if result.stdout.strip() else "NO_ROS2")',
            language="python",
            expected_output_contains=["TOPICS_LISTED"],
            hints=["Make sure ROS2 is sourced: source /opt/ros/humble/setup.bash"],
        ),
    ),
    Lesson(
        id="ros2_02",
        title="Publishers and Subscribers",
        track=Track.ROS2,
        order=2,
        duration_minutes=45,
        content="""# Lesson 2: Publishers and Subscribers

## Publisher — Sending Data
A publisher creates a topic and sends data on it. Any number of subscribers can listen.

```python
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class SpeedPublisher(Node):
    def __init__(self):
        super().__init__('speed_publisher')
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.timer = self.create_timer(0.1, self.publish_speed)

    def publish_speed(self):
        msg = Twist()
        msg.linear.x = 0.5   # Forward at 0.5 m/s
        msg.angular.z = 0.3  # Rotate left at 0.3 rad/s
        self.publisher.publish(msg)
```

## Subscriber — Receiving Data
A subscriber registers a callback that fires on each new message.

```python
from sensor_msgs.msg import LaserScan

class LidarSubscriber(Node):
    def __init__(self):
        super().__init__('lidar_subscriber')
        self.subscription = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10)

    def scan_callback(self, msg):
        front_dist = msg.ranges[len(msg.ranges) // 2]
        min_dist = min(r for r in msg.ranges if r > 0.01)
        self.get_logger().info(f'Front: {front_dist:.2f}m | Closest: {min_dist:.2f}m')
```

## Key Points
- Publishers and subscribers are decoupled — they don't need to know about each other
- Topics use message types (Twist, LaserScan, Image, etc.)
- Queue size (10) determines how many messages to buffer
""",
        prerequisites=["ros2_01"],
    ),
    Lesson(
        id="ros2_03",
        title="Services and Parameters",
        track=Track.ROS2,
        order=3,
        duration_minutes=40,
        content="""# Lesson 3: Services and Parameters

## Services: Request → Response
Unlike topics (fire-and-forget), services wait for a response.

```python
from example_interfaces.srv import AddTwoInts

class AddService(Node):
    def __init__(self):
        super().__init__('add_service')
        self.srv = self.create_service(AddTwoInts, 'add_two_ints', self.add_callback)

    def add_callback(self, request, response):
        response.sum = request.a + request.b
        return response
```

## Parameters: Runtime Configuration
Parameters let you configure nodes without recompiling.

```python
class ConfigurableNode(Node):
    def __init__(self):
        super().__init__('configurable')
        self.declare_parameter('max_speed', 1.0)
        self.declare_parameter('robot_name', 'turtlebot3')

    def get_max_speed(self):
        return self.get_parameter('max_speed').value
```

Set from command line: `ros2 param set /configurable max_speed 2.0`
""",
        prerequisites=["ros2_02"],
    ),
    Lesson(
        id="ros2_04",
        title="Actions (Long-Running Tasks)",
        track=Track.ROS2,
        order=4,
        duration_minutes=45,
        content="""# Lesson 4: Actions — Long-Running Tasks with Feedback

Actions are for tasks that take time and report progress.
Navigation is the classic example: "go to (3, 2)" takes seconds/minutes.

## Action Client
```python
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose

class Nav2Client(Node):
    def __init__(self):
        super().__init__('nav2_client')
        self._client = ActionClient(self, NavigateToPose, 'navigate_to_pose')

    async def navigate_to(self, x, y, yaw=0.0):
        self._client.wait_for_server()
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = 'map'
        goal.pose.pose.position.x = x
        goal.pose.pose.position.y = y
        # Send goal with feedback callback
        future = self._client.send_goal_async(goal, feedback_callback=self._feedback)
```

## Key Difference from Services
- Services: instant response (< 1 second)
- Actions: long-running, can be cancelled, provides progress feedback
""",
        prerequisites=["ros2_03"],
    ),
    Lesson(
        id="ros2_05",
        title="Launch Files",
        track=Track.ROS2,
        order=5,
        duration_minutes=40,
        content="""# Lesson 5: Launch Files

Launch files start multiple nodes at once with configuration.

```python
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('use_sim', default_value='true'),

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'use_sim_time': LaunchConfiguration('use_sim')}],
        ),

        Node(
            package='slam_toolbox',
            executable='async_slam_toolbox_node',
        ),

        TimerAction(period=3.0, actions=[
            Node(package='aether_core', executable='aether_ros_bridge'),
        ]),
    ])
```

Run: `ros2 launch my_package my_launch.launch.py use_sim:=true`
""",
        prerequisites=["ros2_04"],
    ),
    Lesson(id="ros2_06", title="TF2 Transforms", track=Track.ROS2, order=6, duration_minutes=45,
           content="# Lesson 6: TF2 Coordinate Transforms\n\nTF2 tracks where every part of the robot is relative to every other part.\n\n## Why?\nYour LiDAR is 20cm above the base. Your camera is tilted 15 degrees.\nTF2 handles all the math so you can transform sensor data between frames.\n\n## Key Frames\n- `map` → global fixed frame\n- `odom` → odometry frame (accumulates drift)\n- `base_link` → robot center\n- `laser_link` → LiDAR position\n- `camera_link` → camera position\n\n```python\nimport tf2_ros\nbuffer = tf2_ros.Buffer()\nlistener = tf2_ros.TransformListener(buffer, self)\n\ntry:\n    transform = buffer.lookup_transform('map', 'base_link', rclpy.time.Time())\n    x = transform.transform.translation.x\n    y = transform.transform.translation.y\nexcept tf2_ros.LookupException:\n    pass\n```",
           prerequisites=["ros2_05"]),
    Lesson(id="ros2_07", title="SLAM — Simultaneous Localization and Mapping", track=Track.ROS2, order=7, duration_minutes=50,
           content="# Lesson 7: SLAM\n\nSLAM lets a robot build a map while figuring out where it is in that map.\n\n## How it Works\n1. Robot moves and scans with LiDAR\n2. SLAM matches scan patterns to build occupancy grid\n3. Loop closure: recognizing a previously visited area corrects drift\n\n## Using SLAM Toolbox\n```bash\nros2 launch slam_toolbox online_async_launch.py\n```\n\n## Save/Load Maps\n```bash\nros2 run nav2_map_server map_saver_cli -f my_map\nros2 run nav2_map_server map_server --ros-args -p yaml_filename:=my_map.yaml\n```",
           prerequisites=["ros2_06"]),
    Lesson(id="ros2_08", title="Nav2 Navigation Stack", track=Track.ROS2, order=8, duration_minutes=50,
           content="# Lesson 8: Nav2 Navigation\n\nNav2 is the complete navigation stack: path planning + obstacle avoidance + recovery.\n\n## Components\n- **Planner**: Finds global path (A*, Dijkstra, Theta*)\n- **Controller**: Follows the path locally (DWB, MPPI, RPP)\n- **Costmap**: Grid of obstacle costs (from LiDAR/camera)\n- **Recovery**: What to do when stuck (spin, back up, clear)\n\n## Send a Goal\n```python\nfrom nav2_msgs.action import NavigateToPose\ngoal.pose.pose.position.x = 3.0\ngoal.pose.pose.position.y = 2.5\n```\n\n## Monitor Progress\n```python\ndef feedback_callback(msg):\n    print(f'Distance remaining: {msg.feedback.distance_remaining:.2f}m')\n```",
           prerequisites=["ros2_07"]),
    Lesson(id="ros2_09", title="Custom Messages and Interfaces", track=Track.ROS2, order=9, duration_minutes=40,
           content="# Lesson 9: Custom Messages\n\nCreate your own message types when standard ones don't fit.\n\n## Define: msg/RobotStatus.msg\n```\nstring robot_name\nfloat64 battery_voltage\nfloat64[] wheel_velocities\nbool emergency_stop\nbuiltin_interfaces/Time last_update\n```\n\n## Build\n```cmake\nfind_package(rosidl_default_generators REQUIRED)\nrosidl_generate_interfaces(${PROJECT_NAME}\n  \"msg/RobotStatus.msg\"\n)\n```\n\n## Use\n```python\nfrom my_pkg.msg import RobotStatus\nmsg = RobotStatus()\nmsg.robot_name = 'turtlebot3'\nmsg.battery_voltage = 11.8\n```",
           prerequisites=["ros2_08"]),
    Lesson(id="ros2_10", title="Building a Complete ROS2 Package", track=Track.ROS2, order=10, duration_minutes=60,
           content="# Lesson 10: Building a Complete Package\n\nPut it all together: create a ROS2 package from scratch.\n\n## Create Package\n```bash\nros2 pkg create --build-type ament_python my_robot \\\n  --dependencies rclpy geometry_msgs sensor_msgs nav2_msgs\n```\n\n## Structure\n```\nmy_robot/\n├── my_robot/\n│   ├── __init__.py\n│   ├── drive_node.py\n│   ├── sensor_node.py\n│   └── navigation_node.py\n├── launch/\n│   └── bringup.launch.py\n├── config/\n│   └── params.yaml\n├── setup.py\n└── package.xml\n```\n\n## Build & Run\n```bash\ncolcon build --packages-select my_robot\nsource install/setup.bash\nros2 launch my_robot bringup.launch.py\n```",
           prerequisites=["ros2_09"]),
]

# ═══════════════════════════════════════════════════════════
# TRACK B: Embedded Systems (8 lessons, ~4 hours)
# ═══════════════════════════════════════════════════════════

EMBEDDED_LESSONS = [
    Lesson(id="emb_01", title="Digital I/O — Blinking LEDs to Motor Control", track=Track.EMBEDDED, order=1, duration_minutes=30,
           content="# Lesson 1: Digital I/O\n\n## pinMode, digitalWrite, digitalRead\n```cpp\npinMode(LED_PIN, OUTPUT);\npinMode(BUTTON_PIN, INPUT_PULLUP);\n\ndigitalWrite(LED_PIN, HIGH);  // LED on\nint pressed = digitalRead(BUTTON_PIN);  // 0 = pressed (pullup)\n```\n\n## Motor Control with H-Bridge (L298N)\n```cpp\n#define ENA 6   // PWM speed\n#define IN1 7   // Direction\n#define IN2 8   // Direction\n\nvoid driveMotor(int speed) {  // -255 to 255\n    if (speed >= 0) {\n        digitalWrite(IN1, HIGH);\n        digitalWrite(IN2, LOW);\n    } else {\n        digitalWrite(IN1, LOW);\n        digitalWrite(IN2, HIGH);\n    }\n    analogWrite(ENA, abs(speed));\n}\n```"),
    Lesson(id="emb_02", title="Analog Sensors — Ultrasonic, IR, Voltage", track=Track.EMBEDDED, order=2, duration_minutes=30,
           content="# Lesson 2: Analog Sensors\n\n## Ultrasonic Distance (HC-SR04)\n```cpp\nfloat readDistance() {\n    digitalWrite(TRIG, LOW); delayMicroseconds(2);\n    digitalWrite(TRIG, HIGH); delayMicroseconds(10);\n    digitalWrite(TRIG, LOW);\n    float duration = pulseIn(ECHO, HIGH, 30000);\n    return duration * 0.0343 / 2.0;  // cm\n}\n```\n\n## Battery Voltage (with divider)\n```cpp\nfloat readBattery() {\n    int raw = analogRead(A0);  // 0-1023\n    float voltage = raw * (5.0 / 1023.0);\n    return voltage * 3.0;  // 3:1 divider ratio\n}\n```"),
    Lesson(id="emb_03", title="Serial Communication Protocol", track=Track.EMBEDDED, order=3, duration_minutes=45,
           content="# Lesson 3: Serial Protocol (AETHER ↔ Arduino)\n\nAETHER sends JSON commands, Arduino replies with JSON telemetry.\n\n## Command Format (AETHER → Arduino)\n```json\n{\"cmd\":\"drive\",\"left\":150,\"right\":150}\n{\"cmd\":\"stop\"}\n{\"cmd\":\"read_sensors\"}\n```\n\n## Telemetry Format (Arduino → AETHER)\n```json\n{\"type\":\"sensors\",\"dist\":24.5,\"temp\":22.1,\"bat\":7.4}\n{\"type\":\"status\",\"state\":\"driving\",\"speed\":150}\n```\n\n## ArduinoJson Parsing\n```cpp\n#include <ArduinoJson.h>\nStaticJsonDocument<128> doc;\nDeserializationError err = deserializeJson(doc, json);\nconst char* cmd = doc[\"cmd\"];\n```"),
    Lesson(id="emb_04", title="ESP32 WiFi + WebSocket", track=Track.EMBEDDED, order=4, duration_minutes=45,
           content="# Lesson 4: ESP32 WiFi\n\nESP32 can connect to WiFi and serve a WebSocket for real-time control.\n\n```cpp\n#include <WiFi.h>\n#include <WebSocketsServer.h>\n\nWebSocketsServer ws(81);\n\nvoid setup() {\n    WiFi.begin(ssid, password);\n    while (WiFi.status() != WL_CONNECTED) delay(500);\n    ws.begin();\n    ws.onEvent(onWebSocketEvent);\n}\n\nvoid onWebSocketEvent(uint8_t num, WStype_t type, uint8_t* payload, size_t length) {\n    if (type == WStype_TEXT) {\n        // Parse JSON command from AETHER\n        StaticJsonDocument<128> doc;\n        deserializeJson(doc, payload, length);\n    }\n}\n```"),
    Lesson(id="emb_05", title="Interrupts and Timers", track=Track.EMBEDDED, order=5, duration_minutes=40,
           content="# Lesson 5: Interrupts\n\nInterrupts let the MCU react instantly to events without polling.\n\n## Encoder Reading with Interrupts\n```cpp\nvolatile long encoderCount = 0;\n\nvoid setup() {\n    attachInterrupt(digitalPinToInterrupt(2), encoderISR, RISING);\n}\n\nvoid encoderISR() {\n    encoderCount++;\n}\n\nfloat getRPM(unsigned long interval_ms) {\n    long count = encoderCount;\n    encoderCount = 0;\n    return (count / TICKS_PER_REV) * (60000.0 / interval_ms);\n}\n```"),
    Lesson(id="emb_06", title="I2C and SPI Communication", track=Track.EMBEDDED, order=6, duration_minutes=40,
           content="# Lesson 6: I2C and SPI\n\n## I2C (Two-Wire) — for sensors\n```cpp\n#include <Wire.h>\n\nvoid readIMU() {\n    Wire.beginTransmission(0x68);  // MPU6050 address\n    Wire.write(0x3B);              // ACCEL_XOUT_H register\n    Wire.endTransmission(false);\n    Wire.requestFrom(0x68, 6);\n    int16_t ax = Wire.read() << 8 | Wire.read();\n    int16_t ay = Wire.read() << 8 | Wire.read();\n    int16_t az = Wire.read() << 8 | Wire.read();\n}\n```\n\n## SPI — for displays and high-speed\n```cpp\n#include <SPI.h>\nSPI.begin();\nSPI.transfer(data);\n```"),
    Lesson(id="emb_07", title="PID Controller", track=Track.EMBEDDED, order=7, duration_minutes=50,
           content="# Lesson 7: PID Controller\n\n## P-I-D Explained\n- **P** (Proportional): Reacts to current error → fast response\n- **I** (Integral): Reacts to accumulated error → eliminates steady-state error\n- **D** (Derivative): Reacts to rate of change → reduces overshoot\n\n```cpp\nfloat pid_compute(float setpoint, float measured, float dt) {\n    float error = setpoint - measured;\n    integral += error * dt;\n    integral = constrain(integral, -MAX_I, MAX_I);  // anti-windup\n    float derivative = (error - prev_error) / dt;\n    prev_error = error;\n    return Kp * error + Ki * integral + Kd * derivative;\n}\n```\n\n## Tuning Method (Ziegler-Nichols)\n1. Set Ki=0, Kd=0\n2. Increase Kp until system oscillates at constant amplitude\n3. Record Ku (that Kp) and Tu (oscillation period)\n4. Kp = 0.6*Ku, Ki = 2*Kp/Tu, Kd = Kp*Tu/8",
           exercise=Exercise(
               code="""
class PID:
    def __init__(self, kp, ki, kd):
        self.kp, self.ki, self.kd = kp, ki, kd
        self._integral = 0.0
        self._prev_error = 0.0
    def compute(self, setpoint, measured, dt):
        error = setpoint - measured
        self._integral += error * dt
        d = (error - self._prev_error) / dt if dt > 0 else 0
        self._prev_error = error
        return self.kp * error + self.ki * self._integral + self.kd * d

pid = PID(0.5, 0.1, 0.05)
rpm = 0.0
for i in range(500):
    pwm = pid.compute(200.0, rpm, 0.01)
    rpm += (pwm * 1.2 - rpm) * 0.01 / 0.3
print(f"Final RPM: {rpm:.1f}")
print("PID_OK" if abs(rpm - 200.0) < 5.0 else "PID_FAIL")
""",
               language="python",
               expected_output_contains=["PID_OK"],
               hints=["The PID should converge to the target RPM of 200"],
           )),
    Lesson(id="emb_08", title="STM32 HAL Basics", track=Track.EMBEDDED, order=8, duration_minutes=45,
           content="# Lesson 8: STM32 with HAL\n\n## Why STM32?\n- More powerful than Arduino (up to 480MHz)\n- Hardware timers, DMA, FPU\n- Used in production robotics\n\n## HAL GPIO\n```c\nHAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_SET);   // LED on\nHAL_GPIO_WritePin(GPIOA, GPIO_PIN_5, GPIO_PIN_RESET); // LED off\n```\n\n## HAL PWM\n```c\nHAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_1);\n__HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_1, 500);  // duty cycle\n```\n\n## HAL UART\n```c\nchar msg[] = \"Hello from STM32\\r\\n\";\nHAL_UART_Transmit(&huart2, (uint8_t*)msg, strlen(msg), 100);\n```"),
]

# ═══════════════════════════════════════════════════════════
# TRACK C: CoppeliaSim Mastery (5 lessons, ~3 hours)
# ═══════════════════════════════════════════════════════════

COPPELIASIM_LESSONS = [
    Lesson(id="csim_01", title="CoppeliaSim Interface Tour", track=Track.COPPELIASIM, order=1, duration_minutes=30,
           content="# Lesson 1: CoppeliaSim Interface\n\n## Layout\n- **Scene Hierarchy** (left): Tree of all objects\n- **3D Viewport** (center): Main simulation view\n- **Properties** (bottom): Selected object properties\n- **Script Editor**: Lua scripts per object\n\n## Key Shortcuts\n- Alt+Click → Rotate view\n- Scroll → Zoom\n- Shift+Click → Select object\n- F5 → Start simulation\n- F6 → Pause\n- F7 → Stop\n\n## AETHER ZMQ API Equivalents\n```python\nsim.startSimulation()     # F5\nsim.pauseSimulation()     # F6\nsim.stopSimulation()      # F7\nsim.getObject('/Robot')   # Shift+Click\nsim.loadScene(path)       # File → Open\n```"),
    Lesson(id="csim_02", title="Objects and Scenes", track=Track.COPPELIASIM, order=2, duration_minutes=35,
           content="# Lesson 2: Objects and Scenes\n\n## Object Types\n- **Shapes**: Boxes, spheres, cylinders (static or dynamic)\n- **Joints**: Revolute (rotation), prismatic (linear)\n- **Sensors**: Proximity, vision, force\n- **Dummies**: Reference points\n\n## Creating Objects via API\n```python\n# Create a box\nh = sim.createPrimitive(0, [0.1, 0.1, 0.1])  # 0=box\nsim.setObjectPosition(h, -1, [1.0, 0.0, 0.05])\nsim.setShapeColor(h, None, 1, [1, 0, 0])  # red\n\n# Create a joint\njoint = sim.createJoint(sim.joint_revolute_subtype, sim.jointmode_dynamic, 0)\n```"),
    Lesson(id="csim_03", title="Sensors and Cameras", track=Track.COPPELIASIM, order=3, duration_minutes=40,
           content="# Lesson 3: Sensors\n\n## Proximity Sensor\n```python\nresult = sim.readProximitySensor(sensor_handle)\n# result[0] = detected (bool)\n# result[1] = distance\n# result[2] = detected point [x,y,z]\n```\n\n## Vision Sensor (Camera)\n```python\nimg, resolution = sim.getVisionSensorImg(camera_handle)\n# img = raw bytes (RGB)\n# resolution = [width, height]\n\n# Depth buffer\ndepth, res = sim.getVisionSensorDepthBuffer(camera_handle)\n```\n\n## Force Sensor\n```python\nstate, force, torque = sim.readForceSensor(force_handle)\n```"),
    Lesson(id="csim_04", title="Robot Control", track=Track.COPPELIASIM, order=4, duration_minutes=45,
           content="# Lesson 4: Robot Control\n\n## Differential Drive\n```python\n# Set wheel velocities\nsim.setJointTargetVelocity(left_motor, 2.0)   # rad/s\nsim.setJointTargetVelocity(right_motor, 2.0)\n\n# Forward: both same speed\n# Turn left: right > left\n# Turn right: left > right\n# Spin: opposite velocities\n```\n\n## Robot Arm (6-DOF)\n```python\n# Move joint to angle\nsim.setJointTargetPosition(joint1, 0.5)  # radians\n\n# Read current position\nangle = sim.getJointPosition(joint1)\n```\n\n## Get Robot Position\n```python\npos = sim.getObjectPosition(robot_handle, -1)  # [x, y, z]\nori = sim.getObjectOrientation(robot_handle, -1)  # [alpha, beta, gamma]\n```"),
    Lesson(id="csim_05", title="Advanced: URDF Import and Scripting", track=Track.COPPELIASIM, order=5, duration_minutes=40,
           content="# Lesson 5: Advanced Topics\n\n## Import URDF\n```python\nhandle = sim.importUrdf('robots/turtlebot3.urdf')\n```\n\n## Run Lua Script\n```python\nsim.executeScript('print(\"Hello from Lua\")')\n```\n\n## Threaded Script\nEvery object can have a child script that runs during simulation:\n```lua\nfunction sysCall_actuation()\n    local h = sim.getObject('/LeftMotor')\n    sim.setJointTargetVelocity(h, 2.0)\nend\n```\n\n## Export\n```python\nsim.exportMesh(handle, 'output.stl', 0, 1.0)\n```"),
]

# ═══════════════════════════════════════════════════════════
# TRACK D: EYRC Challenges (4 challenges)
# ═══════════════════════════════════════════════════════════

EYRC_LESSONS = [
    Lesson(id="eyrc_01", title="Challenge: Maze Navigation", track=Track.EYRC, order=1, duration_minutes=60,
           content="# EYRC Challenge 1: Maze Navigation\n\nNavigate a differential drive robot through a maze using LiDAR.\n\n## Setup\n- Robot: TurtleBot3 with 2D LiDAR\n- Scene: 3x3 grid maze\n- Goal: Reach the exit marker\n\n## Approach Options\n1. **Right-hand rule** (no AI): Always follow the right wall\n2. **Flood fill** (algorithmic): Map the maze, find shortest path\n3. **AI-driven** (AETHER): LLM decides each move based on sensor data\n\n## Scoring\n- Time to solve: lower is better\n- Collisions: each -10 points\n- Map coverage: higher is better",
           exercise=Exercise(
               code="""
# Maze solving with right-hand rule
def solve_maze(scan):
    THRESH = 0.3
    front, left, right = scan['front'], scan['left'], scan['right']
    if right > THRESH:
        return {'action': 'right', 'left_vel': 2.0, 'right_vel': 0.5}
    elif front > THRESH:
        return {'action': 'forward', 'left_vel': 2.0, 'right_vel': 2.0}
    elif left > THRESH:
        return {'action': 'left', 'left_vel': 0.5, 'right_vel': 2.0}
    else:
        return {'action': 'uturn', 'left_vel': -1.0, 'right_vel': 1.5}

# Test
result = solve_maze({'front': 0.1, 'left': 0.1, 'right': 0.5})
print(f"Action: {result['action']}")
print("MAZE_OK" if result['action'] == 'right' else "MAZE_FAIL")
""",
               language="python",
               expected_output_contains=["MAZE_OK"],
               hints=["Right-hand rule: if right is clear, turn right. Else if front is clear, go forward. Else turn left."],
           )),
    Lesson(id="eyrc_02", title="Challenge: Pick and Place", track=Track.EYRC, order=2, duration_minutes=60,
           content="# EYRC Challenge 2: Pick and Place\n\nUse a 6-DOF arm to pick objects and place them in target zones.\n\n## Setup\n- Robot: UR5 arm with gripper\n- Objects: colored cubes at known positions\n- Targets: colored zones on the table\n\n## Approach\n1. Use vision to identify cube positions and colors\n2. Plan arm trajectory to pick position\n3. Close gripper\n4. Move to place position\n5. Open gripper\n\n## IK (Inverse Kinematics)\nCoppeliaSim handles IK internally:\n```python\nsim.setObjectPosition(target_dummy, -1, [x, y, z])\nresult = sim.handleIkGroup(ik_group)\n```"),
    Lesson(id="eyrc_03", title="Challenge: Line Following", track=Track.EYRC, order=3, duration_minutes=45,
           content="# EYRC Challenge 3: Line Following\n\nFollow a line on the ground using a camera or line sensors.\n\n## Camera-Based\n```python\n# Get camera image\nimg, res = sim.getVisionSensorImg(camera)\n# Process: threshold, find centroid of white line\n# Steer based on centroid offset from center\n```\n\n## Sensor-Based\n```python\n# Array of IR sensors under the robot\nleft = sim.readProximitySensor(left_sensor)\ncenter = sim.readProximitySensor(center_sensor)\nright = sim.readProximitySensor(right_sensor)\n# PD controller for line centering\n```"),
    Lesson(id="eyrc_04", title="Challenge: Multi-Robot Warehouse", track=Track.EYRC, order=4, duration_minutes=60,
           content="# EYRC Challenge 4: Warehouse Fleet\n\nCoordinate multiple robots in a warehouse environment.\n\n## Setup\n- 3 differential drive robots\n- Warehouse with shelves and aisles\n- Tasks: pick items from shelves, deliver to packing zone\n\n## Multi-Robot Coordination\n1. **Task allocation**: Assign items to nearest available robot\n2. **Path planning**: A* on occupancy grid, avoid other robots\n3. **Conflict resolution**: Priority-based, right-of-way rules\n4. **Communication**: Robots share positions via shared topic\n\n## Key Challenge\nDeadlock prevention: two robots blocking each other's path.\nSolution: reservation-based system where robots reserve cells along their path."),
]

# ═══════════════════════════════════════════════════════════
# TRACK E: AI + Robotics (6 lessons, ~4 hours)
# ═══════════════════════════════════════════════════════════

AI_ROBOTICS_LESSONS = [
    Lesson(id="ai_01", title="LLMs for Robot Planning", track=Track.AI_ROBOTICS, order=1, duration_minutes=40,
           content="# Lesson 1: LLMs for Robot Planning\n\n## How AETHER's ORACLE Works\n1. User gives natural language task\n2. LLM decomposes into structured subtask graph\n3. Each subtask has: type, dependencies, hardware requirements\n\n## Prompt Engineering for Planning\n```python\nSYSTEM = '''You are a robotics planner. Given a task, decompose it into\nordered subtasks. Output JSON only.\n\nOutput format:\n{\"subtasks\": [{\"id\": 1, \"name\": \"init_sensors\", \"type\": \"ros_launch\",\n\"depends_on\": [], \"hardware\": [\"lidar\"]}]}'''\n```\n\n## Why LLMs Work for This\n- Natural language understanding\n- Broad knowledge of robotics concepts\n- Can reason about dependencies\n- Can estimate feasibility"),
    Lesson(id="ai_02", title="AI Code Generation for Robots", track=Track.AI_ROBOTICS, order=2, duration_minutes=45,
           content="# Lesson 2: AI Code Generation\n\n## How AETHER's HERALD Works\nHERALD generates complete, runnable code from task specifications.\n\n## Key Challenges\n1. **Correctness**: Generated code must compile and run\n2. **Safety**: No infinite loops, proper error handling\n3. **Hardware-awareness**: Pin assignments, baud rates, protocols\n\n## Self-Correction Loop\n```\nHERALD generates code → SENTINEL reviews\n  ↓ error found?\n  YES → SENTINEL explains error → HERALD regenerates\n  NO → Execute code\n```\n\nMax 5 retries. After that, escalate to user."),
    Lesson(id="ai_03", title="Computer Vision for Robots", track=Track.AI_ROBOTICS, order=3, duration_minutes=50,
           content="# Lesson 3: Computer Vision\n\n## Camera Pipeline\n```\nRaw Image → Preprocessing → Detection → Tracking → Decision\n```\n\n## OpenCV Basics\n```python\nimport cv2\nimg = cv2.imread('robot_view.jpg')\ngray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)\n_, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)\ncontours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)\n```\n\n## YOLO Object Detection\n```python\nfrom ultralytics import YOLO\nmodel = YOLO('yolov8n.pt')\nresults = model.predict('robot_view.jpg')\nfor box in results[0].boxes:\n    cls = results[0].names[int(box.cls)]\n    conf = box.conf.item()\n    print(f'{cls}: {conf:.2f}')\n```"),
    Lesson(id="ai_04", title="Sensor Fusion with AI", track=Track.AI_ROBOTICS, order=4, duration_minutes=40,
           content="# Lesson 4: Sensor Fusion\n\n## Why Fuse Sensors?\n- LiDAR: precise distance, no color\n- Camera: rich visual info, poor distance\n- IMU: orientation, acceleration, drifts over time\n- Encoders: wheel rotation, slips\n\n## Kalman Filter (Simplified)\n```python\n# State: [x, y, theta, v]\n# Predict: based on motion model\nx_pred = x + v * cos(theta) * dt\n# Update: correct with sensor measurement\nx_updated = x_pred + K * (z_measured - z_predicted)\n```\n\n## AETHER's Approach\nSENSOR agent uses LLM to interpret fused sensor data:\n- \"LiDAR shows 3 obstacles, camera shows a red cube, IMU indicates turning\"\n- LLM reasons about the combined picture"),
    Lesson(id="ai_05", title="Reinforcement Learning for Robots", track=Track.AI_ROBOTICS, order=5, duration_minutes=50,
           content="# Lesson 5: Reinforcement Learning\n\n## RL for Robot Control\n- Agent: robot\n- State: sensor readings\n- Action: motor commands\n- Reward: progress toward goal, penalties for collisions\n\n## PyBullet + Stable-Baselines3\n```python\nimport gymnasium as gym\nfrom stable_baselines3 import PPO\n\nenv = gym.make('CartPole-v1')  # or custom robot env\nmodel = PPO('MlpPolicy', env, verbose=1)\nmodel.learn(total_timesteps=10000)\n```\n\n## Sim-to-Real Transfer\n1. Train in simulation (fast, safe, cheap)\n2. Domain randomization (vary physics, textures)\n3. Transfer to real robot\n4. Fine-tune with real data"),
    Lesson(id="ai_06", title="Multi-Agent Systems", track=Track.AI_ROBOTICS, order=6, duration_minutes=40,
           content="# Lesson 6: Multi-Agent Systems\n\n## AETHER's Multi-Agent Architecture\n```\nORACLE (Plan) → HERALD (Code) → SENTINEL (Review)\n                                     ↓ error?\n                                 HERALD (Retry)\n```\n\n## Agent Communication\n- Structured messages (JSON)\n- State machine coordination (LangGraph)\n- Shared memory (ChromaDB)\n\n## Principles\n1. **Single Responsibility**: Each agent does one thing well\n2. **Retry with Context**: Errors include full context for fix\n3. **Escalation**: After N failures, ask the human\n4. **Memory**: Store successful patterns for reuse"),
]

# ═══════════════════════════════════════════════════════════
# CURRICULUM REGISTRY
# ═══════════════════════════════════════════════════════════

ALL_LESSONS = ROS2_LESSONS + EMBEDDED_LESSONS + COPPELIASIM_LESSONS + EYRC_LESSONS + AI_ROBOTICS_LESSONS

TRACKS = {
    Track.ROS2: {
        "name": "ROS2 Fundamentals",
        "lessons": len(ROS2_LESSONS),
        "duration_hours": 6,
        "description": "Master ROS2 from nodes to Nav2 navigation stack",
    },
    Track.EMBEDDED: {
        "name": "Embedded Systems",
        "lessons": len(EMBEDDED_LESSONS),
        "duration_hours": 4,
        "description": "Arduino → ESP32 → STM32 firmware development",
    },
    Track.COPPELIASIM: {
        "name": "CoppeliaSim Mastery",
        "lessons": len(COPPELIASIM_LESSONS),
        "duration_hours": 3,
        "description": "Full control of CoppeliaSim via ZMQ API",
    },
    Track.EYRC: {
        "name": "EYRC Prep",
        "lessons": len(EYRC_LESSONS),
        "duration_hours": 4,
        "description": "Practice challenges in competition format",
    },
    Track.AI_ROBOTICS: {
        "name": "AI + Robotics",
        "lessons": len(AI_ROBOTICS_LESSONS),
        "duration_hours": 4,
        "description": "LLMs, computer vision, RL, and multi-agent systems for robots",
    },
}


def get_track_lessons(track: Track) -> list[Lesson]:
    """Get all lessons for a track, ordered."""
    return sorted([l for l in ALL_LESSONS if l.track == track], key=lambda l: l.order)


def get_lesson(lesson_id: str) -> Optional[Lesson]:
    """Get a specific lesson by ID."""
    for lesson in ALL_LESSONS:
        if lesson.id == lesson_id:
            return lesson
    return None


def get_next_lesson(current_id: str) -> Optional[Lesson]:
    """Get the next lesson in the same track."""
    current = get_lesson(current_id)
    if not current:
        return None
    track_lessons = get_track_lessons(current.track)
    for i, lesson in enumerate(track_lessons):
        if lesson.id == current_id and i + 1 < len(track_lessons):
            return track_lessons[i + 1]
    return None
