# AETHER — Master Task List
**Goal**: S+ Tier EYRC Shortlisting | Complete Open Source Release  
**Total Estimated Time**: 12–16 weeks (part-time)

---

## 🗂️ Task Categories

- 🦀 **RUST** — CLI/TUI development
- 🐍 **PYTHON** — Agent backend
- 🤖 **ROS** — ROS2 integration
- 🎮 **SIM** — Simulation engines
- 🔌 **HW** — Hardware/firmware
- 📝 **DOCS** — Documentation
- 🧪 **TEST** — Testing
- 🚀 **DEPLOY** — Release & packaging

---

## Phase 1 — Foundation (Week 1–2)

### 1.1 Project Setup

- [ ] 🦀 Initialize Rust workspace with Cargo.toml
- [ ] 🐍 Initialize Python project with pyproject.toml
- [ ] 📝 Setup GitHub repository with proper .gitignore
- [ ] 📝 Add LICENSE (MIT)
- [ ] 🚀 Setup CI/CD (GitHub Actions) — lint + test on push
- [ ] 📝 Write CONTRIBUTING.md
- [ ] 🦀 Configure rustfmt + clippy in CI
- [ ] 🐍 Configure ruff + mypy in CI

### 1.2 Core Infrastructure

- [ ] 🐍 Setup FastAPI server skeleton
- [ ] 🐍 Create gRPC proto file (`aether.proto`)
- [ ] 🦀 Generate gRPC Rust client code (tonic-build)
- [ ] 🐍 Generate gRPC Python server code (grpcio-tools)
- [ ] 🐍 Implement OpenRouter client (`core/llm/openrouter_client.py`)
- [ ] 🐍 Test all 5 free models on OpenRouter — verify they work
- [ ] 🐍 Implement model fallback chain logic
- [ ] 🐍 Create config loader (`~/.config/aether/config.toml`)

---

## Phase 2 — Rust CLI (Week 3–4)

### 2.1 TUI Layout

- [ ] 🦀 Setup Ratatui + Crossterm
- [ ] 🦀 Implement main layout (4-panel split)
- [ ] 🦀 Build header bar widget (robot name, sim engine, version)
- [ ] 🦀 Build agent status panel with animated progress bars
- [ ] 🦀 Build log stream panel (color-coded INFO/WARN/ERR)
- [ ] 🦀 Build task tree panel (collapsible nodes)
- [ ] 🦀 Build sensor telemetry bar
- [ ] 🦀 Build natural language input box
- [ ] 🦀 Implement keyboard shortcuts (q=quit, Esc=cancel, Tab=switch panels)
- [ ] 🦀 Implement async event loop (non-blocking keyboard + backend events)

### 2.2 IPC Layer

- [ ] 🦀 Implement gRPC client to Python backend
- [ ] 🦀 Implement streaming event handler (real-time log updates)
- [ ] 🦀 Implement reconnect logic (Python backend crash recovery)
- [ ] 🦀 Handle gRPC backpressure

### 2.3 CLI Commands

- [ ] 🦀 `aether launch` — start full system
- [ ] 🦀 `aether sim <engine>` — launch specific simulator
- [ ] 🦀 `aether flash <platform> <port>` — flash firmware
- [ ] 🦀 `aether status` — show agent + hardware status
- [ ] 🦀 `aether history` — show past task executions
- [ ] 🦀 `aether config` — open config editor

---

## Phase 3 — Python Agent Layer (Week 5–7)

### 3.1 ORACLE Planning Agent

- [ ] 🐍 Write ORACLE system prompt (task decomposition)
- [ ] 🐍 Implement `OracleAgent.plan()` with DeepSeek R1
- [ ] 🐍 Implement JSON output parsing + validation
- [ ] 🐍 Handle invalid JSON output (retry with correction prompt)
- [ ] 🐍 Add context injection (robot URDF, sensor list, environment)
- [ ] 🐍 Test ORACLE on 10 sample robotics tasks
- [ ] 🐍 Stream plan to CLI via gRPC

### 3.2 HERALD Execution Agent

- [ ] 🐍 Write HERALD system prompt for ROS2 nodes (Python)
- [ ] 🐍 Write HERALD system prompt for ROS2 nodes (C++)
- [ ] 🐍 Write HERALD system prompt for launch files
- [ ] 🐍 Write HERALD system prompt for Arduino firmware
- [ ] 🐍 Write HERALD system prompt for ESP32 firmware
- [ ] 🐍 Write HERALD system prompt for STM32/HAL firmware
- [ ] 🐍 Write HERALD system prompt for CoppeliaSim Lua scripts
- [ ] 🐍 Write HERALD system prompt for Gazebo SDF worlds
- [ ] 🐍 Implement code execution in sandboxed temp directory
- [ ] 🐍 Implement stdout/stderr capture + streaming
- [ ] 🐍 Add execution timeout (configurable, default 60s)

### 3.3 SENTINEL Critic Agent

- [ ] 🐍 Write SENTINEL system prompt (error analysis)
- [ ] 🐍 Implement error classification taxonomy
- [ ] 🐍 Implement retry loop (SENTINEL → HERALD → SENTINEL)
- [ ] 🐍 Add max retry limit + escalation to user
- [ ] 🐍 Implement static analysis pre-check (pylint, flake8)
- [ ] 🐍 Implement firmware safety review (pattern matching + LLM)
- [ ] 🐍 Store error/fix cycles in ChromaDB memory

### 3.4 NAVIGATOR Agent

- [ ] 🤖 Implement Nav2 goal publisher
- [ ] 🤖 Implement costmap configuration from natural language
- [ ] 🤖 Implement navigation feedback monitoring
- [ ] 🤖 Implement recovery behavior triggering
- [ ] 🤖 Test with TurtleBot3 in Gazebo

### 3.5 Memory Layer

- [ ] 🐍 Setup ChromaDB with persistent storage
- [ ] 🐍 Implement `RobotMemory.store_execution()`
- [ ] 🐍 Implement `RobotMemory.recall_similar()`
- [ ] 🐍 Add semantic search for similar past tasks
- [ ] 🐍 Implement map/spatial memory (occupancy grids)
- [ ] 🐍 Add memory cleanup (TTL for old entries)

---

## Phase 4 — Simulation Integration (Week 8–9)

### 4.1 CoppeliaSim

- [ ] 🎮 Install CoppeliaSim Edu 4.6
- [ ] 🎮 Implement `CoppeliaSimAdapter` class
- [ ] 🎮 Test ZMQ Remote API connection
- [ ] 🎮 Implement joint control (velocity, position)
- [ ] 🎮 Implement sensor reading (proximity, vision, force)
- [ ] 🎮 Implement camera frame capture
- [ ] 🎮 Create TurtleBot3 .ttt scene file
- [ ] 🎮 Create 6-DOF arm .ttt scene file
- [ ] 🎮 Create EYRC-style arena .ttt scene file
- [ ] 🎮 Implement AI scene generator (Lua code generation)
- [ ] 🎮 Integrate oneshot.zip for vision feedback

### 4.2 Gazebo Harmonic

- [ ] 🎮 Setup ROS2-Gazebo bridge
- [ ] 🎮 Implement `GazeboAdapter` class
- [ ] 🎮 Test TurtleBot3 world launch
- [ ] 🎮 Implement AI world file generator (SDF)
- [ ] 🎮 Test Nav2 full stack in Gazebo

### 4.3 PyBullet

- [ ] 🎮 Implement `PyBulletAdapter` class
- [ ] 🎮 Create differential drive URDF
- [ ] 🎮 Create 6-DOF arm URDF
- [ ] 🎮 Implement RL training loop integration

### 4.4 Simulation Factory

- [ ] 🎮 Implement `SimEngine` enum and factory function
- [ ] 🎮 Implement engine auto-detection (check if running)
- [ ] 🎮 Implement engine hot-swap without restart

---

## Phase 5 — Hardware Integration (Week 10–11)

### 5.1 Arduino

- [ ] 🔌 Implement `ArduinoDriver` class
- [ ] 🔌 Implement auto-detect port
- [ ] 🔌 Implement compile with arduino-cli
- [ ] 🔌 Implement flash with avrdude
- [ ] 🔌 Implement serial monitor streaming
- [ ] 🔌 Test end-to-end: "make robot go forward" → flash → serial output

### 5.2 ESP32

- [ ] 🔌 Implement `ESP32Driver` class
- [ ] 🔌 Implement WiFi-based OTA flash support
- [ ] 🔌 Test WebSocket command/telemetry loop
- [ ] 🔌 Create WiFi AP auto-connect from AETHER config

### 5.3 STM32

- [ ] 🔌 Implement `STM32Driver` class
- [ ] 🔌 Test st-flash on STM32F4 Discovery
- [ ] 🔌 Create PID motor controller boilerplate
- [ ] 🔌 Test encoder reading via HAL

### 5.4 Raspberry Pi

- [ ] 🔌 Implement SSH deployment pipeline
- [ ] 🔌 Implement remote ROS2 node launch via SSH
- [ ] 🔌 Test GPIO control via RPi.GPIO

### 5.5 Hardware Discovery

- [ ] 🔌 Implement `HardwareDiscovery.scan()`
- [ ] 🔌 Add mDNS discovery for networked devices
- [ ] 🔌 Display discovered hardware in CLI on startup

---

## Phase 6 — Integration & Testing (Week 12–13)

### 6.1 End-to-End Test Scenarios

- [ ] 🧪 E2E: "Map this room" → SLAM in Gazebo → Nav2 navigation
- [ ] 🧪 E2E: "Control robot with arrow keys" → Arduino firmware flash
- [ ] 🧪 E2E: "Avoid obstacles" → CoppeliaSim simulation → validates avoidance
- [ ] 🧪 E2E: "Pick up the box" → arm simulation → joint trajectory
- [ ] 🧪 E2E: "Send telemetry to laptop" → ESP32 WiFi → AETHER receives data

### 6.2 EYRC Task Scenarios

- [ ] 🧪 EYRC: Maze solving — plan, simulate, validate
- [ ] 🧪 EYRC: Line following — firmware generation, flash, test
- [ ] 🧪 EYRC: Object detection + pick — vision + arm integration
- [ ] 🧪 EYRC: Multi-robot coordination (2 robots)

### 6.3 Performance Testing

- [ ] 🧪 CLI startup time < 500ms
- [ ] 🧪 LLM response (free tier) < 5s average
- [ ] 🧪 Runs on 4GB RAM machine (Pi 4 compatible)
- [ ] 🧪 24-hour stability test (no memory leaks)

---

## Phase 7 — Polish & Release (Week 14–16)

### 7.1 Documentation

- [ ] 📝 Complete README.md with GIFs/screenshots
- [ ] 📝 Record demo video (5 min): AETHER controlling TurtleBot3
- [ ] 📝 Write "Getting Started in 15 minutes" guide
- [ ] 📝 Write EYRC integration guide
- [ ] 📝 API documentation (all agent endpoints)
- [ ] 📝 Add architecture diagram (excalidraw PNG)

### 7.2 Packaging

- [ ] 🚀 Create install script (`curl -fsSL ... | sh`)
- [ ] 🚀 Build Rust binary for Linux x86_64 + ARM64 (Pi)
- [ ] 🚀 Create Docker image for Python core
- [ ] 🚀 Create `aether doctor` command (checks all dependencies)
- [ ] 🚀 GitHub Release with binary attachments
- [ ] 🚀 Create AUR package (Arch Linux)

### 7.3 Presentation (EYRC Portfolio)

- [ ] 📝 Write 1-page project summary (for EYRC application)
- [ ] 📝 Create 10-slide pitch deck
- [ ] 📝 Record TUI demo GIF (shows CLI animations)
- [ ] 📝 Record hardware flash demo video
- [ ] 📝 Create side-by-side comparison: manual ROS vs AETHER

---

## 🏆 EYRC-Specific Checklist

- [ ] AETHER solves EYRC competition tasks autonomously
- [ ] Shows understanding of ROS2 at architecture level
- [ ] Demonstrates sensor fusion (LiDAR + IMU + Camera)
- [ ] Works with at least 2 simulation environments
- [ ] Has working hardware integration (Arduino/ESP32)
- [ ] Multi-agent design shows systems engineering depth
- [ ] Clean Rust TUI demonstrates software craftsmanship
- [ ] Free and open source (open source shows confidence)
- [ ] Documented with architecture diagrams
- [ ] Has test coverage > 50%

---

## 📊 Progress Tracker

| Phase | Status | ETA |
|-------|--------|-----|
| Phase 1: Foundation | 🔴 Not Started | Week 2 |
| Phase 2: Rust CLI | 🔴 Not Started | Week 4 |
| Phase 3: Python Agents | 🔴 Not Started | Week 7 |
| Phase 4: Simulation | 🔴 Not Started | Week 9 |
| Phase 5: Hardware | 🔴 Not Started | Week 11 |
| Phase 6: Testing | 🔴 Not Started | Week 13 |
| Phase 7: Polish | 🔴 Not Started | Week 16 |

**Legend**: 🔴 Not Started | 🟡 In Progress | 🟢 Complete | ⚡ Blocked

---

*AETHER Task List v1.0 | Update this file as you complete tasks*
