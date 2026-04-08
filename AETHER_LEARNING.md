# AETHER — Learning System
## Interactive ROS2 · Embedded Systems · CoppeliaSim · EYRC Prep

---

## 1. Curriculum Overview

```
╔══════════════════════════════════════════════════════╗
║           AETHER LEARNING CENTER                     ║
╠══════════════════════════════════════════════════════╣
║  Track A: ROS2 Fundamentals     10 lessons  ~6 hrs  ║
║  Track B: Embedded Systems       8 lessons  ~4 hrs  ║
║  Track C: CoppeliaSim Mastery    5 lessons  ~3 hrs  ║
║  Track D: EYRC Prep              4 challenges        ║
║  Track E: AI + Robotics          6 lessons  ~4 hrs  ║
╚══════════════════════════════════════════════════════╝
```

---

## 2. Track A — ROS2 Fundamentals (10 Lessons)

### Lesson 1: What is ROS2?

```markdown
# Lesson 1: What is ROS2 and Why Does It Exist?

## The Problem ROS2 Solves
Building a robot means writing code for: sensors, motors, navigation, vision,
communication between all of these, plus handling errors, timing, and hardware
differences. Without a framework, you'd rewrite this for every robot.

ROS2 (Robot Operating System 2) is the standard middleware that solves this.
Think of it as the "Linux for robots."

## Key Concepts (memorize these)

| Term | What it is | Analogy |
|------|-----------|---------|
| Node | A program that does one thing | App on your phone |
| Topic | A data stream (one-way) | Radio broadcast |
| Message | Data sent on a topic | The radio signal |
| Service | Request → Response | Phone call |
| Action | Long-running task with feedback | Pizza delivery tracker |
| Package | Collection of related nodes | App bundle |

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

# Get info about a topic (message type, publishers, subscribers)
ros2 topic info /scan

# List available packages
ros2 pkg list

# Run a node
ros2 run turtlesim turtlesim_node
```

## Exercise 1A — Try it in AETHER
Type in AETHER: "start turtlesim and list all topics"
AETHER will: Launch turtlesim, run topic list, explain each topic
```

---

### Lesson 2: Publishers and Subscribers

```python
# learn/ros2/ex02_publisher.py
# Exercise: Build a publisher that sends robot speed commands
# Run: ros2 run aether_learn speed_publisher

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class SpeedPublisher(Node):
    """
    Publishes velocity commands to /cmd_vel topic.
    TurtleBot3 listens to this topic for movement.
    
    ROS2 Concept: Publisher
    - Creates a topic if it doesn't exist
    - Any node can subscribe to it
    - Publishes at a fixed rate (10 Hz here)
    """

    def __init__(self):
        super().__init__('speed_publisher')
        
        # Create publisher: message type, topic name, queue size
        self.publisher = self.create_publisher(
            Twist,        # Message type (linear + angular velocity)
            '/cmd_vel',   # Topic name (TurtleBot3 listens here)
            10,           # Queue size (buffer 10 messages)
        )
        
        # Timer: call publish_speed() every 0.1 seconds (10 Hz)
        self.timer = self.create_timer(0.1, self.publish_speed)
        self.get_logger().info('SpeedPublisher ready! Publishing to /cmd_vel')

    def publish_speed(self):
        msg = Twist()
        
        # Linear velocity: forward/backward (m/s)
        msg.linear.x = 0.5   # Move forward at 0.5 m/s
        msg.linear.y = 0.0   # (diff drive can't strafe)
        msg.linear.z = 0.0   # (ground robot, no vertical)
        
        # Angular velocity: rotation (rad/s)
        msg.angular.x = 0.0
        msg.angular.y = 0.0
        msg.angular.z = 0.3  # Rotate left at 0.3 rad/s
        
        self.publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = SpeedPublisher()
    rclpy.spin(node)  # Keep running until Ctrl+C
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

```python
# learn/ros2/ex02_subscriber.py
# Exercise: Build a subscriber that reads LiDAR data

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan

class LidarSubscriber(Node):
    """
    Subscribes to /scan topic and prints obstacle distances.
    
    ROS2 Concept: Subscriber
    - Registers a callback function
    - Callback fires every time new data arrives
    - Never blocks the main thread
    """

    def __init__(self):
        super().__init__('lidar_subscriber')
        
        # Subscribe: message type, topic name, callback, queue size
        self.subscription = self.create_subscription(
            LaserScan,         # Message type
            '/scan',           # Topic from LiDAR
            self.scan_callback,# Called on every new message
            10,
        )
        self.get_logger().info('Listening to LiDAR on /scan...')

    def scan_callback(self, msg: LaserScan):
        # msg.ranges is a list of distances (meters) in a full circle
        ranges = [r for r in msg.ranges if not (r == float('inf') or r != r)]
        
        if not ranges:
            return
        
        front_idx = len(ranges) // 2
        front_dist = ranges[front_idx]
        min_dist   = min(ranges)
        
        self.get_logger().info(
            f'Front: {front_dist:.2f}m | '
            f'Closest obstacle: {min_dist:.2f}m | '
            f'Readings: {len(ranges)}'
        )
        
        # Warn if too close
        if min_dist < 0.3:
            self.get_logger().warning('⚠️ OBSTACLE CLOSER THAN 0.3m!')

def main(args=None):
    rclpy.init(args=args)
    node = LidarSubscriber()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
```

---

### Lesson 5: ROS2 Launch Files

```python
# learn/ros2/ex05_launch.py
# How to write a proper ROS2 launch file

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    """
    Launch file that starts:
    1. Robot state publisher (URDF → TF transforms)
    2. LiDAR driver
    3. SLAM Toolbox
    4. AETHER control node
    
    Run: ros2 launch aether_learn full_robot.launch.py
    """

    # Declare configurable arguments
    use_sim_arg = DeclareLaunchArgument(
        'use_sim',
        default_value='true',
        description='Use simulation (true) or real robot (false)'
    )
    robot_model_arg = DeclareLaunchArgument(
        'robot_model',
        default_value='turtlebot3_waffle',
        description='Robot model name'
    )

    # Node 1: Robot State Publisher (publishes TF from URDF)
    rsp_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{
            'robot_description': open('robots/turtlebot3.urdf').read(),
            'use_sim_time': LaunchConfiguration('use_sim'),
        }],
    )

    # Node 2: SLAM Toolbox
    slam_node = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        parameters=[{
            'use_sim_time': LaunchConfiguration('use_sim'),
            'solver_plugin': 'solver_plugins::CeresSolver',
        }],
    )

    # Node 3: AETHER Control Node (starts 3 seconds after SLAM)
    aether_node = TimerAction(
        period=3.0,
        actions=[Node(
            package='aether_core',
            executable='aether_ros_bridge',
            name='aether_bridge',
            parameters=[{'mode': 'autonomous'}],
        )]
    )

    return LaunchDescription([
        use_sim_arg,
        robot_model_arg,
        rsp_node,
        slam_node,
        aether_node,
    ])
```

---

### Lesson 8: Nav2 Navigation Stack

```python
# learn/ros2/ex08_nav2.py
# Using Nav2 from Python — send goals, monitor progress

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
import math

class Nav2Client(Node):
    """
    Send navigation goals to Nav2.
    Nav2 = Navigation 2 — the standard ROS2 navigation stack.
    It handles: path planning, obstacle avoidance, localization.
    
    AETHER's NAVIGATOR agent uses this internally.
    """

    def __init__(self):
        super().__init__('nav2_client')
        
        # Action client for navigation goals
        self._client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self.get_logger().info('Nav2 client ready')

    async def navigate_to(self, x: float, y: float, yaw: float = 0.0):
        """
        Send robot to position (x, y) with orientation yaw.
        yaw in radians (0 = facing +X axis)
        """
        # Wait for Nav2 to be ready
        self._client.wait_for_server()

        # Build the goal message
        goal = NavigateToPose.Goal()
        goal.pose = PoseStamped()
        goal.pose.header.frame_id = 'map'

        # Position
        goal.pose.pose.position.x = x
        goal.pose.pose.position.y = y
        goal.pose.pose.position.z = 0.0

        # Orientation as quaternion (from yaw angle)
        goal.pose.pose.orientation.z = math.sin(yaw / 2)
        goal.pose.pose.orientation.w = math.cos(yaw / 2)

        self.get_logger().info(f'Navigating to ({x:.2f}, {y:.2f}), yaw={math.degrees(yaw):.1f}°')

        # Send goal and monitor progress
        future = self._client.send_goal_async(
            goal,
            feedback_callback=self._feedback_cb
        )
        rclpy.spin_until_future_complete(self, future)

        result_handle = future.result()
        result_future = result_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)

        status = result_future.result().status
        if status == 4:  # SUCCEEDED
            self.get_logger().info('✅ Navigation SUCCEEDED')
        else:
            self.get_logger().error(f'❌ Navigation FAILED (status={status})')

    def _feedback_cb(self, msg):
        dist = msg.feedback.distance_remaining
        self.get_logger().info(f'📍 Distance remaining: {dist:.2f}m')
```

---

## 3. Track B — Embedded Systems (8 Lessons)

### Lesson 3: Serial Communication Protocol

```cpp
// learn/embedded/ex03_aether_serial_protocol.ino
/*
 * LESSON 3: Serial Protocol for AETHER ↔ Arduino Communication
 * 
 * AETHER sends JSON commands over serial.
 * Arduino replies with JSON telemetry.
 * 
 * Command format (AETHER → Arduino):
 *   {"cmd":"drive","left":150,"right":150}
 *   {"cmd":"stop"}
 *   {"cmd":"read_sensors"}
 * 
 * Telemetry format (Arduino → AETHER):
 *   {"type":"sensors","dist":24.5,"temp":22.1,"bat":7.4}
 *   {"type":"status","state":"driving","speed":150}
 *   {"type":"error","msg":"motor_stall"}
 */

#include <Arduino.h>
#include <ArduinoJson.h>  // Install: Tools → Manage Libraries → ArduinoJson

// Pin definitions
#define MOTOR_LEFT_EN   6
#define MOTOR_LEFT_DIR  7
#define MOTOR_RIGHT_EN  9
#define MOTOR_RIGHT_DIR 8
#define TRIG_PIN        10
#define ECHO_PIN        11
#define BATT_PIN        A0

// State
String inputBuffer = "";
unsigned long lastHeartbeat = 0;
const unsigned long HEARTBEAT_MS = 500;
const unsigned long WATCHDOG_MS  = 1000;
unsigned long lastCmd = 0;

void setup() {
    Serial.begin(115200);
    
    // Motor pins
    pinMode(MOTOR_LEFT_EN,   OUTPUT);
    pinMode(MOTOR_LEFT_DIR,  OUTPUT);
    pinMode(MOTOR_RIGHT_EN,  OUTPUT);
    pinMode(MOTOR_RIGHT_DIR, OUTPUT);
    
    // Sensor pins
    pinMode(TRIG_PIN, OUTPUT);
    pinMode(ECHO_PIN, INPUT);
    
    stopMotors();
    
    // Announce ready to AETHER
    StaticJsonDocument<64> doc;
    doc["type"] = "ready";
    doc["board"] = "arduino_uno";
    doc["fw_version"] = "1.0.0";
    serializeJson(doc, Serial);
    Serial.println();
}

void loop() {
    // Read incoming commands from AETHER
    while (Serial.available()) {
        char c = Serial.read();
        if (c == '\n') {
            parseCommand(inputBuffer);
            inputBuffer = "";
        } else {
            inputBuffer += c;
        }
    }
    
    // Watchdog: stop if no command for WATCHDOG_MS
    if (millis() - lastCmd > WATCHDOG_MS) {
        stopMotors();
    }
    
    // Heartbeat telemetry every HEARTBEAT_MS
    if (millis() - lastHeartbeat > HEARTBEAT_MS) {
        sendTelemetry();
        lastHeartbeat = millis();
    }
}

void parseCommand(String json) {
    lastCmd = millis();
    
    StaticJsonDocument<128> doc;
    DeserializationError err = deserializeJson(doc, json);
    
    if (err) {
        sendError("json_parse_error");
        return;
    }
    
    const char* cmd = doc["cmd"];
    
    if (strcmp(cmd, "drive") == 0) {
        int left  = doc["left"]  | 0;
        int right = doc["right"] | 0;
        driveMotors(left, right);
    }
    else if (strcmp(cmd, "stop") == 0) {
        stopMotors();
    }
    else if (strcmp(cmd, "read_sensors") == 0) {
        sendTelemetry();
    }
    else {
        sendError("unknown_command");
    }
}

void driveMotors(int left, int right) {
    // Left motor
    digitalWrite(MOTOR_LEFT_DIR, left >= 0 ? HIGH : LOW);
    analogWrite(MOTOR_LEFT_EN, abs(constrain(left, -255, 255)));
    
    // Right motor
    digitalWrite(MOTOR_RIGHT_DIR, right >= 0 ? HIGH : LOW);
    analogWrite(MOTOR_RIGHT_EN, abs(constrain(right, -255, 255)));
}

void stopMotors() {
    analogWrite(MOTOR_LEFT_EN,  0);
    analogWrite(MOTOR_RIGHT_EN, 0);
}

void sendTelemetry() {
    StaticJsonDocument<128> doc;
    doc["type"] = "sensors";
    doc["dist"] = readUltrasonic();
    doc["batt"] = readBattery();
    doc["uptime"] = millis() / 1000;
    serializeJson(doc, Serial);
    Serial.println();
}

void sendError(const char* msg) {
    StaticJsonDocument<64> doc;
    doc["type"] = "error";
    doc["msg"] = msg;
    serializeJson(doc, Serial);
    Serial.println();
}

float readUltrasonic() {
    digitalWrite(TRIG_PIN, LOW);  delayMicroseconds(2);
    digitalWrite(TRIG_PIN, HIGH); delayMicroseconds(10);
    digitalWrite(TRIG_PIN, LOW);
    return pulseIn(ECHO_PIN, HIGH, 30000) * 0.0343f / 2.0f;
}

float readBattery() {
    int raw = analogRead(BATT_PIN);
    return raw * (5.0f / 1023.0f) * 3.0f;  // Voltage divider: 3x
}
```

### Lesson 7: PID Controller Deep Dive

```python
# learn/embedded/ex07_pid_simulation.py
"""
LESSON 7: PID Controller
Understand PID by running a simulation in Python before implementing on hardware.
AETHER will visualize the controller response.
"""

class PIDController:
    """
    Proportional-Integral-Derivative Controller
    
    P: Reacts to current error         → fast response
    I: Reacts to accumulated error     → eliminates steady-state error
    D: Reacts to rate of error change  → reduces overshoot/oscillation
    
    Finding good Kp, Ki, Kd is called "tuning."
    Common method: Ziegler-Nichols method (increase Kp until oscillation, then use formula)
    """

    def __init__(self, kp: float, ki: float, kd: float,
                 output_min: float = -100, output_max: float = 100):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.out_min = output_min
        self.out_max = output_max

        self._integral   = 0.0
        self._prev_error = 0.0

    def compute(self, setpoint: float, measured: float, dt: float) -> float:
        error = setpoint - measured

        # P term: proportional to current error
        p = self.kp * error

        # I term: proportional to accumulated error over time
        self._integral += error * dt
        # Anti-windup: clamp integral
        self._integral = max(min(self._integral, self.out_max / self.ki if self.ki else 1e9), 
                            self.out_min / self.ki if self.ki else -1e9)
        i = self.ki * self._integral

        # D term: proportional to rate of error change
        d = self.kd * (error - self._prev_error) / dt if dt > 0 else 0
        self._prev_error = error

        # Total output, clamped
        output = p + i + d
        return max(min(output, self.out_max), self.out_min)

    def reset(self):
        self._integral   = 0.0
        self._prev_error = 0.0


def simulate_motor(
    target_rpm:  float = 200.0,
    kp: float = 0.5,
    ki: float = 0.1,
    kd: float = 0.05,
    duration_s:  float = 5.0,
    dt:          float = 0.01,
):
    """
    Simulate a DC motor with PID speed control.
    Shows how different Kp/Ki/Kd values affect performance.
    """
    pid = PIDController(kp, ki, kd, -255, 255)

    current_rpm = 0.0
    t = 0.0
    history = []

    # Simple motor model: PWM → RPM with lag
    motor_lag    = 0.3   # seconds of lag
    motor_gain   = 1.2   # RPM per PWM unit (steady-state)
    pwm_filtered = 0.0

    while t < duration_s:
        pwm = pid.compute(target_rpm, current_rpm, dt)
        pwm_filtered += (pwm - pwm_filtered) * (dt / motor_lag)
        current_rpm  += (pwm_filtered * motor_gain - current_rpm) * dt / motor_lag

        history.append({"t": round(t, 3), "rpm": round(current_rpm, 1), "pwm": round(pwm, 1)})
        t += dt

    # Print summary
    final_rpm   = history[-1]["rpm"]
    overshoot   = max(h["rpm"] for h in history) - target_rpm
    settling_t  = next((h["t"] for h in reversed(history) if abs(h["rpm"] - target_rpm) > 5), duration_s)

    print(f"\n📊 PID Simulation Results")
    print(f"   Target RPM:    {target_rpm}")
    print(f"   Final RPM:     {final_rpm:.1f} (error: {abs(final_rpm - target_rpm):.1f})")
    print(f"   Max overshoot: {overshoot:.1f} RPM")
    print(f"   Settling time: {settling_t:.2f}s")
    print(f"   Kp={kp}, Ki={ki}, Kd={kd}")

    return history

if __name__ == "__main__":
    print("🤖 AETHER PID Tuning Demo")
    print("\n--- Test 1: No integral (P only, steady-state error expected) ---")
    simulate_motor(kp=0.5, ki=0.0, kd=0.0)

    print("\n--- Test 2: P + I (eliminates steady-state error, may overshoot) ---")
    simulate_motor(kp=0.5, ki=0.1, kd=0.0)

    print("\n--- Test 3: Full PID (balanced performance) ---")
    simulate_motor(kp=0.5, ki=0.1, kd=0.05)
```

---

## 4. Track C — CoppeliaSim Mastery

### Lesson 1: Interface Tour

```
📺 COPPELIASIM INTERFACE LAYOUT:

┌─────────────────────────────────────────────────────┐
│  File  Edit  Add  Simulation  Tools  Plugins  Help  │   ← Menu bar
├──────────────────────────────────────────────────────┤
│  ▶ ⏸ ⏹  [Sim speed: 1.0x]   [Physics: Bullet]     │   ← Simulation toolbar
├────────────┬─────────────────────────────────────────┤
│            │                                         │
│  SCENE     │              3D VIEWPORT                │
│  HIERARCHY │         (main simulation view)          │
│            │                                         │
│  ▷ World   │    [Robot moves here]                   │
│    ▷ Robot │                                         │
│      Motor1│                                         │
│      Motor2│                                         │
│      Sensor│                                         │
│            │                                         │
├────────────┴─────────────────────────────────────────┤
│  PROPERTIES PANEL  │  SCRIPT EDITOR                  │
│  (selected object) │  (Lua scripts per object)       │
└─────────────────────────────────────────────────────┘

KEY SHORTCUTS:
  Alt+Click    → Rotate view
  Scroll       → Zoom
  Shift+Click  → Select object
  Ctrl+G       → Add script to object
  F5           → Start simulation
  F6           → Pause
  F7           → Stop
  Ctrl+S       → Save scene

AETHER does all of these via ZMQ API:
  sim.startSimulation()     ← F5
  sim.pauseSimulation()     ← F6
  sim.getObject("/Robot")   ← Shift+Click equivalent
```

---

## 5. Track D — EYRC Challenges

### Challenge 1: Maze Navigation (Classic EYRC)

```python
# learn/eyrc_prep/challenge_maze.py
"""
EYRC-STYLE CHALLENGE: Navigate a differential drive robot through a maze.
AETHER will run this in CoppeliaSim and score your solution.

Your task: Implement the solve() function.
Do NOT modify anything else.

Scoring:
  - Completion:          50 points
  - Time bonus:          30 points (< 30s = +30, < 60s = +15)
  - Collision penalty:   -10 per collision
  - Perfect run bonus:   +20 (no collisions)
"""

from sim.wrappers.navigation.maze_3x3_wrapper import Maze3x3Wrapper
import asyncio

class YourMazeSolver(Maze3x3Wrapper):
    """
    Extend this class and implement solve().
    You can call:
      - self.drive(left, right)           → set motor velocities
      - await self.get_lidar_scan()       → get distances dict
      - await self.sim.get_position("/TurtleBot3")   → get (x,y,z)
    """

    async def solve(self) -> bool:
        """
        Implement your maze-solving algorithm here.
        Return True when you reach the goal, False if stuck.
        
        Hints:
          - LiDAR readings: scan["front"], scan["left"], scan["right"]
          - Use right-hand rule as baseline
          - Check for goal: position.x > 2.5 AND position.y > 2.5
        """
        # TODO: Your code here
        # Example starter (right-hand rule):
        max_ticks = 500
        for _ in range(max_ticks):
            scan = await self.get_lidar_scan()
            pos  = await self.sim.get_position("/TurtleBot3")

            # Check goal
            if pos[0] > 2.5 and pos[1] > 2.5:
                print("🏁 GOAL REACHED!")
                return True

            # Right-hand rule
            if scan.get("right", 2.0) > 0.3:
                await self.drive(2.0, 0.5)    # turn right
            elif scan.get("front", 2.0) > 0.3:
                await self.drive(2.0, 2.0)    # go straight
            elif scan.get("left", 2.0) > 0.3:
                await self.drive(0.5, 2.0)    # turn left
            else:
                await self.drive(-1.0, 1.5)   # U-turn

            await asyncio.sleep(0.05)

        return False  # Timed out


async def run_challenge():
    solver = YourMazeSolver()
    await solver.start()

    print("\n🏆 EYRC MAZE CHALLENGE STARTING...")
    print("Your robot has 120 seconds to reach the goal.\n")

    import time
    start = time.time()
    success = await solver.solve()
    elapsed = time.time() - start

    # Scoring
    score = 0
    if success:
        score += 50
        if elapsed < 30:  score += 30
        elif elapsed < 60: score += 15
    print(f"\n{'='*40}")
    print(f"  Result:  {'✅ SUCCESS' if success else '❌ FAILED'}")
    print(f"  Time:    {elapsed:.1f}s")
    print(f"  Score:   {score}/80 points")
    print(f"{'='*40}\n")

    await solver.stop()

if __name__ == "__main__":
    asyncio.run(run_challenge())
```

---

## 6. AI Tutor — Ask AETHER Anything

```python
# core/learning/ai_tutor.py

TUTOR_SYSTEM_PROMPT = """
You are AETHER's learning assistant — an expert in:
- ROS2 (Humble, Iron) — from basics to Nav2, SLAM, TF2
- Embedded Systems — Arduino, ESP32, STM32, Raspberry Pi
- CoppeliaSim — scene creation, ZMQ API, robot control
- Python for robotics — asyncio, rclpy, numpy, OpenCV
- EYRC competition — problem-solving, robot design

Teaching style:
1. Simple explanation (2-3 sentences, no jargon)
2. Concrete analogy to everyday life
3. Working code example (short, runnable)
4. Common mistakes to avoid
5. "Try in AETHER:" — a specific AETHER command to practice

Always be encouraging. Never just say "it depends."
Give specific, actionable answers.
"""

SAMPLE_QA = [
    {
        "q": "What's the difference between a topic and a service?",
        "a": """
A **Topic** is like a radio broadcast — one or more publishers send data
continuously, any number of subscribers receive it, no acknowledgement needed.
Use for: sensor data (LiDAR, camera, IMU, odometry).

A **Service** is like a phone call — client requests, server must respond.
Use for: one-time commands ("start motors", "is arm at position?").

Analogy: Topic = TV channel (always broadcasting). Service = 911 call (you call, they answer).

```python
# Topic: continuous LiDAR data
pub = node.create_publisher(LaserScan, '/scan', 10)

# Service: one-time request
cli = node.create_client(SetBool, '/enable_motors')
future = cli.call_async(SetBool.Request(data=True))
```

Common mistake: Using a service for high-frequency data (like IMU at 100 Hz).
That would flood the service — use a topic instead.

Try in AETHER: 'explain ros2 service vs topic with a visualization'
"""
    },
    {
        "q": "Why does my Arduino reset when I send commands over serial?",
        "a": """
This is the **DTR reset** — when Python opens a serial port, it toggles the
DTR line, which resets Arduino. This is intentional (it's how the bootloader
works) but annoying during normal operation.

Fix options:
1. **Add a delay** in Python after opening serial: `time.sleep(2)`
2. **Disable DTR**: `ser = serial.Serial(port, baud, dsrdtr=False)`
3. **Hardware**: put a 10µF capacitor between RESET and GND (prevents reset)

AETHER's ArduinoDriver already does option 1+2 automatically.

```python
import serial, time
ser = serial.Serial('/dev/ttyUSB0', 115200, dsrdtr=False)
time.sleep(2)  # Wait for Arduino to boot
ser.write(b'hello\n')
```
"""
    }
]
```

---

*AETHER Learning System v2.0 | 10 ROS2 + 8 Embedded + 5 CoppeliaSim + 4 EYRC Challenges*
*All lessons are interactive — AETHER runs code for you and explains results*
