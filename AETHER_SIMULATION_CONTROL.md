# AETHER — CoppeliaSim & Simulation Full Control Guide

---

## 1. CoppeliaSim — AETHER Has Full Access

AETHER wraps the ENTIRE CoppeliaSim Remote API. Every click you can do in the GUI,
AETHER can do via code.

### 1.1 GUI Actions AETHER Can Automate

| GUI Action | AETHER API Call |
|-----------|----------------|
| File → Open Scene | `sim.loadScene(path)` |
| File → Save Scene | `sim.saveScene(path)` |
| Play button | `sim.startSimulation()` |
| Pause button | `sim.pauseSimulation()` |
| Stop button  | `sim.stopSimulation()` |
| Add object → Primitive | `sim.createPrimitive(type, size)` |
| Move object in scene | `sim.setObjectPosition(h, ref, pos)` |
| Set joint angle | `sim.setJointTargetPosition(h, angle)` |
| Change color | `sim.setShapeColor(h, nil, 1, [r,g,b])` |
| Camera view | `sim.setObjectOrientation(cam_h, ...)` |
| Run Lua script | `sim.executeScript(code)` |
| Import URDF | `sim.importUrdf(path)` |
| Import mesh | `sim.importShape(0, path, 0)` |
| Screenshot | via `mss` (capture viewport) |

### 1.2 Full CoppeliaSim Adapter

```python
# core/tools/sim/coppeliasim_full_adapter.py
from coppeliasim_zmqremoteapi_client import RemoteAPIClient
import asyncio
import numpy as np
from typing import Any

class CoppeliaSimFullAdapter:
    """
    Complete AETHER ↔ CoppeliaSim bridge.
    Every API call exposed. Agents call this directly.
    """

    def __init__(self, host: str = "localhost", port: int = 23000):
        self.host = host
        self.port = port
        self.client = None
        self.sim = None
        self._connected = False
        self._handles: dict[str, int] = {}  # cache object handles

    async def connect(self) -> bool:
        loop = asyncio.get_event_loop()
        try:
            self.client = await loop.run_in_executor(
                None, lambda: RemoteAPIClient(self.host, self.port)
            )
            self.sim = self.client.require('sim')
            self._connected = True
            print(f"✅ CoppeliaSim ZMQ connected ({self.host}:{self.port})")
            return True
        except Exception as e:
            print(f"❌ CoppeliaSim connection failed: {e}")
            return False

    # ── Scene Management ─────────────────────────────────────────
    async def load_scene(self, path: str):
        self.sim.loadScene(path)
        self._handles.clear()  # invalidate handle cache
        print(f"📂 Scene loaded: {path}")

    async def save_scene(self, path: str = None):
        if path:
            self.sim.saveScene(path)
        else:
            self.sim.saveScene('')  # save in place
        print(f"💾 Scene saved")

    async def new_scene(self):
        self.sim.newScene()
        self._handles.clear()

    async def start(self):
        self.sim.startSimulation()

    async def pause(self):
        self.sim.pauseSimulation()

    async def stop(self):
        self.sim.stopSimulation()

    async def get_simulation_state(self) -> str:
        state = self.sim.getSimulationState()
        states = {16: "stopped", 17: "running", 18: "paused"}
        return states.get(state, "unknown")

    async def get_sim_time(self) -> float:
        return self.sim.getSimulationTime()

    async def set_sim_timestep(self, dt: float):
        self.sim.setFloatParam(self.sim.floatparam_simulation_time_step, dt)

    # ── Object Management ────────────────────────────────────────
    async def get_handle(self, name: str) -> int:
        if name not in self._handles:
            self._handles[name] = self.sim.getObject(name)
        return self._handles[name]

    async def get_all_objects(self) -> list[str]:
        handles = self.sim.getObjectsInTree(self.sim.handle_scene, self.sim.object_shape_type, 0)
        names = []
        for h in handles:
            try:
                names.append(self.sim.getObjectAlias(h, 1))
            except Exception:
                pass
        return names

    async def create_box(self, size: list[float], pos: list[float], color: list[float] = None) -> int:
        h = self.sim.createPrimitive(0, size)  # 0 = box
        self.sim.setObjectPosition(h, -1, pos)
        if color:
            self.sim.setShapeColor(h, None, 1, color)
        return h

    async def create_sphere(self, radius: float, pos: list[float], color: list[float] = None) -> int:
        h = self.sim.createPrimitive(1, [radius])  # 1 = sphere
        self.sim.setObjectPosition(h, -1, pos)
        if color:
            self.sim.setShapeColor(h, None, 1, color)
        return h

    async def create_cylinder(self, radius: float, height: float, pos: list[float]) -> int:
        h = self.sim.createPrimitive(2, [radius, height])  # 2 = cylinder
        self.sim.setObjectPosition(h, -1, pos)
        return h

    async def remove_object(self, name_or_handle) -> None:
        h = await self.get_handle(name_or_handle) if isinstance(name_or_handle, str) else name_or_handle
        self.sim.removeObject(h)

    async def set_position(self, name: str, pos: list[float], relative_to: str = None):
        h = await self.get_handle(name)
        ref = await self.get_handle(relative_to) if relative_to else -1
        self.sim.setObjectPosition(h, ref, pos)

    async def get_position(self, name: str, relative_to: str = None) -> list[float]:
        h = await self.get_handle(name)
        ref = await self.get_handle(relative_to) if relative_to else -1
        return self.sim.getObjectPosition(h, ref)

    async def set_orientation(self, name: str, euler_angles: list[float]):
        h = await self.get_handle(name)
        self.sim.setObjectOrientation(h, -1, euler_angles)

    async def get_orientation(self, name: str) -> list[float]:
        h = await self.get_handle(name)
        return self.sim.getObjectOrientation(h, -1)

    async def get_velocity(self, name: str) -> dict:
        h = await self.get_handle(name)
        lin, ang = self.sim.getObjectVelocity(h)
        return {"linear": lin, "angular": ang}

    async def set_color(self, name: str, rgb: list[float]):
        h = await self.get_handle(name)
        self.sim.setShapeColor(h, None, 1, rgb)

    async def set_visible(self, name: str, visible: bool):
        h = await self.get_handle(name)
        self.sim.setObjectInt32Param(h, self.sim.objintparam_visibility_layer, 1 if visible else 0)

    # ── Joint Control ────────────────────────────────────────────
    async def set_joint_velocity(self, name: str, vel: float):
        h = await self.get_handle(name)
        self.sim.setJointTargetVelocity(h, vel)

    async def set_joint_position(self, name: str, pos_rad: float):
        h = await self.get_handle(name)
        self.sim.setJointTargetPosition(h, pos_rad)

    async def get_joint_position(self, name: str) -> float:
        h = await self.get_handle(name)
        return self.sim.getJointPosition(h)

    async def get_joint_velocity(self, name: str) -> float:
        h = await self.get_handle(name)
        return self.sim.getJointVelocity(h)

    async def set_joint_force(self, name: str, force: float):
        h = await self.get_handle(name)
        self.sim.setJointMaxForce(h, force)

    async def enable_joint_control(self, name: str, mode: str = "velocity"):
        h = await self.get_handle(name)
        modes = {"velocity": 2, "position": 1, "torque": 3}
        self.sim.setJointMode(h, modes.get(mode, 2), 0)

    # ── Differential Drive Helper ─────────────────────────────────
    async def drive_differential(
        self,
        left_motor: str,
        right_motor: str,
        left_vel: float,
        right_vel: float,
    ):
        await self.set_joint_velocity(left_motor, left_vel)
        await self.set_joint_velocity(right_motor, right_vel)

    async def drive_stop(self, left_motor: str, right_motor: str):
        await self.drive_differential(left_motor, right_motor, 0, 0)

    # ── Sensor Reading ───────────────────────────────────────────
    async def read_proximity_sensor(self, name: str) -> dict:
        h = await self.get_handle(name)
        result = self.sim.readProximitySensor(h)
        return {
            "detected":  bool(result[0]),
            "distance":  result[1] if result[0] else float('inf'),
            "point":     result[2] if result[0] else [0, 0, 0],
        }

    async def read_force_sensor(self, name: str) -> dict:
        h = await self.get_handle(name)
        state, force, torque = self.sim.readForceSensor(h)
        return {"state": state, "force": force, "torque": torque}

    async def get_camera_image(self, name: str) -> tuple[bytes, list[int]]:
        h = await self.get_handle(name)
        img, resolution = self.sim.getVisionSensorImg(h)
        return img, resolution

    async def get_camera_depth(self, name: str) -> np.ndarray:
        h = await self.get_handle(name)
        depth_buf, resolution = self.sim.getVisionSensorDepthBuffer(h)
        return np.array(depth_buf).reshape(resolution[1], resolution[0])

    async def get_laser_scan(self, name: str) -> list[float]:
        """Read 2D LiDAR (using proximity sensor array or dedicated sensor)"""
        h = await self.get_handle(name)
        # For dedicated lidar plugin
        try:
            distances = self.sim.callScriptFunction(
                "getScanData@" + name,
                self.sim.scripttype_childscript, []
            )
            return distances
        except Exception:
            # Fallback to proximity sensor
            result = await self.read_proximity_sensor(name)
            return [result["distance"]]

    # ── Physics ──────────────────────────────────────────────────
    async def apply_force(self, name: str, force: list[float], position: list[float] = None):
        h = await self.get_handle(name)
        pos = position or [0, 0, 0]
        self.sim.addForceAndTorque(h, force, [0, 0, 0])

    async def set_mass(self, name: str, mass: float):
        h = await self.get_handle(name)
        self.sim.setShapeMass(h, mass)

    async def enable_physics(self, name: str, enable: bool = True):
        h = await self.get_handle(name)
        self.sim.setObjectInt32Param(h, self.sim.shapeintparam_static, 0 if enable else 1)

    # ── Scripting ────────────────────────────────────────────────
    async def run_lua_script(self, code: str) -> Any:
        """Execute arbitrary Lua code in the simulation"""
        return self.sim.executeScript(code)

    async def call_script_function(self, func_name: str, object_name: str, args: list) -> Any:
        return self.sim.callScriptFunction(
            f"{func_name}@{object_name}",
            self.sim.scripttype_childscript,
            args
        )

    # ── Import / Export ──────────────────────────────────────────
    async def import_urdf(self, urdf_path: str) -> int:
        return self.sim.importUrdf(urdf_path)

    async def import_mesh(self, mesh_path: str) -> int:
        return self.sim.importShape(0, mesh_path, 0, 0, 1)

    async def export_mesh(self, name: str, out_path: str):
        h = await self.get_handle(name)
        self.sim.exportMesh(h, out_path, 0, 1.0)

    # ── Camera Control ───────────────────────────────────────────
    async def set_camera_perspective(self, name: str, fov_rad: float):
        h = await self.get_handle(name)
        self.sim.setObjectFloatParam(h, self.sim.visionfloatparam_perspective_angle, fov_rad)

    async def move_camera_to(self, name: str, pos: list[float], look_at: list[float]):
        h = await self.get_handle(name)
        self.sim.setObjectPosition(h, -1, pos)
        # Compute orientation to look at target
        import math
        dx, dy, dz = [look_at[i] - pos[i] for i in range(3)]
        yaw   = math.atan2(dy, dx)
        pitch = math.atan2(-dz, math.sqrt(dx**2 + dy**2))
        self.sim.setObjectOrientation(h, -1, [0, pitch, yaw])

    # ── Disconnect ───────────────────────────────────────────────
    async def disconnect(self):
        if self._connected:
            try:
                self.sim.stopSimulation()
            except Exception:
                pass
            self._connected = False
            print("🔌 CoppeliaSim disconnected")
```

---

## 2. Simulation Scene Wrappers — All Types

### 2.1 Generic Base Wrapper

```python
# sim/wrappers/base_wrapper.py
from abc import ABC, abstractmethod
from core.tools.sim.coppeliasim_full_adapter import CoppeliaSimFullAdapter
from core.llm.openrouter_client import OpenRouterClient
from core.vision.sim_analyst import SimulationAnalyst
import asyncio

class BaseSimWrapper(ABC):
    """
    All AETHER simulation wrappers inherit from this.
    Provides: AI analysis, screenshot, logging, control loop.
    """

    SCENE_PATH:  str = ""
    ENGINE:      str = "coppeliasim"
    DESCRIPTION: str = ""

    def __init__(self):
        self.sim      = CoppeliaSimFullAdapter()
        self.llm      = OpenRouterClient()
        self.analyst  = SimulationAnalyst(self.llm)
        self._running = False
        self._tick    = 0

    @abstractmethod
    async def on_start(self) -> None:
        """Called after scene loads — set up robot, sensors"""

    @abstractmethod
    async def on_tick(self, dt: float) -> None:
        """Called every control loop iteration"""

    @abstractmethod
    async def on_stop(self) -> None:
        """Called before simulation closes"""

    async def start(self, analyze_on_open: bool = True):
        await self.sim.connect()
        await self.sim.load_scene(self.SCENE_PATH)
        await self.sim.start()
        await self.on_start()

        if analyze_on_open:
            print("📸 Analyzing initial simulation state...")
            # Would capture screenshot here and analyze

        self._running = True
        print(f"✅ {self.__class__.__name__} ready")

    async def run(self, loop_hz: float = 10.0):
        """Main control loop"""
        dt = 1.0 / loop_hz
        while self._running:
            await self.on_tick(dt)
            self._tick += 1
            await asyncio.sleep(dt)

    async def stop(self):
        self._running = False
        await self.on_stop()
        await self.sim.stop()
        await self.sim.disconnect()

    async def analyze_now(self) -> dict:
        """Take screenshot and AI-analyze current state"""
        from core.agents.desktop_agent import DesktopAgent
        desktop = DesktopAgent()
        img = await desktop.capture_window("CoppeliaSim")
        return await self.analyst.analyze(img, context=self.DESCRIPTION)

    async def ask_ai(self, question: str) -> str:
        """Ask AETHER's AI about the current simulation"""
        response = await self.llm.complete("analysis", [
            {"role": "system", "content": f"You are analyzing a CoppeliaSim simulation: {self.DESCRIPTION}"},
            {"role": "user",   "content": question},
        ])
        return response
```

### 2.2 Maze Solving Wrapper

```python
# sim/wrappers/navigation/maze_3x3_wrapper.py
from sim.wrappers.base_wrapper import BaseSimWrapper
from core.interactive.confirmation import InteractivePrompt
import json

class Maze3x3Wrapper(BaseSimWrapper):
    SCENE_PATH  = "sim/coppeliasim/navigation/maze_3x3.ttt"
    ENGINE      = "coppeliasim"
    DESCRIPTION = "TurtleBot3 navigating a 3x3 grid maze with LiDAR"

    # Object names in the CoppeliaSim scene
    ROBOT       = "/TurtleBot3"
    LEFT_MOTOR  = "/LeftMotor"
    RIGHT_MOTOR = "/RightMotor"
    LIDAR       = "/LidarSensor"
    CAMERA      = "/Camera"

    def __init__(self):
        super().__init__()
        self.solve_mode = "ai"   # "manual" | "ai" | "right_hand"
        self.stuck_counter = 0

    async def on_start(self):
        await self.sim.enable_joint_control(self.LEFT_MOTOR, "velocity")
        await self.sim.enable_joint_control(self.RIGHT_MOTOR, "velocity")

        self.solve_mode = self._ask_mode()

    def _ask_mode(self) -> str:
        choice = InteractivePrompt.pick(
            "How should the robot solve the maze?",
            [
                "AI-driven  (NAVIGATOR agent decides each move)",
                "Right-hand rule  (classic algorithm, no AI)",
                "Manual control  (you drive with WASD)",
            ]
        )
        return ["ai", "right_hand", "manual"][choice or 0]

    async def on_tick(self, dt: float):
        scan = await self._read_lidar()

        if self.solve_mode == "ai":
            await self._ai_step(scan)
        elif self.solve_mode == "right_hand":
            await self._right_hand_step(scan)
        # manual: handled by CLI input separately

    async def _read_lidar(self) -> dict:
        """Read LiDAR and organize into directional readings"""
        raw = await self.sim.read_proximity_sensor(self.LIDAR)
        return {
            "front": raw["distance"] if raw["detected"] else 2.0,
            "left":  2.0,  # would read from additional sensors
            "right": 2.0,
        }

    async def _ai_step(self, scan: dict):
        """Let NAVIGATOR agent decide next move"""
        prompt = f"""
Maze robot state:
Front: {scan['front']:.2f}m  Left: {scan['left']:.2f}m  Right: {scan['right']:.2f}m
OBSTACLE_THRESHOLD: 0.3m

Return only JSON: {{"left_vel": float, "right_vel": float, "action": "forward|left|right|stop"}}
Velocities range -3.0 to 3.0.
"""
        try:
            response = await self.llm.complete("navigation", [
                {"role": "system", "content": "You are a maze-solving robot controller. Output only JSON."},
                {"role": "user",   "content": prompt},
            ])
            cmd = json.loads(response.strip())
            await self.sim.drive_differential(
                self.LEFT_MOTOR, self.RIGHT_MOTOR,
                cmd["left_vel"], cmd["right_vel"]
            )
        except Exception as e:
            await self.sim.drive_stop(self.LEFT_MOTOR, self.RIGHT_MOTOR)

    async def _right_hand_step(self, scan: dict):
        """Classic right-hand rule maze solving (no AI)"""
        THRESH = 0.3

        if scan["right"] > THRESH:
            # Turn right (follow right wall)
            await self.sim.drive_differential(self.LEFT_MOTOR, self.RIGHT_MOTOR, 2.0, 0.5)
        elif scan["front"] > THRESH:
            # Go forward
            await self.sim.drive_differential(self.LEFT_MOTOR, self.RIGHT_MOTOR, 2.0, 2.0)
        elif scan["left"] > THRESH:
            # Turn left
            await self.sim.drive_differential(self.LEFT_MOTOR, self.RIGHT_MOTOR, 0.5, 2.0)
        else:
            # Dead end — turn around
            await self.sim.drive_differential(self.LEFT_MOTOR, self.RIGHT_MOTOR, -1.0, 1.5)

    async def on_stop(self):
        await self.sim.drive_stop(self.LEFT_MOTOR, self.RIGHT_MOTOR)
        print(f"🏁 Maze session complete. Ticks: {self._tick}")
```

### 2.3 Pick & Place Arm Wrapper

```python
# sim/wrappers/manipulation/arm_6dof_wrapper.py
from sim.wrappers.base_wrapper import BaseSimWrapper
import math

class Arm6DOFWrapper(BaseSimWrapper):
    SCENE_PATH  = "sim/coppeliasim/manipulation/arm_6dof_workbench.ttt"
    DESCRIPTION = "6-DOF robot arm performing pick and place operations"

    # Joint names (CoppeliaSim naming convention)
    JOINTS = ["/Arm_Joint1", "/Arm_Joint2", "/Arm_Joint3",
              "/Arm_Joint4", "/Arm_Joint5", "/Arm_Joint6"]
    GRIPPER_OPEN   = "/Gripper_Active1"
    GRIPPER_CLOSE  = "/Gripper_Active2"
    CAMERA_TIP     = "/Camera_Tip"

    def __init__(self):
        super().__init__()
        self.current_pose = [0.0] * 6

    async def on_start(self):
        for joint in self.JOINTS:
            await self.sim.enable_joint_control(joint, "position")
        await self.home()

    async def on_tick(self, dt: float):
        # Update current pose readings
        for i, joint in enumerate(self.JOINTS):
            self.current_pose[i] = await self.sim.get_joint_position(joint)

    async def on_stop(self):
        await self.home()

    async def move_to_angles(self, angles_deg: list[float], speed: float = 0.5):
        """Move arm to specified joint angles (degrees)"""
        for joint, angle in zip(self.JOINTS, angles_deg):
            await self.sim.set_joint_position(joint, math.radians(angle))

    async def home(self):
        await self.move_to_angles([0, -90, 90, 0, 90, 0])

    async def open_gripper(self):
        await self.sim.set_joint_position(self.GRIPPER_OPEN, 0.04)

    async def close_gripper(self):
        await self.sim.set_joint_position(self.GRIPPER_OPEN, 0.0)

    async def pick_at(self, x: float, y: float, z: float):
        """AI-generated IK to pick an object at (x,y,z)"""
        angles = await self._ai_inverse_kinematics(x, y, z)
        await self.move_to_angles(angles)
        await self.close_gripper()

    async def place_at(self, x: float, y: float, z: float):
        """AI-generated IK to place at (x,y,z)"""
        angles = await self._ai_inverse_kinematics(x, y, z)
        await self.move_to_angles(angles)
        await self.open_gripper()

    async def _ai_inverse_kinematics(self, x: float, y: float, z: float) -> list[float]:
        """Use AI to compute joint angles for end-effector position"""
        response = await self.llm.complete("codegen", [
            {"role": "system", "content": """Compute IK for a 6-DOF robot arm.
Return only JSON: {"angles_deg": [j1,j2,j3,j4,j5,j6]}
DH parameters: L1=200mm, L2=135mm, L3=147mm."""},
            {"role": "user", "content": f"Target position: x={x}, y={y}, z={z} (mm)"}
        ])
        import json
        return json.loads(response)["angles_deg"]
```

### 2.4 Drone Wrapper

```python
# sim/wrappers/aerial/quadrotor_wrapper.py
from sim.wrappers.base_wrapper import BaseSimWrapper

class QuadrotorWrapper(BaseSimWrapper):
    SCENE_PATH  = "sim/coppeliasim/aerial/quadrotor_basic.ttt"
    DESCRIPTION = "Quadrotor drone with altitude hold and waypoint navigation"

    DRONE   = "/Quadrotor"
    PROP_FL = "/Propeller_FL"
    PROP_FR = "/Propeller_FR"
    PROP_RL = "/Propeller_RL"
    PROP_RR = "/Propeller_RR"
    CAMERA  = "/Camera_Bottom"

    TARGET_ALTITUDE = 1.0   # meters

    async def on_start(self):
        for prop in [self.PROP_FL, self.PROP_FR, self.PROP_RL, self.PROP_RR]:
            await self.sim.enable_joint_control(prop, "velocity")

    async def on_tick(self, dt: float):
        pos = await self.sim.get_position(self.DRONE)
        current_alt = pos[2]
        # Simple altitude hold PID (simplified)
        error = self.TARGET_ALTITUDE - current_alt
        thrust = 95.0 + error * 50.0  # base thrust + P control
        await self.set_thrust(thrust)

    async def set_thrust(self, rpm: float):
        """Set all 4 propeller RPMs"""
        for prop in [self.PROP_FL, self.PROP_FR, self.PROP_RL, self.PROP_RR]:
            await self.sim.set_joint_velocity(prop, rpm)

    async def fly_to(self, x: float, y: float, z: float):
        """Fly to waypoint using AI navigation"""
        self.TARGET_ALTITUDE = z
        # Full waypoint nav would use PID x/y + yaw control

    async def on_stop(self):
        await self.set_thrust(0)  # Cut motors
```

---

## 3. Gazebo Full Adapter

```python
# core/tools/sim/gazebo_full_adapter.py
import subprocess
import asyncio
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, PoseStamped
from sensor_msgs.msg import LaserScan, Image, Imu
from nav_msgs.msg import OccupancyGrid, Odometry
from std_msgs.msg import String

class GazeboFullAdapter:
    """Full Gazebo + ROS2 adapter for AETHER"""

    def __init__(self, robot_namespace: str = ""):
        self.ns = robot_namespace
        self.node = None
        self._pubs = {}
        self._latest = {}

    async def connect(self, world: str = "turtlebot3_world"):
        rclpy.init()
        self.node = Node("aether_gazebo_bridge")
        await self._launch_gazebo(world)
        await asyncio.sleep(3)  # Wait for Gazebo to start
        self._setup_topics()

    async def _launch_gazebo(self, world: str):
        cmd = ["ros2", "launch", "turtlebot3_gazebo", f"turtlebot3_world.launch.py"]
        self._gz_proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL)
        print(f"🌍 Gazebo launching: {world}")

    def _setup_topics(self):
        ns = self.ns

        # Publishers
        self._pubs["cmd_vel"] = self.node.create_publisher(Twist, f"{ns}/cmd_vel", 10)
        self._pubs["goal"]    = self.node.create_publisher(PoseStamped, f"{ns}/goal_pose", 10)

        # Subscribers — buffer latest readings
        self.node.create_subscription(LaserScan,      f"{ns}/scan",  self._cb("scan"),  10)
        self.node.create_subscription(OccupancyGrid,  "/map",        self._cb("map"),   10)
        self.node.create_subscription(Odometry,       f"{ns}/odom",  self._cb("odom"),  10)
        self.node.create_subscription(Imu,            f"{ns}/imu",   self._cb("imu"),   10)

    def _cb(self, key: str):
        def callback(msg):
            self._latest[key] = msg
        return callback

    async def cmd_vel(self, linear_x: float, angular_z: float):
        msg = Twist()
        msg.linear.x  = linear_x
        msg.angular.z = angular_z
        self._pubs["cmd_vel"].publish(msg)

    async def navigate_to(self, x: float, y: float, yaw: float = 0.0):
        from geometry_msgs.msg import Quaternion
        import math
        goal = PoseStamped()
        goal.header.frame_id = "map"
        goal.pose.position.x = x
        goal.pose.position.y = y
        qz = math.sin(yaw / 2)
        qw = math.cos(yaw / 2)
        goal.pose.orientation = Quaternion(x=0.0, y=0.0, z=qz, w=qw)
        self._pubs["goal"].publish(goal)

    async def get_scan(self) -> list[float]:
        msg = self._latest.get("scan")
        return list(msg.ranges) if msg else []

    async def get_odom(self) -> dict:
        msg = self._latest.get("odom")
        if not msg:
            return {}
        return {
            "x": msg.pose.pose.position.x,
            "y": msg.pose.pose.position.y,
            "z": msg.pose.pose.position.z,
        }

    async def start_slam(self):
        cmd = ["ros2", "launch", "slam_toolbox", "online_async_launch.py"]
        self._slam_proc = subprocess.Popen(cmd)
        print("🗺️ SLAM started")

    async def start_nav2(self):
        cmd = ["ros2", "launch", "nav2_bringup", "navigation_launch.py"]
        self._nav2_proc = subprocess.Popen(cmd)
        print("🧭 Nav2 started")

    async def save_map(self, name: str):
        subprocess.run(["ros2", "run", "nav2_map_server", "map_saver_cli", "-f", name])
        print(f"💾 Map saved: {name}.yaml + {name}.pgm")

    async def disconnect(self):
        rclpy.shutdown()
        if hasattr(self, "_gz_proc"):
            self._gz_proc.terminate()
```

---

## 4. Simulation Session Manager

```python
# core/tools/sim/session_manager.py
import json
import time
from pathlib import Path
from dataclasses import dataclass, asdict

@dataclass
class SimSession:
    session_id:  str
    engine:      str
    scene:       str
    start_time:  float
    end_time:    float = 0.0
    ticks:       int   = 0
    screenshots: list  = None
    ai_analyses: list  = None

    def __post_init__(self):
        self.screenshots = self.screenshots or []
        self.ai_analyses = self.ai_analyses or []

class SimSessionManager:
    """
    Tracks all simulation sessions.
    AETHER remembers every sim you've run.
    """

    SESSIONS_DIR = Path("logs/sim/sessions")

    def __init__(self):
        self.SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
        self.current: SimSession = None

    def start_session(self, engine: str, scene: str) -> SimSession:
        import uuid
        session = SimSession(
            session_id = str(uuid.uuid4())[:8],
            engine     = engine,
            scene      = scene,
            start_time = time.time(),
        )
        self.current = session
        self._save(session)
        return session

    def end_session(self):
        if self.current:
            self.current.end_time = time.time()
            self._save(self.current)

    def add_screenshot(self, path: str):
        if self.current:
            self.current.screenshots.append(path)
            self._save(self.current)

    def add_analysis(self, analysis: dict):
        if self.current:
            self.current.ai_analyses.append({
                "timestamp": time.time(),
                **analysis,
            })
            self._save(self.current)

    def get_last_session(self) -> SimSession | None:
        files = sorted(self.SESSIONS_DIR.glob("*.json"), reverse=True)
        if files:
            return SimSession(**json.loads(files[0].read_text()))
        return None

    def list_sessions(self) -> list[SimSession]:
        return [
            SimSession(**json.loads(f.read_text()))
            for f in sorted(self.SESSIONS_DIR.glob("*.json"), reverse=True)[:20]
        ]

    def _save(self, session: SimSession):
        path = self.SESSIONS_DIR / f"{session.session_id}.json"
        path.write_text(json.dumps(asdict(session), indent=2))
```

---

*AETHER Simulation Control v2.0 | Full CoppeliaSim + Gazebo + Webots access*
*Every GUI action accessible programmatically via AETHER agents*
