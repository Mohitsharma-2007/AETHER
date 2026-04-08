# AETHER — Product Requirements Document (PRD)
**Version**: 1.0.0  
**Author**: Mohit Singh  
**Status**: Active Development  
**Target**: EYRC 2025 + Open Source Release

---

## 1. Executive Summary

AETHER is an open-source, terminal-native AI Agent Operating System designed for robotics engineers, embedded systems developers, and competitive robotics teams. It bridges the gap between natural language instructions and low-level hardware/simulation execution through a multi-agent AI pipeline powered entirely by free LLMs via OpenRouter.

**Core Value Proposition**: "You describe the mission. AETHER builds, simulates, validates, and deploys — automatically."

---

## 2. Problem Statement

### 2.1 Current Pain Points in Robotics Development

| Problem | Impact | Frequency |
|---------|--------|-----------|
| Writing ROS2 boilerplate from scratch | 40% of dev time wasted | Every project |
| Manually translating high-level goals to robot commands | Error-prone, slow | Daily |
| No unified tool for sim → hardware pipeline | Dangerous deployment bugs | Every deployment |
| Debugging sensor noise, localization drift manually | Hours of trial-and-error | Every session |
| No AI-assisted code generation for embedded systems | Slow firmware iteration | Every hardware task |
| CoppeliaSim/Gazebo requires expert-level configuration | High learning curve | New engineers |

### 2.2 What Doesn't Exist Today

- No tool like Claude Code exists for **ROS + embedded** workflows
- Existing robotics IDEs (RoboWare, VSCode ROS extension) don't have AI agent pipelines
- No multi-agent system that spans **simulation → microcontroller → deployment**

---

## 3. Target Users

### Primary: Competitive Robotics Students (EYRC, RoboCup)
- Need rapid prototyping
- Limited hardware access — simulation critical
- Want AI assistance for complex algorithms (SLAM, computer vision)

### Secondary: Embedded Systems Developers
- Arduino/STM32/ESP32 firmware developers
- Want AI-generated boilerplate + validation

### Tertiary: Robotics Research Labs
- Need reproducible simulation environments
- Want natural language → experiment pipelines

---

## 4. Product Goals

### 4.1 Primary Goals (MVP — 3 months)

| Goal | Success Metric |
|------|---------------|
| Natural language → ROS2 node generation | 80% accuracy on standard robot tasks |
| CoppeliaSim integration | Launch, control, read sensors via natural language |
| Multi-agent pipeline (Plan → Execute → Critique) | Self-correction within 3 iterations |
| Arduino/ESP32 firmware generation | Flash-ready .ino/.bin from text description |
| Rust CLI TUI working | Beautiful, responsive terminal dashboard |

### 4.2 Secondary Goals (v2 — 6 months)

- SLAM integration (Nav2 stack via AI)
- Computer vision pipeline generation (OpenCV + ROS2)
- Multi-robot coordination
- Hardware-in-the-loop testing framework
- Cloud simulation deployment (for teams without GPUs)

### 4.3 Stretch Goals (v3 — 12 months)

- Isaac Sim integration
- Real-time digital twin synchronization
- LLM fine-tuned on ROS2 + embedded codebases
- Web dashboard (React companion to CLI)

---

## 5. Feature Specifications

### 5.1 Feature: ORACLE (Planning Agent)

**Description**: Converts natural language task descriptions into structured, ordered execution plans.

**User Story**:  
> As a robotics engineer, I want to type "map the room and navigate to the charging dock" and have AETHER decompose this into subtasks with dependencies, so I can review the plan before execution.

**Acceptance Criteria**:
- [ ] Parses natural language with 90%+ intent accuracy
- [ ] Produces JSON-structured task graph with dependencies
- [ ] Identifies required hardware (sensors, actuators)
- [ ] Estimates execution time per subtask
- [ ] Detects impossible/unsafe tasks and explains why
- [ ] Plan is displayed in CLI with collapsible tree view

**Technical Details**:
- Model: `deepseek/deepseek-r1:free` (best reasoning for planning)
- Context: Robot URDF + sensor specs + environment description
- Output format:
```json
{
  "task_id": "uuid",
  "goal": "map room and dock",
  "subtasks": [
    {
      "id": 1,
      "name": "initialize_sensors",
      "type": "ros_launch",
      "depends_on": [],
      "estimated_duration": "5s",
      "hardware": ["lidar", "imu"]
    },
    {
      "id": 2, 
      "name": "start_slam",
      "type": "ros_node",
      "depends_on": [1],
      "estimated_duration": "30s",
      "hardware": ["lidar", "odometry"]
    }
  ]
}
```

---

### 5.2 Feature: HERALD (Execution Agent)

**Description**: Generates and executes code — ROS2 nodes, launch files, firmware, simulation scripts.

**User Story**:  
> As a developer, when ORACLE produces a plan, HERALD should generate all necessary code and execute it without manual intervention.

**Acceptance Criteria**:
- [ ] Generates syntactically correct ROS2 Python/C++ nodes
- [ ] Creates valid `launch.py` files
- [ ] Generates compilable Arduino/ESP32/STM32 firmware
- [ ] Writes simulation control scripts for CoppeliaSim/Gazebo
- [ ] Executes via subprocess with stdout/stderr capture
- [ ] Streams real-time output to CLI

**Technical Details**:
- Model: `qwen/qwen-2.5-72b-instruct:free` (best at code generation)
- Code is sandboxed in temp directories before execution
- Static analysis (pylint, clippy) before execution
- Execution timeout: configurable (default 60s)

---

### 5.3 Feature: SENTINEL (Critic Agent)

**Description**: Validates execution results, identifies errors, suggests corrections, triggers re-planning if needed.

**User Story**:  
> When a robot node crashes with a segfault, SENTINEL should diagnose the error, propose a fix, and hand back to HERALD — all automatically.

**Acceptance Criteria**:
- [ ] Parses stderr/stdout for error classification
- [ ] Identifies error type (compilation, runtime, logical, hardware)
- [ ] Generates fix hypothesis with confidence score
- [ ] Loops back to HERALD with context for retry
- [ ] After 3 failed retries, escalates to user with summary
- [ ] Logs all error/fix cycles to ChromaDB for future reference

**Technical Details**:
- Model: `google/gemini-2.0-flash-exp:free` (fast, good at analysis)
- Error taxonomy: `CompileError | RuntimeError | RosTopicError | HardwareTimeout | SimulationCrash`
- Max retry loop: 5 (configurable)

---

### 5.4 Feature: NAVIGATOR (Navigation Agent)

**Description**: Specialized agent for path planning, SLAM, obstacle avoidance using ROS2 Nav2.

**User Story**:  
> I want to tell the robot "go to (3.0, 2.5) and avoid dynamic obstacles" and have NAVIGATOR configure Nav2, publish the goal, and monitor progress.

**Acceptance Criteria**:
- [ ] Publishes Nav2 goals via `action_client`
- [ ] Configures costmaps based on sensor inputs
- [ ] Monitors navigation feedback (ETA, replanning events)
- [ ] Handles recovery behaviors (spin, back-up, clear costmap)
- [ ] Visualizes path in RViz2 (optional)
- [ ] Works with lidar, ultrasonic, depth camera inputs

---

### 5.5 Feature: Rust CLI (AETHER Terminal)

**Description**: The primary user interface — a beautiful, responsive terminal application.

**Panels**:
```
┌─────────────────────────────────────────────────────────────┐
│  AETHER v1.0.0  │  Robot: TurtleBot3  │  Sim: CoppeliaSim  │
├─────────────────┬───────────────────────┬───────────────────┤
│                 │                       │                   │
│   AGENT STATUS  │    TASK TREE          │   LIVE LOGS       │
│                 │                       │                   │
│  ORACLE  ████   │  ▶ Map Room           │  [INFO] SLAM init │
│  HERALD  ████   │    ├── Init sensors   │  [INFO] LiDAR OK  │
│ SENTINEL ████   │    ├── Start SLAM     │  [WARN] Low batt  │
│  NAVAGENT ██░   │    └── Navigate dock  │  [ERR]  Timeout   │
│                 │                       │                   │
├─────────────────┴───────────────────────┴───────────────────┤
│                                                             │
│  SENSOR FEED: LiDAR ▓▓▓░░  IMU ████  Battery 73%           │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│  > _  (Natural Language Input)                              │
└─────────────────────────────────────────────────────────────┘
```

**Acceptance Criteria**:
- [ ] Renders at 60fps without flicker
- [ ] Non-blocking async input handling
- [ ] Color-coded log levels (INFO/WARN/ERR/DEBUG)
- [ ] Agent status with animated progress bars
- [ ] Collapsible task tree panel
- [ ] Mouse support (optional)
- [ ] Config file: `~/.config/aether/config.toml`

---

### 5.6 Feature: Simulation Integration

#### CoppeliaSim
- Connect via ZeroMQ Remote API
- Load `.ttt` scene files programmatically
- Control robot joints, read sensors, get camera frames
- AI generates `simxxx` API calls from natural language

#### Gazebo Harmonic
- Launch via `gz sim` subprocess
- Control via ROS2 topics/services
- World file generation from natural language descriptions

#### Webots
- Connect via TCP socket protocol
- Robot.step() control loop
- Supervisor API for scene manipulation

#### PyBullet
- Direct Python API
- Fastest for RL training loops
- Multi-robot support

---

### 5.7 Feature: Hardware Flash Pipeline

```
Natural Language Description
        │
        ▼
HERALD generates firmware code (.ino / .c / .py)
        │
        ▼
Static Analysis (syntax check, safety check)
        │
        ▼
SENTINEL reviews for unsafe operations
        │
        ▼
Simulation test (if virtual HW available)
        │
        ▼
User confirmation prompt (CLI)
        │
        ▼
avrdude / esptool / st-flash executes
        │
        ▼
Serial monitor opens in CLI panel
        │
        ▼
SENTINEL monitors output, flags anomalies
```

---

## 6. Non-Functional Requirements

| Requirement | Target |
|-------------|--------|
| CLI startup time | < 500ms |
| LLM response latency | < 5s (free tier) |
| ROS2 topic latency | < 10ms passthrough |
| Simulation control loop | > 10Hz |
| Memory per session | < 512MB RAM |
| Runs on | Ubuntu 22.04, Windows WSL2, macOS |
| Minimum hardware | 4GB RAM, no GPU required |
| Works on Raspberry Pi 4 | Yes (core features) |

---

## 7. Integration Specifications

### 7.1 oneshot.zip Integration
- **Use case**: Robot camera / simulation viewport screenshots → AI vision analysis
- **Flow**: User presses `Ctrl+Shift+S` → curl command pasted to CLI → SENTINEL analyzes the frame for anomalies
- **Value**: AI "sees" what the simulation looks like without a separate GUI

### 7.2 Rivet agentOS Integration
- **Use case**: Workflow orchestration, session persistence, agent-to-agent communication
- **Flow**: Each AETHER agent session managed as a Rivet actor
- **Value**: Resumable sessions, audit trails, multi-user collaboration on same robot

### 7.3 OpenRouter Integration
- **Model routing strategy**:
  - Reasoning tasks (planning) → DeepSeek R1 (free)
  - Code generation → Qwen 2.5 72B (free)
  - Fast analysis → Gemini Flash Exp (free)
  - Navigation logic → Llama 3.3 70B (free)
- **Fallback chain**: Primary model → Secondary → Local (Ollama)
- **Rate limiting**: Request queue with exponential backoff

---

## 8. Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Task completion rate | > 75% | Automated integration tests |
| Self-correction success | > 60% | Error recovery logs |
| Code generation accuracy | > 80% | Unit tests on generated code |
| CLI usability score | > 4/5 | User testing survey |
| Supported robot types | > 5 | Test matrix |
| Simulation fidelity | > 90% match to real | Sim-to-real validation |
| EYRC task completion | 100% for sample tasks | Competition scenarios |

---

## 9. Competitive Analysis

| Feature | AETHER | ROS2 CLI | MoveIt Studio | LeRobot |
|---------|--------|----------|---------------|---------|
| Natural language input | ✅ | ❌ | ❌ | ❌ |
| Multi-agent pipeline | ✅ | ❌ | ❌ | ❌ |
| Free LLM (no cost) | ✅ | N/A | N/A | N/A |
| Simulation integration | ✅ (5+ engines) | ❌ | ✅ (Gazebo) | ❌ |
| Hardware flash pipeline | ✅ | ❌ | ❌ | ❌ |
| Rust CLI | ✅ | ❌ | ❌ | ❌ |
| Self-correcting | ✅ | ❌ | ❌ | ❌ |
| EYRC compatible | ✅ | ✅ | ❌ | ❌ |

---

## 10. Risks & Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Free LLM rate limits | High | Medium | Queue + fallback model chain |
| ROS2 API changes | Medium | High | Abstract ROS layer, pin versions |
| CoppeliaSim ZMQ instability | Medium | Medium | Retry logic, timeout handling |
| Hardware flash brick risk | Low | High | Dry-run mode, backup firmware |
| LLM hallucinating unsafe code | Medium | High | SENTINEL static analysis + sandbox |

---

*AETHER PRD v1.0 | Mohit Singh | April 2025*
