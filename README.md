# ⚡ AETHER
### AI Embedded Terminal for Hardware Engineering & Robotics
> **Claude Code — but for ROS, Robotics, and Embedded Systems**

```
 █████╗ ███████╗████████╗██╗  ██╗███████╗██████╗ 
██╔══██╗██╔════╝╚══██╔══╝██║  ██║██╔════╝██╔══██╗
███████║█████╗     ██║   ███████║█████╗  ██████╔╝
██╔══██║██╔══╝     ██║   ██╔══██║██╔══╝  ██╔══██╗
██║  ██║███████╗   ██║   ██║  ██║███████╗██║  ██║
╚═╝  ╚═╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
AI Embedded Terminal for Hardware Engineering & Robotics
```

[![Rust](https://img.shields.io/badge/Rust-1.75+-CE422B?logo=rust)](https://rust-lang.org)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python)](https://python.org)
[![ROS2](https://img.shields.io/badge/ROS2-Humble%2FIron-22314E?logo=ros)](https://ros.org)
[![OpenRouter](https://img.shields.io/badge/LLM-OpenRouter%20Free-6C47FF)](https://openrouter.ai)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![EYRC](https://img.shields.io/badge/Built%20For-EYRC%202025-FF6B35)](https://eyrc.org)

---

![AETHER Dashboard](Aether.png)

---

## 🎯 What is AETHER?

AETHER is an **open-source AI Agent OS** for robotics — a terminal-native system where you describe what you want your robot to do in plain English, and a multi-agent AI pipeline converts it into:

- ✅ ROS2 commands & launch files
- ✅ Simulation scenes in CoppeliaSim / Gazebo / Webots
- ✅ Microcontroller firmware (Arduino, STM32, ESP32)
- ✅ Navigation plans & sensor fusion logic
- ✅ Self-correcting, self-healing execution loops

**Think**: _"Go to the charging station and avoid obstacles"_ → AETHER plans, codes, simulates, flashes, and monitors — all from one Rust-powered terminal.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    AETHER CLI  (Rust + Ratatui)                 │
│   ┌────────────┐  ┌──────────────┐  ┌───────────────────────┐   │
│   │  Dashboard │  │  Task Input  │  │   Log / Trace Stream  │   │
│   │  (TUI)     │  │  (NL → Plan) │  │   (Real-time)         │   │
│   └────────────┘  └──────────────┘  └───────────────────────┘   │
└───────────────────────────┬─────────────────────────────────────┘
                            │ IPC (Unix Socket / gRPC)
┌───────────────────────────▼─────────────────────────────────────┐
│                 AETHER CORE  (Python FastAPI)                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                  Agent Orchestrator                      │   │  
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐   │   │
│  │  │  ORACLE  │  │  HERALD  │  │SENTINEL  │  │NAVIGATOR│   │   │
│  │  │ Planner  │→ │ Executor │→ │ Critic   │→ │ NavAgent│   │   │
│  │  └──────────┘  └──────────┘  └──────────┘  └─────────┘   │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                     Tool Layer                           │   │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐   │   │
│  │  │ROS Bridge│  │Sim Engine│  │HW Drivers│  │FS / API │   │   │
│  │  │(ros2cli) │  │(CopSim/  │  │(Arduino/ │  │(Oneshot/│   │   │
│  │  │          │  │ Gazebo)  │  │STM32/ESP)│  │ Rivet)  │   │   │
│  │  └──────────┘  └──────────┘  └──────────┘  └─────────┘   │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Memory Layer (ChromaDB + FAISS)             │   │
│  │     Episodic │ Semantic │ Procedural │ Spatial Maps      │   │
│  └──────────────────────────────────────────────────────────┘   │
└───────────────────────────┬─────────────────────────────────────┘
                            │ OpenRouter API
┌───────────────────────────▼─────────────────────────────────────┐
│              FREE LLM Layer (via OpenRouter)                    │
│   Gemini Flash Exp │ Llama 3.1 70B │ Qwen 2.5 72B │ Deepseek R1 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🤖 The Multi-Agent Pipeline

| Agent | Role | Model Used | Trigger |
|-------|------|-----------|---------|
| **ORACLE** | Task decomposition & planning | `deepseek/deepseek-r1:free` | Every new user prompt |
| **HERALD** | Code generation & command execution | `qwen/qwen-2.5-72b-instruct:free` | After ORACLE produces a plan |
| **SENTINEL** | Validation, error analysis, self-correction | `google/gemini-2.0-flash-exp:free` | After every HERALD execution |
| **NAVIGATOR** | Path planning, SLAM, obstacle avoidance | `meta-llama/llama-3.3-70b-instruct:free` | During navigation tasks |
| **SENSOR** | Sensor data fusion & interpretation | `google/gemini-2.0-flash-exp:free` | Continuous background loop |

---

## 🎮 Simulation Engines Supported

| Engine | Status | Protocol | Language |
|--------|--------|----------|----------|
| **CoppeliaSim (V-REP)** | ✅ Full | ZMQ RemoteAPI | Python/C++ |
| **Gazebo Harmonic** | ✅ Full | ROS2 Topics | Python/C++ |
| **Gazebo Classic** | ✅ Full | ROS Topics | Python/C++ |
| **Webots** | ✅ Full | TCP Socket | Python/C++ |
| **PyBullet** | ✅ Full | Native Python | Python |
| **MuJoCo** | 🔄 Beta | Python API | Python |
| **RViz2** | ✅ Full | ROS2 TF | Python |
| **Isaac Sim** | 🔄 Planned | Python API | Python |

---

## 🔌 Hardware Support

| Platform | Flash Method | Protocol | Driver Status |
|----------|-------------|----------|--------------|
| **Arduino Uno/Mega/Nano** | avrdude | Serial/UART | ✅ Stable |
| **ESP32 / ESP8266** | esptool.py | WiFi/Serial | ✅ Stable |
| **STM32 (all variants)** | st-flash | SWD/UART | ✅ Stable |
| **Raspberry Pi 4/5** | SSH + rsync | Ethernet/WiFi | ✅ Stable |
| **Jetson Nano/Orin** | SSH + rsync | Ethernet | ✅ Stable |
| **BeagleBone Black** | SSH | Ethernet | 🔄 Beta |
| **RP2040 (Pico)** | picotool | USB | ✅ Stable |
| **STM32F4 Discovery** | OpenOCD | SWD | ✅ Stable |

---

## 🚀 Quick Start

```bash
# Clone
git clone https://github.com/Mohitsharma-2007/AETHER.git
cd AETHER

# Install Rust CLI
cargo build --release
./target/release/aether --help

# Setup Python core
cd core && pip install -r requirements.txt

# Configure
cp .env.example .env
# Add your OpenRouter API key (free tier works!)

# Launch
./target/release/aether launch
```

---

## 📁 Repository Structure

```
aether/
├── cli/                    # Rust TUI (Ratatui)
│   ├── src/
│   │   ├── main.rs
│   │   ├── ui/             # Dashboard, panels, widgets
│   │   ├── ipc/            # gRPC/socket to Python core
│   │   └── config/         # Settings management
│   └── Cargo.toml
├── core/                   # Python Agent Backend
│   ├── agents/             # ORACLE, HERALD, SENTINEL, NAVIGATOR, SENSOR
│   ├── tools/              # ROS bridge, sim adapters, HW drivers
│   ├── memory/             # ChromaDB vector store
│   ├── llm/                # OpenRouter client, model routing
│   └── api/                # FastAPI server (gRPC)
├── sim/                    # Simulation configs
│   ├── coppeliasim/        # .ttt scene files
│   ├── gazebo/             # SDF/URDF worlds
│   ├── webots/             # .wbt world files
│   └── pybullet/           # Physics configs
├── hw/                     # Hardware firmware templates
│   ├── arduino/            # .ino sketches
│   ├── stm32/              # HAL-based C projects
│   ├── esp32/              # ESP-IDF / Arduino
│   └── rpi/                # Python GPIO scripts
├── robots/                 # Robot model definitions
│   ├── diff_drive/         # Differential drive
│   ├── arm_6dof/           # 6-DOF arm
│   ├── quadruped/          # Legged robot
│   └── drone/              # UAV
├── docs/                   # Full documentation
│   ├── PRD.md
│   ├── TRD.md
│   ├── ARCHITECTURE.md
│   ├── SIMULATION.md
│   └── HARDWARE.md
└── tests/                  # Integration tests
```

---

## 🔗 Integration with Ecosystem Tools

| Tool | How AETHER Uses It |
|------|-------------------|
| **oneshot.zip** | Capture robot camera / sim screenshots → feed to vision agents for env analysis |
| **lil agents** | Companion agents for background monitoring (battery, temp, sensors) |
| **Rivet agentOS** | Workflow orchestration, agent session management, transcript persistence |
| **OpenRouter** | Free LLM routing across Gemini/Llama/Qwen/DeepSeek |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **CLI / TUI** | Rust 1.75+, Ratatui 0.26, Crossterm 0.27 |
| **Backend** | Python 3.11+, FastAPI, Uvicorn, LangGraph |
| **IPC** | gRPC (tonic + grpcio), REST API |
| **LLM** | OpenRouter (DeepSeek R1, Qwen 2.5 72B, Gemini Flash, Llama 3.3 70B) |
| **Memory** | ChromaDB, FAISS, JSON persistence |
| **Simulation** | CoppeliaSim (ZMQ), Gazebo (ROS2), Webots, PyBullet, MuJoCo |
| **Hardware** | Arduino (avrdude), ESP32 (esptool), STM32 (st-flash), RPi (SSH) |
| **Robotics** | ROS2 Humble/Iron, Nav2, TF2, SLAM Toolbox |
| **Vision** | OpenCV, PIL, base64 screenshot analysis |
| **Security** | AST-based code sandbox, pattern blocking |
| **Protocols** | Serial/UART, WiFi, MQTT, BLE, TCP Sockets |
| **Build** | Cargo, pip, protobuf codegen |

---

*Built for e-Yantra Robotics Competition 2025 | MIT License*
