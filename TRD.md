# AETHER — Technical Requirements Document (TRD)
**Version**: 1.0.0  
**Status**: Active  
**Stack**: Rust + Python + ROS2 + OpenRouter

---

## 1. Technology Stack

### 1.1 Layer Overview

```
┌─────────────────────────────────────────────────────┐
│  PRESENTATION LAYER                                 │
│  Rust 1.75+ │ Ratatui 0.26 │ Tokio async runtime   │
├─────────────────────────────────────────────────────┤
│  IPC / TRANSPORT LAYER                              │
│  Unix Domain Sockets │ gRPC (tonic) │ MessagePack   │
├─────────────────────────────────────────────────────┤
│  ORCHESTRATION LAYER                                │
│  Python 3.11+ │ FastAPI │ asyncio │ Pydantic v2     │
├─────────────────────────────────────────────────────┤
│  AGENT LAYER                                        │
│  LangChain │ LangGraph │ OpenRouter API             │
├─────────────────────────────────────────────────────┤
│  TOOL LAYER                                         │
│  rclpy │ ZeroMQ │ pyserial │ esptool │ avrdude      │
├─────────────────────────────────────────────────────┤
│  MEMORY LAYER                                       │
│  ChromaDB │ FAISS │ SQLite (persistent)             │
├─────────────────────────────────────────────────────┤
│  HARDWARE / SIM LAYER                               │
│  ROS2 Humble │ CoppeliaSim 4.6 │ Gazebo Harmonic   │
└─────────────────────────────────────────────────────┘
```

---

## 2. Rust CLI — Technical Specification

### 2.1 Dependencies (Cargo.toml)

```toml
[package]
name = "aether"
version = "1.0.0"
edition = "2021"

[dependencies]
# TUI Framework
ratatui = "0.26"
crossterm = "0.27"

# Async Runtime
tokio = { version = "1.35", features = ["full"] }

# IPC with Python backend
tonic = "0.11"        # gRPC client
prost = "0.12"        # protobuf
tokio-stream = "0.1"

# Config
toml = "0.8"
serde = { version = "1.0", features = ["derive"] }
serde_json = "1.0"

# CLI args
clap = { version = "4.4", features = ["derive"] }

# Logging
tracing = "0.1"
tracing-subscriber = "0.3"

# Utilities
uuid = { version = "1.6", features = ["v4"] }
chrono = "0.4"
anyhow = "1.0"
thiserror = "1.0"

[build-dependencies]
tonic-build = "0.11"
```

### 2.2 Module Structure

```
cli/src/
├── main.rs              # Entry point, runtime setup
├── app.rs               # App state, event loop
├── ipc/
│   ├── mod.rs
│   ├── client.rs        # gRPC client to Python core
│   └── proto/           # .proto definitions
├── ui/
│   ├── mod.rs
│   ├── dashboard.rs     # Main layout composer
│   ├── panels/
│   │   ├── agent_status.rs   # Agent health/progress widgets
│   │   ├── task_tree.rs      # Collapsible task plan tree
│   │   ├── log_stream.rs     # Real-time log viewer
│   │   ├── sensor_bar.rs     # Sensor telemetry bar
│   │   └── input_box.rs      # Natural language input
│   └── styles.rs        # Color themes, styles
├── events/
│   ├── mod.rs
│   ├── keyboard.rs      # Key bindings
│   └── backend.rs       # Events from Python backend
└── config/
    ├── mod.rs
    └── settings.rs      # ~/.config/aether/config.toml
```

### 2.3 Key Boilerplate — Main App Loop

```rust
// cli/src/main.rs
use ratatui::{backend::CrosstermBackend, Terminal};
use crossterm::{
    execute,
    terminal::{disable_raw_mode, enable_raw_mode, EnterAlternateScreen, LeaveAlternateScreen},
};
use std::io;

mod app;
mod ui;
mod ipc;
mod events;
mod config;

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    // Setup terminal
    enable_raw_mode()?;
    let mut stdout = io::stdout();
    execute!(stdout, EnterAlternateScreen)?;
    let backend = CrosstermBackend::new(stdout);
    let mut terminal = Terminal::new(backend)?;

    // Connect to Python core via gRPC
    let ipc_client = ipc::client::AetherClient::connect("http://[::1]:50051").await?;

    // Initialize app state
    let mut app = app::App::new(ipc_client);

    // Main render loop
    let result = app.run(&mut terminal).await;

    // Restore terminal
    disable_raw_mode()?;
    execute!(terminal.backend_mut(), LeaveAlternateScreen)?;
    terminal.show_cursor()?;

    result
}
```

```rust
// cli/src/ui/dashboard.rs
use ratatui::{
    layout::{Constraint, Direction, Layout, Rect},
    Frame,
};
use crate::app::App;

pub fn render(f: &mut Frame, app: &App) {
    let chunks = Layout::default()
        .direction(Direction::Vertical)
        .constraints([
            Constraint::Length(3),   // Header bar
            Constraint::Min(0),      // Main content
            Constraint::Length(5),   // Sensor telemetry
            Constraint::Length(3),   // Input box
        ])
        .split(f.size());

    // Horizontal split for main content
    let main_chunks = Layout::default()
        .direction(Direction::Horizontal)
        .constraints([
            Constraint::Percentage(20),  // Agent status
            Constraint::Percentage(40),  // Task tree
            Constraint::Percentage(40),  // Log stream
        ])
        .split(chunks[1]);

    super::panels::header::render(f, app, chunks[0]);
    super::panels::agent_status::render(f, app, main_chunks[0]);
    super::panels::task_tree::render(f, app, main_chunks[1]);
    super::panels::log_stream::render(f, app, main_chunks[2]);
    super::panels::sensor_bar::render(f, app, chunks[2]);
    super::panels::input_box::render(f, app, chunks[3]);
}
```

---

## 3. Python Core — Technical Specification

### 3.1 Dependencies (requirements.txt)

```
# Web Framework
fastapi==0.109.0
uvicorn[standard]==0.27.0
grpcio==1.60.0
grpcio-tools==1.60.0

# Agent Framework
langchain==0.1.0
langchain-community==0.0.12
langgraph==0.0.26
langchain-openai==0.0.5  # works with OpenRouter

# LLM
openai==1.7.0  # OpenRouter is OpenAI-compatible
httpx==0.26.0

# Memory
chromadb==0.4.22
faiss-cpu==1.7.4
sentence-transformers==2.3.1

# ROS2 (installed via apt, not pip)
# rclpy  # sudo apt install ros-humble-rclpy

# Simulation
coppeliasim-zmqremoteapi-client==2.0.2  # CoppeliaSim ZMQ
pyzmq==25.1.2
pybullet==3.2.6

# Hardware
pyserial==3.5
esptool==4.7.0
# avrdude via system package

# Utilities
pydantic==2.5.0
python-dotenv==1.0.0
structlog==24.1.0
rich==13.7.0
asyncio-mqtt==0.16.2
```

### 3.2 OpenRouter LLM Client

```python
# core/llm/openrouter_client.py
from openai import AsyncOpenAI
from typing import AsyncGenerator
import os

class OpenRouterClient:
    """OpenRouter API client — compatible with OpenAI SDK"""
    
    FREE_MODELS = {
        "reasoning": "deepseek/deepseek-r1:free",
        "codegen": "qwen/qwen-2.5-72b-instruct:free",
        "analysis": "google/gemini-2.0-flash-exp:free",
        "navigation": "meta-llama/llama-3.3-70b-instruct:free",
        "fast": "google/gemini-2.0-flash-exp:free",
    }
    
    def __init__(self):
        self.client = AsyncOpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.environ["OPENROUTER_API_KEY"],
            default_headers={
                "HTTP-Referer": "https://github.com/YOUR_USERNAME/aether",
                "X-Title": "AETHER Robotics Agent OS",
            }
        )
    
    async def complete(
        self,
        task_type: str,
        messages: list[dict],
        temperature: float = 0.1,
        max_tokens: int = 4096,
    ) -> str:
        model = self.FREE_MODELS.get(task_type, self.FREE_MODELS["fast"])
        
        response = await self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content
    
    async def stream(
        self,
        task_type: str,
        messages: list[dict],
    ) -> AsyncGenerator[str, None]:
        model = self.FREE_MODELS.get(task_type, self.FREE_MODELS["fast"])
        
        async with self.client.chat.completions.stream(
            model=model,
            messages=messages,
        ) as stream:
            async for text in stream.text_stream:
                yield text
```

### 3.3 ORACLE Planning Agent

```python
# core/agents/oracle.py
from langchain.prompts import ChatPromptTemplate
from core.llm.openrouter_client import OpenRouterClient
import json

ORACLE_SYSTEM = """
You are ORACLE, a robotics task planning agent for the AETHER system.

Given a natural language task description and robot context, decompose the task into
ordered, atomic subtasks. Each subtask must specify:
- What hardware/software is needed
- Dependencies on other subtasks
- Estimated duration
- Risk level (safe/caution/dangerous)

Robot context will be provided in the user message.

ALWAYS respond with valid JSON. No markdown, no explanation, ONLY JSON.

Output format:
{
  "task_id": "uuid",
  "goal": "natural language goal",
  "risk_assessment": "low|medium|high",
  "subtasks": [
    {
      "id": int,
      "name": "snake_case_name",
      "description": "human readable",
      "type": "ros_node|ros_launch|firmware|simulation|navigation|sensor|utility",
      "depends_on": [int],
      "estimated_duration": "Xs",
      "hardware_required": ["lidar", "motor", ...],
      "ros_packages": ["nav2", "slam_toolbox", ...],
      "risk": "safe|caution|dangerous",
      "can_simulate": true
    }
  ]
}
"""

class OracleAgent:
    def __init__(self, llm: OpenRouterClient):
        self.llm = llm
    
    async def plan(self, task: str, robot_context: dict) -> dict:
        messages = [
            {"role": "system", "content": ORACLE_SYSTEM},
            {"role": "user", "content": f"""
Task: {task}

Robot Context:
- Type: {robot_context.get('type', 'differential_drive')}
- Sensors: {robot_context.get('sensors', [])}
- Actuators: {robot_context.get('actuators', [])}
- Environment: {robot_context.get('environment', 'indoor')}
- Simulation: {robot_context.get('simulator', 'coppeliasim')}
- ROS Version: {robot_context.get('ros_version', 'humble')}
"""}
        ]
        
        response = await self.llm.complete("reasoning", messages, temperature=0.0)
        return json.loads(response)
```

### 3.4 HERALD Code Generation Agent

```python
# core/agents/herald.py
from core.llm.openrouter_client import OpenRouterClient
from pathlib import Path
import subprocess
import tempfile

HERALD_ROS2_SYSTEM = """
You are HERALD, a robotics code generation agent. Generate production-quality ROS2 code.

Rules:
1. Use rclpy for Python nodes
2. Follow ROS2 Humble conventions
3. Include proper error handling
4. Add type hints throughout
5. Include a working main() function
6. Generate complete, runnable files

When generating launch files, use Python launch format (not XML).
When generating nodes, make them lifecycle-aware when appropriate.
"""

HERALD_FIRMWARE_SYSTEM = """
You are HERALD, generating embedded firmware for robotics.

Rules:
1. Arduino: Use standard Arduino library only
2. ESP32: Use Arduino-ESP32 framework
3. STM32: Use HAL library (STM32CubeIDE compatible)
4. Include #include statements
5. Add comments for hardware pin assignments
6. Include safety checks (watchdog, bounds checking)
7. Return ONLY the complete code file, no explanation
"""

class HeraldAgent:
    def __init__(self, llm: OpenRouterClient):
        self.llm = llm
        self.workspace = Path("/tmp/aether_workspace")
        self.workspace.mkdir(exist_ok=True)
    
    async def generate_ros2_node(self, spec: dict) -> Path:
        messages = [
            {"role": "system", "content": HERALD_ROS2_SYSTEM},
            {"role": "user", "content": f"""
Generate a complete ROS2 node for: {spec['description']}

Node name: {spec['name']}
Subscribers: {spec.get('subscribers', [])}
Publishers: {spec.get('publishers', [])}
Services: {spec.get('services', [])}
Parameters: {spec.get('parameters', [])}
"""}
        ]
        
        code = await self.llm.complete("codegen", messages)
        
        node_path = self.workspace / f"{spec['name']}.py"
        node_path.write_text(code)
        return node_path
    
    async def generate_firmware(self, spec: dict) -> Path:
        platform = spec.get("platform", "arduino")
        system = HERALD_FIRMWARE_SYSTEM
        
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": f"""
Platform: {platform}
Task: {spec['description']}
Pins: {spec.get('pins', {})}
Communication: {spec.get('comm', 'serial')}
Baud rate: {spec.get('baud', 115200)}
"""}
        ]
        
        code = await self.llm.complete("codegen", messages)
        
        ext = ".ino" if platform in ["arduino", "esp32_arduino"] else ".c"
        fw_path = self.workspace / f"{spec['name']}{ext}"
        fw_path.write_text(code)
        return fw_path
```

### 3.5 CoppeliaSim Integration

```python
# core/tools/sim/coppeliasim.py
from coppeliasim_zmqremoteapi_client import RemoteAPIClient
import asyncio

class CoppeliaSimAdapter:
    """
    AI-driven CoppeliaSim control adapter
    Connects via ZMQ Remote API (CoppeliaSim 4.4+)
    """
    
    def __init__(self, host: str = "localhost", port: int = 23000):
        self.host = host
        self.port = port
        self.client = None
        self.sim = None
    
    async def connect(self):
        loop = asyncio.get_event_loop()
        self.client = await loop.run_in_executor(
            None, lambda: RemoteAPIClient(self.host, self.port)
        )
        self.sim = self.client.require('sim')
        self.sim.startSimulation()
        print("✅ CoppeliaSim connected")
    
    async def load_scene(self, scene_path: str):
        """Load a .ttt scene file"""
        self.sim.loadScene(scene_path)
    
    async def get_object_handle(self, name: str) -> int:
        return self.sim.getObject(name)
    
    async def set_joint_velocity(self, joint_name: str, velocity: float):
        handle = await self.get_object_handle(joint_name)
        self.sim.setJointTargetVelocity(handle, velocity)
    
    async def get_sensor_data(self, sensor_name: str) -> dict:
        handle = await self.get_object_handle(sensor_name)
        result = self.sim.readProximitySensor(handle)
        return {
            "detected": result[0],
            "distance": result[1],
            "point": result[2],
        }
    
    async def get_camera_frame(self, camera_name: str) -> bytes:
        handle = await self.get_object_handle(camera_name)
        img, resolution = self.sim.getVisionSensorImg(handle)
        return img, resolution
    
    async def generate_scene_from_description(self, description: str, llm) -> str:
        """AI generates Lua simulation script from description"""
        messages = [
            {"role": "system", "content": """Generate a CoppeliaSim Lua scene setup script.
Use sim.createPrimitive() for shapes, sim.setObjectPosition() for placement.
Return ONLY Lua code, no explanation."""},
            {"role": "user", "content": f"Create a scene: {description}"}
        ]
        lua_code = await llm.complete("codegen", messages)
        # Execute the script
        self.sim.executeScript(lua_code)
        return lua_code
```

### 3.6 Hardware Flash Pipeline

```python
# core/tools/hw/flash_pipeline.py
import subprocess
import serial
import asyncio
from pathlib import Path

class HardwareFlashPipeline:
    """
    Universal hardware flash pipeline
    Supports: Arduino, ESP32, STM32, Raspberry Pi
    """
    
    FLASH_COMMANDS = {
        "arduino_uno": "avrdude -p m328p -c arduino -P {port} -b 115200 -U flash:w:{hex}:i",
        "arduino_mega": "avrdude -p m2560 -c wiring -P {port} -b 115200 -U flash:w:{hex}:i",
        "arduino_nano": "avrdude -p m328p -c arduino -P {port} -b 57600 -U flash:w:{hex}:i",
        "esp32": "esptool.py --chip esp32 --port {port} --baud 921600 write_flash -z 0x1000 {bin}",
        "esp8266": "esptool.py --chip esp8266 --port {port} --baud 460800 write_flash 0x00000 {bin}",
        "stm32": "st-flash write {bin} 0x8000000",
        "rp2040": "picotool load -f {uf2}",
    }
    
    async def flash(self, platform: str, port: str, firmware_path: Path) -> bool:
        cmd_template = self.FLASH_COMMANDS.get(platform)
        if not cmd_template:
            raise ValueError(f"Unsupported platform: {platform}")
        
        cmd = cmd_template.format(
            port=port,
            hex=firmware_path,
            bin=firmware_path,
            uf2=firmware_path,
        )
        
        proc = await asyncio.create_subprocess_shell(
            cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        
        if proc.returncode == 0:
            print(f"✅ Flash successful: {platform}")
            return True
        else:
            print(f"❌ Flash failed: {stderr.decode()}")
            return False
    
    async def monitor_serial(self, port: str, baud: int = 115200):
        """Stream serial output to AETHER log panel"""
        ser = serial.Serial(port, baud, timeout=1)
        try:
            while True:
                if ser.in_waiting:
                    line = ser.readline().decode('utf-8', errors='replace').strip()
                    yield f"[SERIAL] {line}"
                await asyncio.sleep(0.01)
        finally:
            ser.close()
```

---

## 4. gRPC Protocol Definition

```protobuf
// proto/aether.proto
syntax = "proto3";
package aether;

service AetherCore {
  rpc SubmitTask (TaskRequest) returns (stream TaskEvent) {}
  rpc GetAgentStatus (Empty) returns (AgentStatusResponse) {}
  rpc GetSensorData (SensorRequest) returns (SensorData) {}
  rpc CancelTask (CancelRequest) returns (AckResponse) {}
}

message TaskRequest {
  string task_id = 1;
  string description = 2;
  string robot_type = 3;
  string simulator = 4;
  repeated string sensors = 5;
}

message TaskEvent {
  string task_id = 1;
  string agent = 2;          // oracle|herald|sentinel|navigator
  string event_type = 3;     // plan|code|exec|error|complete
  string payload = 4;        // JSON string
  int64 timestamp_ms = 5;
  string log_level = 6;      // info|warn|error|debug
}

message AgentStatusResponse {
  message AgentInfo {
    string name = 1;
    string status = 2;       // idle|thinking|executing|error
    float progress = 3;
    string current_task = 4;
  }
  repeated AgentInfo agents = 1;
}

message SensorData {
  string sensor_type = 1;
  bytes data = 2;
  int64 timestamp_ms = 3;
}

message Empty {}
message CancelRequest { string task_id = 1; }
message AckResponse { bool success = 1; string message = 2; }
message SensorRequest { string sensor_name = 1; }
```

---

## 5. Memory Architecture

```python
# core/memory/robot_memory.py
import chromadb
from sentence_transformers import SentenceTransformer

class RobotMemory:
    """
    Multi-layer robot memory system:
    - Episodic: past task executions
    - Semantic: robot specs, environment maps
    - Procedural: successful code patterns
    - Spatial: map/position history
    """
    
    def __init__(self, persist_dir: str = "~/.aether/memory"):
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.encoder = SentenceTransformer("all-MiniLM-L6-v2")  # tiny, fast
        
        # Collections
        self.episodic = self.client.get_or_create_collection("episodic")
        self.semantic = self.client.get_or_create_collection("semantic")
        self.procedural = self.client.get_or_create_collection("procedural")
        self.spatial = self.client.get_or_create_collection("spatial")
    
    async def store_execution(self, task: str, code: str, outcome: str):
        """Remember what worked (and what didn't)"""
        embedding = self.encoder.encode(task).tolist()
        self.procedural.add(
            documents=[code],
            embeddings=[embedding],
            metadatas=[{"task": task, "outcome": outcome}],
            ids=[f"proc_{hash(task+code)}"]
        )
    
    async def recall_similar(self, task: str, n: int = 3) -> list[dict]:
        """Find similar past executions"""
        embedding = self.encoder.encode(task).tolist()
        results = self.procedural.query(
            query_embeddings=[embedding],
            n_results=n,
        )
        return results
```

---

## 6. Environment Setup

### 6.1 System Requirements

```bash
# Ubuntu 22.04 LTS (recommended)
sudo apt update && sudo apt install -y \
  curl build-essential git \
  python3.11 python3.11-venv python3-pip \
  ros-humble-desktop ros-humble-nav2-bringup \
  ros-humble-slam-toolbox \
  avrdude stlink-tools \
  coppeliasim  # manual install from official site

# Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source ~/.cargo/env

# Python venv
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# ESPTool
pip install esptool

# CoppeliaSim ZMQ API
pip install coppeliasim-zmqremoteapi-client
```

### 6.2 Configuration File

```toml
# ~/.config/aether/config.toml
[core]
host = "localhost"
grpc_port = 50051

[llm]
openrouter_api_key = "sk-or-..."
default_model_type = "fast"
max_retries = 3
timeout_seconds = 30

[robot]
type = "turtlebot3_waffle"
ros_version = "humble"
default_simulator = "coppeliasim"

[simulators]
coppeliasim_host = "localhost"
coppeliasim_port = 23000
gazebo_world = "turtlebot3_world"

[hardware]
default_port = "/dev/ttyUSB0"
default_baud = 115200
dry_run = false  # set true to prevent actual flashing

[memory]
persist_dir = "~/.aether/memory"
embedding_model = "all-MiniLM-L6-v2"
```

---

*AETHER TRD v1.0 | Technical Blueprint for S+ Tier EYRC Project*
