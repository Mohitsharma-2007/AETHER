# AETHER — Simulation Engine Integration Guide

---

## 1. Overview

AETHER supports **6 simulation engines** in a unified adapter pattern.
Every engine is wrapped in the same Python interface, so agents don't care which backend runs underneath.

```python
# All simulators expose the same interface
class SimulatorAdapter(ABC):
    async def connect(self) -> None
    async def load_scene(self, scene: str) -> None
    async def step(self, dt: float) -> None
    async def get_sensor(self, name: str) -> SensorData
    async def set_actuator(self, name: str, value: float) -> None
    async def reset(self) -> None
    async def get_camera_frame(self, name: str) -> np.ndarray
    async def disconnect(self) -> None
```

---

## 2. CoppeliaSim (V-REP)

### 2.1 Installation (Ubuntu 22.04)

```bash
# Download CoppeliaSim Edu (FREE)
wget https://downloads.coppeliarobotics.com/V4_6_0/CoppeliaSim_Edu_V4_6_0_Ubuntu22_04.tar.xz
tar -xf CoppeliaSim_Edu_V4_6_0_Ubuntu22_04.tar.xz
cd CoppeliaSim_Edu_V4_6_0_Ubuntu22_04

# Launch with ZMQ Remote API enabled
./coppeliaSim.sh -GzmqRemoteApi.rpcPort=23000

# Install Python client
pip install coppeliasim-zmqremoteapi-client
```

### 2.2 AETHER Scene Templates (.ttt files)

AETHER ships with ready-made scenes:
- `sim/coppeliasim/turtlebot3.ttt` — TurtleBot3 Waffle
- `sim/coppeliasim/arm_6dof.ttt` — 6-DOF Robotic Arm  
- `sim/coppeliasim/warehouse.ttt` — Warehouse navigation
- `sim/coppeliasim/maze.ttt` — Maze solving challenge
- `sim/coppeliasim/eyrc_arena.ttt` — EYRC-style arena

### 2.3 AI Scene Generator

```python
# core/tools/sim/coppeliasim_ai_scene.py
SCENE_GEN_PROMPT = """
Generate CoppeliaSim Lua code to create a simulation scene.
Use these API calls:
- sim.createPrimitive(type, size, options) — create shapes
- sim.setObjectPosition(handle, refHandle, pos) — set position [x,y,z]
- sim.setObjectAlias(handle, name) — name the object
- sim.setShapeColor(handle, nil, 1, [r,g,b]) — set color
- sim.importShape(0, path, 0) — import .obj mesh

Scene to create: {description}

Return ONLY Lua code inside a function called createScene():
```lua
function createScene()
    -- your code here
end
createScene()
```
"""
```

### 2.4 Robot Control Example

```python
# Full differential drive control via CoppeliaSim
async def drive_differential(sim_adapter, left_vel: float, right_vel: float):
    """Drive a differential drive robot in simulation"""
    await sim_adapter.set_actuator("LeftMotor", left_vel)
    await sim_adapter.set_actuator("RightMotor", right_vel)

# Read LiDAR (2D scan)
async def get_lidar_scan(sim_adapter) -> list[float]:
    data = await sim_adapter.get_sensor("LidarSensor")
    return data.distances  # array of distances in meters
```

---

## 3. Gazebo Harmonic

### 3.1 Installation

```bash
# ROS2 Humble + Gazebo Harmonic
sudo apt install -y ros-humble-ros-gz-sim ros-humble-ros-gz-bridge
sudo apt install -y ros-humble-turtlebot3*
sudo apt install -y ros-humble-nav2-bringup ros-humble-slam-toolbox

# Set TurtleBot3 model
echo "export TURTLEBOT3_MODEL=waffle" >> ~/.bashrc
source ~/.bashrc
```

### 3.2 AETHER Gazebo Adapter

```python
# core/tools/sim/gazebo_adapter.py
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan, Image
from nav_msgs.msg import Odometry

class GazeboAdapter(SimulatorAdapter):
    def __init__(self):
        rclpy.init()
        self.node = Node("aether_gazebo")
        
        # Publishers
        self.cmd_vel_pub = self.node.create_publisher(
            Twist, "/cmd_vel", 10
        )
        
        # Subscribers
        self.lidar_data = None
        self.node.create_subscription(
            LaserScan, "/scan", self._lidar_cb, 10
        )
        self.odom_data = None
        self.node.create_subscription(
            Odometry, "/odom", self._odom_cb, 10
        )
    
    async def set_actuator(self, name: str, value: float):
        if name == "linear_x":
            msg = Twist()
            msg.linear.x = value
            self.cmd_vel_pub.publish(msg)
    
    def _lidar_cb(self, msg: LaserScan):
        self.lidar_data = msg.ranges
    
    def _odom_cb(self, msg: Odometry):
        self.odom_data = msg
```

### 3.3 AI-Generated Launch Files

```python
LAUNCH_GEN_PROMPT = """
Generate a ROS2 Python launch file for: {description}

Available packages: {packages}
Robot model: {robot_model}
World file: {world_file}

Use ros2 launch Python API format.
Include: gazebo, robot_state_publisher, nav2_bringup.
Return ONLY the Python launch file code.
"""
```

---

## 4. Webots

### 4.1 Installation

```bash
# Ubuntu 22.04
wget -qO- https://cyberbotics.com/Cyberbotics.asc | sudo apt-key add -
sudo apt-add-repository "deb https://dl.cyberbotics.com/apt/ubuntu focal universe"
sudo apt install -y webots

# Python API
pip install webots-controller
```

### 4.2 AETHER Webots Adapter

```python
# core/tools/sim/webots_adapter.py
from controller import Robot, Motor, DistanceSensor, Camera

class WebotsAdapter(SimulatorAdapter):
    def __init__(self, time_step: int = 64):
        self.robot = Robot()
        self.time_step = time_step
        self.motors = {}
        self.sensors = {}
    
    async def connect(self):
        # Auto-discover motors and sensors
        for device_name in self.robot.getDevice_names():
            device = self.robot.getDevice(device_name)
            if isinstance(device, Motor):
                self.motors[device_name] = device
                device.setPosition(float('inf'))
                device.setVelocity(0.0)
            elif isinstance(device, DistanceSensor):
                self.sensors[device_name] = device
                device.enable(self.time_step)
    
    async def step(self, dt: float = None):
        self.robot.step(self.time_step)
```

---

## 5. PyBullet (Fastest — For RL Training)

### 5.1 Installation

```bash
pip install pybullet
```

### 5.2 AETHER PyBullet Adapter

```python
# core/tools/sim/pybullet_adapter.py
import pybullet as p
import pybullet_data
import asyncio
import numpy as np

class PyBulletAdapter(SimulatorAdapter):
    def __init__(self, gui: bool = True):
        self.gui = gui
        self.physics_client = None
        self.robot_id = None
    
    async def connect(self):
        mode = p.GUI if self.gui else p.DIRECT
        self.physics_client = p.connect(mode)
        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(0, 0, -9.81)
        p.loadURDF("plane.urdf")
    
    async def load_scene(self, scene: str):
        """Load URDF robot model"""
        self.robot_id = p.loadURDF(
            scene,
            basePosition=[0, 0, 0.1],
            useFixedBase=False,
        )
    
    async def step(self, dt: float = 1/240):
        p.stepSimulation()
        await asyncio.sleep(dt)
    
    async def get_sensor(self, name: str) -> dict:
        """Get joint state as sensor reading"""
        joint_states = p.getJointStates(
            self.robot_id,
            range(p.getNumJoints(self.robot_id))
        )
        return {"joint_positions": [s[0] for s in joint_states]}
    
    async def apply_force(self, link_idx: int, force: list, pos: list):
        p.applyExternalForce(
            self.robot_id, link_idx,
            force, pos, p.WORLD_FRAME
        )
```

---

## 6. Simulation Factory (Unified Interface)

```python
# core/tools/sim/factory.py
from enum import Enum

class SimEngine(Enum):
    COPPELIASIM = "coppeliasim"
    GAZEBO = "gazebo"
    WEBOTS = "webots"
    PYBULLET = "pybullet"

def get_simulator(engine: SimEngine, config: dict) -> SimulatorAdapter:
    """Factory — returns the right adapter based on config"""
    adapters = {
        SimEngine.COPPELIASIM: lambda: CoppeliaSimAdapter(
            host=config.get("host", "localhost"),
            port=config.get("port", 23000),
        ),
        SimEngine.GAZEBO: lambda: GazeboAdapter(),
        SimEngine.WEBOTS: lambda: WebotsAdapter(
            time_step=config.get("time_step", 64)
        ),
        SimEngine.PYBULLET: lambda: PyBulletAdapter(
            gui=config.get("gui", True)
        ),
    }
    return adapters[engine]()
```

---

## 7. Real-Time Visualization

### 7.1 RViz2 Auto-Config

```python
# core/tools/sim/rviz_config.py
RVIZ_CONFIG_TEMPLATE = """
Panels:
  - Class: rviz_common/Displays
  - Class: rviz_common/Views
Global Options:
  Fixed Frame: map
Displays:
  - Class: rviz_default_plugins/LaserScan
    Topic: /scan
    Color: {r: 1.0, g: 0.0, b: 0.0, a: 1.0}
  - Class: rviz_default_plugins/Map
    Topic: /map
  - Class: rviz_default_plugins/Path
    Topic: /plan
    Color: {r: 0.0, g: 1.0, b: 0.0, a: 1.0}
  - Class: rviz_default_plugins/Odometry
    Topic: /odom
"""

async def launch_rviz_with_config(config_str: str):
    import tempfile, subprocess
    with tempfile.NamedTemporaryFile(suffix=".rviz", mode="w", delete=False) as f:
        f.write(config_str)
        rviz_path = f.name
    subprocess.Popen(["rviz2", "-d", rviz_path])
```

### 7.2 Sim Screenshot via oneshot.zip Integration

```python
# core/tools/oneshot_vision.py
import subprocess
import httpx

class OneShotVisionTool:
    """
    Integrates oneshot.zip — captures sim viewport,
    feeds to vision LLM for environment analysis
    """
    
    async def capture_and_analyze(self, llm, context: str) -> str:
        """
        Triggered when SENTINEL needs visual analysis.
        User captures screenshot with Ctrl+Shift+S in CoppeliaSim.
        AETHER reads it via oneshot curl command.
        """
        # Read pending screenshots from oneshot local server
        screenshot_path = await self._fetch_from_oneshot()
        
        # Encode and send to vision LLM
        with open(screenshot_path, "rb") as f:
            img_b64 = __import__("base64").b64encode(f.read()).decode()
        
        response = await llm.vision_complete(
            prompt=f"Analyze this robot simulation screenshot. Context: {context}. "
                   f"Identify: obstacles, robot position, navigation issues.",
            image_b64=img_b64,
        )
        return response
    
    async def _fetch_from_oneshot(self) -> str:
        """Fetch screenshot from oneshot.zip local server"""
        async with httpx.AsyncClient() as client:
            r = await client.get("http://localhost:9853/latest")
            # Returns curl command, we execute it
            curl_cmd = r.text.strip()
            result = subprocess.run(curl_cmd, shell=True, capture_output=True)
            return "/tmp/aether_shot.png"
```

---

## 8. Simulation Scene Library

### Pre-built EYRC-relevant scenes:

| Scene | File | Description | Robots |
|-------|------|-------------|--------|
| Maze Navigation | `maze_3x3.ttt` | 3x3 grid maze | Any wheeled |
| Warehouse Logistics | `warehouse.ttt` | AMR-style picking | Diff drive |
| Agricultural Field | `field_survey.ttt` | Crop row navigation | Rover |
| Stair Climbing | `stairs.ttt` | Step detection + climb | Legged |
| Multi-robot Swarm | `swarm_5bot.ttt` | 5-robot coordination | Diff drive |
| Arm Pick & Place | `arm_workbench.ttt` | Object manipulation | 6-DOF Arm |

### AI Scene Generation from text:
```
> aether sim generate "indoor office with 4 rooms, 2 doors, tables as obstacles"
  → ORACLE plans scene requirements
  → HERALD generates Lua scene script  
  → CoppeliaSim loads scene
  → SENTINEL validates: "Scene has 4 rooms ✅ 2 doors ✅ obstacles ✅"
```

---

*AETHER Simulation Guide v1.0 | Supports CoppeliaSim, Gazebo, Webots, PyBullet*
