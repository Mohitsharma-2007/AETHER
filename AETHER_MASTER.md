# ⚡ AETHER — MASTER REFERENCE FILE
> Single source of truth. Every feature, every task, every capability.
> Version 2.0 | Updated with OS Control · Sim Wrappers · Interactive CLI · MCU Comms · Learning System

---

## TABLE OF CONTENTS
1. [Complete Feature Registry](#1-complete-feature-registry)
2. [Simulation Library — Full List](#2-simulation-library--full-list)
3. [OS-Level Agentic Capabilities](#3-os-level-agentic-capabilities)
4. [Interactive CLI — Claude Code Style](#4-interactive-cli--claude-code-style)
5. [Microcontroller Communication Hub](#5-microcontroller-communication-hub)
6. [Simulation Wrapper System](#6-simulation-wrapper-system)
7. [Screenshot Analysis Pipeline](#7-screenshot-analysis-pipeline)
8. [Learning System — ROS · ROS2 · Embedded](#8-learning-system--ros--ros2--embedded)
9. [Host Device Control Toolkit](#9-host-device-control-toolkit)
10. [All Logs Architecture](#10-all-logs-architecture)
11. [Online Resources & Integrations](#11-online-resources--integrations)
12. [Complete Master Task List](#12-complete-master-task-list)
13. [Additional Capabilities Roadmap](#13-additional-capabilities-roadmap)

---

## 1. COMPLETE FEATURE REGISTRY

### 1.1 Core Agent Features
| # | Feature | Status | Priority |
|---|---------|--------|----------|
| F-001 | ORACLE planning agent (DeepSeek R1) | 🔴 Build | P0 |
| F-002 | HERALD code generation agent (Qwen 72B) | 🔴 Build | P0 |
| F-003 | SENTINEL critic + self-correction (Gemini Flash) | 🔴 Build | P0 |
| F-004 | NAVIGATOR — Nav2/SLAM agent (Llama 70B) | 🔴 Build | P0 |
| F-005 | SENSOR fusion background agent | 🔴 Build | P1 |
| F-006 | LangGraph orchestration state machine | 🔴 Build | P0 |
| F-007 | Multi-agent retry loop (max 5 cycles) | 🔴 Build | P0 |
| F-008 | Task plan streaming to Rust CLI | 🔴 Build | P0 |

### 1.2 OS-Level Agentic Capabilities (NEW)
| # | Feature | Status | Priority |
|---|---------|--------|----------|
| F-010 | Launch any desktop app by name ("open Chrome") | 🔴 Build | P0 |
| F-011 | Screen capture + OCR of active window | 🔴 Build | P0 |
| F-012 | Mouse click automation (pyautogui) | 🔴 Build | P0 |
| F-013 | Keyboard input injection | 🔴 Build | P0 |
| F-014 | Window focus / minimize / maximize | 🔴 Build | P0 |
| F-015 | File system operations (CRUD, watch, search) | 🔴 Build | P0 |
| F-016 | Clipboard read/write | 🔴 Build | P1 |
| F-017 | System notification sender | 🔴 Build | P1 |
| F-018 | Process manager (list, kill, spawn) | 🔴 Build | P0 |
| F-019 | Network interface monitor | 🔴 Build | P1 |
| F-020 | USB device hot-plug detection | 🔴 Build | P0 |

### 1.3 Simulation Features (NEW — Expanded)
| # | Feature | Status | Priority |
|---|---------|--------|----------|
| F-030 | CoppeliaSim full ZMQ control (every API call) | 🔴 Build | P0 |
| F-031 | Gazebo Harmonic / Classic world launch + control | 🔴 Build | P0 |
| F-032 | Webots TCP socket full control | 🔴 Build | P0 |
| F-033 | PyBullet physics engine adapter | 🔴 Build | P0 |
| F-034 | MuJoCo adapter (RL research) | 🔴 Build | P1 |
| F-035 | Simulation scene selection menu (CLI) | 🔴 Build | P0 |
| F-036 | Drag-and-drop / path input for scene files | 🔴 Build | P0 |
| F-037 | Simulation screenshot capture + AI analysis | 🔴 Build | P0 |
| F-038 | Wrapper file auto-generation per scene | 🔴 Build | P0 |
| F-039 | Sim window state monitoring (is it open? crashed?) | 🔴 Build | P0 |
| F-040 | Real-time sensor data overlay in CLI | 🔴 Build | P0 |
| F-041 | Scene export / import (JSON config) | 🔴 Build | P1 |
| F-042 | Multi-robot simulation support | 🔴 Build | P1 |
| F-043 | AI-generated simulation scenarios from text | 🔴 Build | P0 |

### 1.4 Interactive CLI (NEW — Claude Code Style)
| # | Feature | Status | Priority |
|---|---------|--------|----------|
| F-050 | Inline confirmation prompts before execution | 🔴 Build | P0 |
| F-051 | Step-by-step progress with ✅/❌ status | 🔴 Build | P0 |
| F-052 | "What do you want to do?" disambiguation menu | 🔴 Build | P0 |
| F-053 | File diff preview before applying changes | 🔴 Build | P0 |
| F-054 | Danger-level warnings (🟡 CAUTION / 🔴 DANGER) | 🔴 Build | P0 |
| F-055 | Undo last action | 🔴 Build | P1 |
| F-056 | Session history (arrow up = previous command) | 🔴 Build | P0 |
| F-057 | Tab completion for robot names, scenes, ports | 🔴 Build | P0 |
| F-058 | Multi-choice picker (numbered list) | 🔴 Build | P0 |

### 1.5 Microcontroller Hub (NEW — Expanded)
| # | Feature | Status | Priority |
|---|---------|--------|----------|
| F-060 | USB serial auto-detect (all boards) | 🔴 Build | P0 |
| F-061 | WiFi device discovery (mDNS + IP scan) | 🔴 Build | P0 |
| F-062 | MQTT broker client (for IoT MCUs) | 🔴 Build | P0 |
| F-063 | WebSocket client (ESP32 WiFi bridge) | 🔴 Build | P0 |
| F-064 | Bluetooth LE scanner + connect | 🔴 Build | P1 |
| F-065 | Multi-MCU simultaneous connection | 🔴 Build | P0 |
| F-066 | Unified command bus (send to all MCUs) | 🔴 Build | P0 |
| F-067 | Per-device log stream in CLI panel | 🔴 Build | P0 |
| F-068 | Arduino firmware compile + flash pipeline | 🔴 Build | P0 |
| F-069 | ESP32 OTA (over-the-air) flash | 🔴 Build | P0 |
| F-070 | STM32 SWD flash via st-link | 🔴 Build | P0 |
| F-071 | Telemetry dashboard (sensor values live) | 🔴 Build | P0 |
| F-072 | MCU health monitor (heartbeat, battery, temp) | 🔴 Build | P0 |

### 1.6 Learning System (NEW)
| # | Feature | Status | Priority |
|---|---------|--------|----------|
| F-080 | Interactive ROS2 tutorial mode | 🔴 Build | P0 |
| F-081 | Embedded systems course (Arduino → STM32) | 🔴 Build | P0 |
| F-082 | Live concept explanation (ask AETHER anything) | 🔴 Build | P0 |
| F-083 | CoppeliaSim "guided tour" mode | 🔴 Build | P1 |
| F-084 | Code snippet library (searchable) | 🔴 Build | P1 |
| F-085 | Challenge mode (EYRC practice tasks) | 🔴 Build | P0 |
| F-086 | Progress tracker (lessons completed) | 🔴 Build | P1 |

### 1.7 Additional Software-Level Features (NEW)
| # | Feature | Status | Priority |
|---|---------|--------|----------|
| F-090 | Web scraper for ROS docs / datasheets | 🔴 Build | P1 |
| F-091 | GitHub integration (clone, push, PR) | 🔴 Build | P1 |
| F-092 | Docker container management | 🔴 Build | P1 |
| F-093 | ROS2 bag recorder + player | 🔴 Build | P0 |
| F-094 | URDF/SDF validator + visualizer (CLI) | 🔴 Build | P0 |
| F-095 | Parameter server (ROS2 YAML editor) | 🔴 Build | P1 |
| F-096 | AI-powered SLAM map analysis | 🔴 Build | P0 |
| F-097 | Robot state machine designer (visual → code) | 🔴 Build | P1 |
| F-098 | Performance profiler (node CPU/RAM usage) | 🔴 Build | P1 |
| F-099 | Simulation replay + comparison | 🔴 Build | P1 |

---

## 2. SIMULATION LIBRARY — FULL LIST

### 2.1 CoppeliaSim Scenes (Built-in to AETHER)

```
sim/coppeliasim/
├── navigation/
│   ├── maze_3x3.ttt              # 3×3 grid maze — EYRC classic
│   ├── maze_5x5.ttt              # 5×5 complex maze
│   ├── open_field.ttt            # Open area navigation
│   ├── obstacle_course.ttt       # Dynamic obstacles
│   └── multi_room.ttt            # Indoor multi-room
├── manipulation/
│   ├── arm_6dof_workbench.ttt    # Pick and place (6-DOF)
│   ├── arm_ur5_pick.ttt          # UR5 robot arm
│   ├── gripper_test.ttt          # Gripper calibration
│   └── assembly_line.ttt         # Conveyor + arm combo
├── mobile/
│   ├── turtlebot3_waffle.ttt     # TurtleBot3 standard
│   ├── turtlebot3_burger.ttt     # TurtleBot3 small
│   ├── differential_drive.ttt    # Generic diff-drive
│   └── mecanum_wheel.ttt         # Omnidirectional
├── aerial/
│   ├── quadrotor_basic.ttt       # Basic drone hover
│   ├── quadrotor_navigation.ttt  # Drone + waypoints
│   └── swarm_5drones.ttt         # 5-drone swarm
├── legged/
│   ├── biped_walker.ttt          # 2-legged walker
│   └── quadruped_basic.ttt       # 4-legged bot
├── sensors/
│   ├── lidar_2d_test.ttt         # 2D LiDAR calibration
│   ├── lidar_3d_test.ttt         # 3D LiDAR (Velodyne)
│   ├── camera_rgb_test.ttt       # RGB camera test
│   ├── depth_camera_test.ttt     # Depth camera test
│   └── imu_test.ttt              # IMU characterization
├── eyrc_arenas/
│   ├── eyrc_2024_arena.ttt       # 2024 EYRC theme
│   ├── eyrc_hb_arena.ttt         # HoloPic Bot arena
│   ├── eyrc_ld_arena.ttt         # Luminosity Drone arena
│   └── eyrc_custom_arena.ttt     # User-configurable
└── environments/
    ├── warehouse.ttt              # Logistics warehouse
    ├── hospital_corridor.ttt      # Medical robot scenario
    ├── agricultural_field.ttt     # Farming robot
    └── construction_site.ttt      # Outdoor navigation
```

### 2.2 Gazebo Worlds

```
sim/gazebo/worlds/
├── turtlebot3_world.sdf          # Standard TurtleBot3
├── turtlebot3_house.sdf          # Indoor house
├── aws_robomaker_small_house.sdf # Amazon house world
├── willowgarage.sdf              # Classic ROS world
├── empty.sdf                     # Clean empty world
├── obstacles_static.sdf          # Static obstacles
├── obstacles_dynamic.sdf         # Moving obstacles
└── maze_generator.py             # Procedural maze generator
```

### 2.3 Webots Worlds

```
sim/webots/worlds/
├── epuck_maze.wbt                # e-Puck in maze
├── youbot_factory.wbt            # KUKA YouBot
├── spot_walk.wbt                 # Boston Dynamics Spot
└── drone_racing.wbt              # FPV drone course
```

### 2.4 Supported Simulation Software — Full List

| Software | Version | Protocol | Free? | GPU Needed? |
|---------|---------|----------|-------|-------------|
| **CoppeliaSim Edu** | 4.6+ | ZMQ Remote API | ✅ Free | ❌ No |
| **Gazebo Harmonic** | 8.x | ROS2 Bridge | ✅ Free | ❌ No |
| **Gazebo Classic** | 11.x | ROS Topics | ✅ Free | ❌ No |
| **Webots** | R2023b | TCP Socket | ✅ Free | ❌ No |
| **PyBullet** | 3.2.6 | Python API | ✅ Free | ❌ No |
| **MuJoCo** | 3.x | Python API | ✅ Free | ❌ No |
| **Isaac Sim** | 4.x | Python API | ✅ Free | ✅ Yes |
| **RViz2** | Humble | ROS2 TF | ✅ Free | ❌ No |
| **OpenRAVE** | 0.9 | Python API | ✅ Free | ❌ No |
| **Gazebo + ROS2** | Full stack | Multi | ✅ Free | ❌ No |

### 2.5 Simulation Picker — CLI Interface

```
aether sim

╔══════════════════════════════════════════════════════╗
║         AETHER — SIMULATION LAUNCHER                 ║
╠══════════════════════════════════════════════════════╣
║  Which simulation do you want to open?               ║
║                                                      ║
║  [1] 🤖 Navigation Scenes    (maze, open field...)   ║
║  [2] 🦾 Manipulation Scenes  (arm, pick & place...)  ║
║  [3] 🚁 Aerial Scenes        (drone, swarm...)       ║
║  [4] 🦿 Legged Robots        (biped, quadruped...)   ║
║  [5] 📡 Sensor Test Scenes   (LiDAR, camera...)      ║
║  [6] 🏆 EYRC Arenas          (2024, HoloPic...)      ║
║  [7] 📁 Open from path       (drag & drop OK)        ║
║  [8] 🤖 Open Gazebo world    (choose ROS2 world)     ║
║  [9] 🐍 Custom Python sim    (provide script path)   ║
║  [0] 🎲 Let AI decide        (describe your task)    ║
║                                                      ║
║  > _                                                 ║
╚══════════════════════════════════════════════════════╝
```

---

## 3. OS-LEVEL AGENTIC CAPABILITIES

### 3.1 Desktop Automation Agent

```python
# core/agents/desktop_agent.py
import pyautogui
import subprocess
import platform
import psutil
import mss
import cv2
import numpy as np
from PIL import Image
import pyperclip

class DesktopAgent:
    """
    AETHER's eyes, hands, and voice on the host OS.
    Can open apps, click, type, take screenshots, and analyze them.
    """

    OS = platform.system()  # Linux | Windows | Darwin

    # ── App Launcher ──────────────────────────────────────────────
    APP_MAP = {
        # Simulation software
        "coppeliasim":    {"linux": "coppeliaSim.sh",    "win": "coppeliaSim.exe",     "mac": "coppeliaSim.app"},
        "gazebo":         {"linux": "gz sim",             "win": None,                   "mac": None},
        "webots":         {"linux": "webots",             "win": "webots.exe",           "mac": "webots"},
        "rviz2":          {"linux": "rviz2",              "win": None,                   "mac": None},
        # Browsers
        "chrome":         {"linux": "google-chrome",     "win": "chrome.exe",           "mac": "Google Chrome"},
        "firefox":        {"linux": "firefox",           "win": "firefox.exe",          "mac": "Firefox"},
        # Editors
        "vscode":         {"linux": "code",              "win": "code.exe",             "mac": "code"},
        "arduino_ide":    {"linux": "arduino-ide",       "win": "arduino-ide.exe",      "mac": "Arduino IDE"},
        # Serial monitors
        "minicom":        {"linux": "minicom",           "win": None,                   "mac": None},
        "putty":          {"linux": None,                "win": "putty.exe",            "mac": None},
        "cutecom":        {"linux": "cutecom",           "win": None,                   "mac": None},
        # Terminals
        "terminal":       {"linux": "gnome-terminal",   "win": "wt.exe",               "mac": "Terminal"},
        "bash":           {"linux": "bash",              "win": "bash.exe",             "mac": "bash"},
    }

    async def open_app(self, app_name: str, args: list[str] = None) -> dict:
        """
        Open any application by natural name.
        Example: await desktop.open_app("coppeliasim", ["my_scene.ttt"])
        """
        key = app_name.lower().replace(" ", "_").replace("-", "_")
        entry = self.APP_MAP.get(key)

        if entry:
            cmd = entry.get(self.OS.lower())
        else:
            # Unknown app — try directly
            cmd = app_name

        if not cmd:
            return {"success": False, "error": f"{app_name} not supported on {self.OS}"}

        full_cmd = [cmd] + (args or [])
        proc = subprocess.Popen(full_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return {"success": True, "pid": proc.pid, "cmd": full_cmd}

    async def open_simulation(self, sim_engine: str, scene_path: str) -> dict:
        """
        Open a specific simulation scene.
        Handles drag-and-drop paths, relative paths, and registered scene names.
        """
        # Normalize path
        import os
        scene_path = os.path.expanduser(scene_path)
        if not os.path.isabs(scene_path):
            # Check in AETHER's scene library
            aether_scene = f"sim/coppeliasim/**/{scene_path}"
            import glob
            matches = glob.glob(aether_scene, recursive=True)
            if matches:
                scene_path = matches[0]

        engine_map = {
            "coppeliasim": ("coppeliasim", [scene_path]),
            "gazebo":       ("gazebo",      ["gz", "sim", scene_path]),
            "webots":       ("webots",      [scene_path]),
            "pybullet":     (None,          None),  # Python-internal
        }

        engine_key, args = engine_map.get(sim_engine.lower(), (sim_engine, [scene_path]))
        return await self.open_app(engine_key, args)

    # ── Screen Control ──────────────────────────────────────────────
    async def screenshot(self, region: dict = None) -> np.ndarray:
        """
        Capture screen or specific window.
        region: {"top": y, "left": x, "width": w, "height": h}
        """
        with mss.mss() as sct:
            monitor = region or sct.monitors[0]
            img = sct.grab(monitor)
            return np.array(img)

    async def find_window(self, title_keyword: str) -> dict | None:
        """Find a window by partial title match"""
        for proc in psutil.process_iter(['pid', 'name', 'status']):
            if title_keyword.lower() in proc.info['name'].lower():
                return proc.info
        return None

    async def click(self, x: int, y: int, button: str = "left"):
        pyautogui.click(x, y, button=button)

    async def type_text(self, text: str, delay: float = 0.05):
        pyautogui.typewrite(text, interval=delay)

    async def hotkey(self, *keys: str):
        pyautogui.hotkey(*keys)

    async def scroll(self, x: int, y: int, clicks: int = 3):
        pyautogui.scroll(clicks, x=x, y=y)

    async def drag_and_drop(self, from_xy: tuple, to_xy: tuple):
        pyautogui.drag(from_xy[0], from_xy[1], to_xy[0], to_xy[1], duration=0.5)

    # ── Clipboard ──────────────────────────────────────────────────
    def get_clipboard(self) -> str:
        return pyperclip.paste()

    def set_clipboard(self, text: str):
        pyperclip.copy(text)

    # ── Process Control ───────────────────────────────────────────
    async def list_processes(self) -> list[dict]:
        return [
            {"pid": p.pid, "name": p.name(), "cpu": p.cpu_percent(), "ram_mb": p.memory_info().rss // 1_000_000}
            for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info'])
        ]

    async def kill_process(self, pid_or_name: str | int) -> bool:
        for p in psutil.process_iter(['pid', 'name']):
            if p.pid == pid_or_name or p.name() == pid_or_name:
                p.kill()
                return True
        return False

    # ── File System ──────────────────────────────────────────────
    async def open_folder(self, path: str):
        cmds = {"Linux": "xdg-open", "Windows": "explorer", "Darwin": "open"}
        subprocess.Popen([cmds[self.OS], path])

    async def watch_path(self, path: str, callback):
        """Watch a file/folder for changes"""
        import watchdog.observers as observers
        from watchdog.events import FileSystemEventHandler

        class Handler(FileSystemEventHandler):
            def on_modified(self, event):
                callback(event)

        observer = observers.Observer()
        observer.schedule(Handler(), path, recursive=True)
        observer.start()
        return observer
```

### 3.2 Natural Language → OS Action Examples

```
User: "open coppeliasim with the maze scene"
  → DesktopAgent.open_simulation("coppeliasim", "maze_3x3.ttt")
  → Confirms: "Opening CoppeliaSim with maze_3x3.ttt. ✅ Proceed? [y/N]"
  → Opens CoppeliaSim → waits 3s → takes screenshot → confirms loaded

User: "open chrome and go to the ROS2 documentation"
  → DesktopAgent.open_app("chrome")
  → Waits 2s for browser → pyautogui types URL → navigates
  → Confirms: "Chrome opened at https://docs.ros.org ✅"

User: "show me what's on screen right now"
  → DesktopAgent.screenshot()
  → Sends to Gemini Flash vision
  → Returns: "I see CoppeliaSim open with a TurtleBot3 in a maze.
              The robot appears to be at position (2,1).
              The SLAM map shows 60% of the maze explored."

User: "take a screenshot of coppeliasim and analyze it"
  → Finds CoppeliaSim window → captures it → AI analysis →
  → Creates analysis_report.md with findings
```

---

## 4. INTERACTIVE CLI — CLAUDE CODE STYLE

### 4.1 Interactive Prompt Engine

```rust
// cli/src/interactive/prompt.rs
use std::io::{self, Write};

pub enum PromptResult {
    Yes,
    No,
    Choice(usize),
    Text(String),
    Cancelled,
}

pub struct InteractivePrompt;

impl InteractivePrompt {

    /// Simple yes/no confirmation
    /// "Flash firmware to /dev/ttyUSB0? [Y/n]:"
    pub fn confirm(question: &str, default_yes: bool) -> bool {
        let suffix = if default_yes { "[Y/n]" } else { "[y/N]" };
        print!("\n  ⚡ {} {}: ", question, suffix);
        io::stdout().flush().unwrap();
        let mut input = String::new();
        io::stdin().read_line(&mut input).unwrap();
        let trimmed = input.trim().to_lowercase();
        match trimmed.as_str() {
            "y" | "yes" => true,
            "n" | "no" => false,
            "" => default_yes,
            _ => default_yes,
        }
    }

    /// Multi-choice numbered picker
    pub fn pick(question: &str, options: &[&str]) -> Option<usize> {
        println!("\n  ❓ {}", question);
        for (i, opt) in options.iter().enumerate() {
            println!("     [{}] {}", i + 1, opt);
        }
        println!("     [0] Cancel");
        print!("\n  > ");
        io::stdout().flush().unwrap();
        let mut input = String::new();
        io::stdin().read_line(&mut input).unwrap();
        match input.trim().parse::<usize>() {
            Ok(0) => None,
            Ok(n) if n <= options.len() => Some(n - 1),
            _ => None,
        }
    }

    /// Danger warning before risky actions
    pub fn danger_confirm(action: &str, consequence: &str) -> bool {
        println!("\n  🔴 DANGER: {}", action);
        println!("  ⚠️  This will: {}", consequence);
        println!("  Type 'confirm' to proceed or press Enter to cancel:");
        print!("\n  > ");
        io::stdout().flush().unwrap();
        let mut input = String::new();
        io::stdin().read_line(&mut input).unwrap();
        input.trim() == "confirm"
    }

    /// Show diff before applying file changes
    pub fn show_diff_confirm(file: &str, before: &str, after: &str) -> bool {
        println!("\n  📝 Changes to {}:", file);
        println!("  ─────────────────────────");
        for line in before.lines() {
            println!("  \x1b[31m- {}\x1b[0m", line);
        }
        for line in after.lines() {
            println!("  \x1b[32m+ {}\x1b[0m", line);
        }
        println!("  ─────────────────────────");
        Self::confirm("Apply these changes?", true)
    }

    /// Free text input with prompt
    pub fn text_input(prompt: &str) -> String {
        print!("\n  📝 {}: ", prompt);
        io::stdout().flush().unwrap();
        let mut input = String::new();
        io::stdin().read_line(&mut input).unwrap();
        input.trim().to_string()
    }
}
```

### 4.2 Claude Code Style — AETHER Interaction Flow

```
┌─────────────────────────────────────────────────────┐
│  AETHER v2.0  │  Robot: TurtleBot3  │  🟢 Connected │
│─────────────────────────────────────────────────────│
│                                                     │
│  > open simulation for maze solving                 │
│                                                     │
│  ❓ Which simulation engine do you want to use?     │
│     [1] CoppeliaSim  (recommended — full control)   │
│     [2] Gazebo       (ROS2 integration)             │
│     [3] PyBullet     (fastest)                      │
│     [4] Webots                                      │
│                                                     │
│  > 1                                                │
│                                                     │
│  ❓ Which maze scene?                               │
│     [1] maze_3x3.ttt     (simple — EYRC beginner)  │
│     [2] maze_5x5.ttt     (medium)                  │
│     [3] obstacle_course  (dynamic obstacles)        │
│     [4] Open from path   (drag & drop your .ttt)   │
│     [5] Let AI generate  (describe the maze)        │
│                                                     │
│  > 1                                                │
│                                                     │
│  ⚡ About to:                                       │
│     1. Launch CoppeliaSim                           │
│     2. Load maze_3x3.ttt                            │
│     3. Connect ZMQ API (port 23000)                 │
│     4. Start AETHER control loop                    │
│                                                     │
│  Proceed? [Y/n]: Y                                  │
│                                                     │
│  ✅ CoppeliaSim launched (PID: 12847)               │
│  ✅ Scene loaded: maze_3x3.ttt                      │
│  ✅ ZMQ connected (port 23000)                      │
│  ✅ Control loop started at 50Hz                    │
│                                                     │
│  📸 Taking simulation screenshot for analysis...    │
│  🤖 SENTINEL: "Maze loaded. Robot at start pos.     │
│                LiDAR initialized. 9 walls detected" │
│                                                     │
│  Ready. What should the robot do?                   │
│  > _                                                │
└─────────────────────────────────────────────────────┘
```

### 4.3 Drag & Drop / Path Input Handler

```python
# core/tools/path_handler.py
import os
import glob
from pathlib import Path

class PathInputHandler:
    """
    Handles simulation file input from:
    1. Drag-and-drop (terminal receives the path)
    2. Direct path typing
    3. Scene name (searches AETHER library)
    4. URL (downloads and caches)
    """

    SUPPORTED_EXTENSIONS = {
        ".ttt":  "coppeliasim",
        ".sdf":  "gazebo",
        ".world":"gazebo",
        ".wbt":  "webots",
        ".urdf": "urdf",
        ".xacro":"urdf",
        ".py":   "pybullet",
        ".xml":  "mjcf",  # MuJoCo
    }

    SCENE_LIBRARY = Path(__file__).parent.parent.parent / "sim"

    def resolve(self, raw_input: str) -> dict:
        """
        Takes raw user input (dropped path, name, URL) and resolves
        to an absolute path + engine type.
        """
        # Strip surrounding quotes (drag-and-drop on some terminals adds them)
        raw = raw_input.strip().strip("'\"")

        # Case 1: Already a valid absolute path
        if os.path.exists(raw):
            return self._classify(Path(raw))

        # Case 2: Search AETHER scene library
        matches = list(self.SCENE_LIBRARY.rglob(f"*{raw}*"))
        if matches:
            return self._classify(matches[0])

        # Case 3: URL — download
        if raw.startswith("http"):
            return self._download_and_classify(raw)

        # Case 4: Not found
        return {"error": f"Could not find scene: {raw}"}

    def _classify(self, path: Path) -> dict:
        ext = path.suffix.lower()
        engine = self.SUPPORTED_EXTENSIONS.get(ext, "unknown")
        return {
            "path":   str(path.resolve()),
            "engine": engine,
            "name":   path.stem,
            "size_kb": path.stat().st_size // 1024,
        }

    def _download_and_classify(self, url: str) -> dict:
        import urllib.request
        import tempfile
        suffix = "." + url.split(".")[-1]
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
            urllib.request.urlretrieve(url, f.name)
            return self._classify(Path(f.name))
```

---

## 5. MICROCONTROLLER COMMUNICATION HUB

### 5.1 Unified MCU Bus

```python
# core/hardware/mcu_hub.py
import asyncio
import serial
import serial.tools.list_ports
import websockets
import paho.mqtt.client as mqtt
from dataclasses import dataclass
from enum import Enum

class ConnType(Enum):
    USB_SERIAL = "usb"
    WIFI_WEBSOCKET = "ws"
    WIFI_MQTT = "mqtt"
    BLUETOOTH = "ble"

@dataclass
class MCUDevice:
    id: str
    name: str
    conn_type: ConnType
    address: str         # port path or IP
    baud_rate: int = 115200
    connected: bool = False
    last_seen: float = 0.0
    telemetry: dict = None

class MCUHub:
    """
    Central hub for ALL microcontroller connections.
    USB serial, WiFi WebSocket, MQTT, BLE — unified interface.
    """

    def __init__(self):
        self.devices: dict[str, MCUDevice] = {}
        self._serial_conns: dict[str, serial.Serial] = {}
        self._ws_conns: dict[str, websockets.WebSocketClientProtocol] = {}
        self._mqtt_client = mqtt.Client()
        self._log_queue: asyncio.Queue = asyncio.Queue()

    # ── Discovery ───────────────────────────────────────────────
    async def scan_all(self) -> list[MCUDevice]:
        """Scan USB + WiFi simultaneously"""
        usb_task   = asyncio.create_task(self._scan_usb())
        wifi_task  = asyncio.create_task(self._scan_wifi())
        results = await asyncio.gather(usb_task, wifi_task)
        all_devices = [d for sublist in results for d in sublist]
        for d in all_devices:
            self.devices[d.id] = d
        return all_devices

    async def _scan_usb(self) -> list[MCUDevice]:
        devices = []
        for port in serial.tools.list_ports.comports():
            name = port.description or port.device
            device = MCUDevice(
                id=f"usb_{port.device.replace('/', '_')}",
                name=name,
                conn_type=ConnType.USB_SERIAL,
                address=port.device,
            )
            devices.append(device)
        return devices

    async def _scan_wifi(self) -> list[MCUDevice]:
        """mDNS + ping sweep for ESP32/RPi devices"""
        import subprocess
        devices = []
        # Try mDNS for common robotics device names
        mdns_names = ["aether-mcu.local", "esp32.local", "raspberrypi.local", "robot.local"]
        for mdns in mdns_names:
            try:
                result = subprocess.run(["avahi-resolve", "-n", mdns],
                                        capture_output=True, text=True, timeout=2)
                if result.returncode == 0:
                    ip = result.stdout.split()[-1]
                    devices.append(MCUDevice(
                        id=f"wifi_{mdns.replace('.', '_')}",
                        name=mdns,
                        conn_type=ConnType.WIFI_WEBSOCKET,
                        address=ip,
                    ))
            except Exception:
                pass
        return devices

    # ── Connect ────────────────────────────────────────────────
    async def connect(self, device_id: str) -> bool:
        device = self.devices.get(device_id)
        if not device:
            return False

        if device.conn_type == ConnType.USB_SERIAL:
            return await self._connect_serial(device)
        elif device.conn_type == ConnType.WIFI_WEBSOCKET:
            return await self._connect_websocket(device)
        elif device.conn_type == ConnType.WIFI_MQTT:
            return await self._connect_mqtt(device)
        return False

    async def _connect_serial(self, device: MCUDevice) -> bool:
        try:
            ser = serial.Serial(device.address, device.baud_rate, timeout=1)
            self._serial_conns[device.id] = ser
            device.connected = True
            asyncio.create_task(self._serial_reader(device.id, ser))
            return True
        except serial.SerialException as e:
            await self._log(device.id, f"Serial connect failed: {e}", "ERROR")
            return False

    async def _connect_websocket(self, device: MCUDevice) -> bool:
        try:
            uri = f"ws://{device.address}:81"
            ws = await websockets.connect(uri, ping_interval=5)
            self._ws_conns[device.id] = ws
            device.connected = True
            asyncio.create_task(self._ws_reader(device.id, ws))
            return True
        except Exception as e:
            await self._log(device.id, f"WebSocket connect failed: {e}", "ERROR")
            return False

    # ── Send Command ───────────────────────────────────────────
    async def send(self, device_id: str, command: str | dict) -> bool:
        """Send command to any connected MCU"""
        import json
        payload = json.dumps(command) if isinstance(command, dict) else command

        device = self.devices.get(device_id)
        if not device or not device.connected:
            return False

        if device.conn_type == ConnType.USB_SERIAL:
            ser = self._serial_conns.get(device_id)
            if ser:
                ser.write((payload + "\n").encode())
                return True

        elif device.conn_type == ConnType.WIFI_WEBSOCKET:
            ws = self._ws_conns.get(device_id)
            if ws:
                await ws.send(payload)
                return True

        return False

    async def broadcast(self, command: str | dict):
        """Send same command to ALL connected MCUs"""
        tasks = [self.send(did, command) for did in self.devices if self.devices[did].connected]
        await asyncio.gather(*tasks)

    # ── Log System ─────────────────────────────────────────────
    async def _serial_reader(self, device_id: str, ser: serial.Serial):
        while True:
            try:
                if ser.in_waiting:
                    line = ser.readline().decode("utf-8", errors="replace").strip()
                    await self._log(device_id, line, "SERIAL")
            except Exception:
                break
            await asyncio.sleep(0.01)

    async def _ws_reader(self, device_id: str, ws):
        async for message in ws:
            await self._log(device_id, message, "WIFI")

    async def _log(self, device_id: str, message: str, source: str = "INFO"):
        import time
        entry = {
            "timestamp": time.time(),
            "device":    device_id,
            "source":    source,
            "message":   message,
        }
        await self._log_queue.put(entry)
        # Write to per-device log file
        log_path = f"logs/mcu/{device_id}.log"
        import os
        os.makedirs("logs/mcu", exist_ok=True)
        with open(log_path, "a") as f:
            f.write(f"[{entry['timestamp']:.3f}] [{source}] {message}\n")
```

### 5.2 MCU CLI Panel

```
┌─────────────────── MCU DEVICES ────────────────────┐
│  [USB] Arduino Uno   /dev/ttyUSB0  🟢 Connected     │
│        Last: "DIST:23.4,L:150,R:150"               │
│                                                     │
│  [USB] STM32F4       /dev/ttyACM0  🟢 Connected     │
│        Last: "V:0.5,W:0.0,ENC:1240,1238"           │
│                                                     │
│  [WiFi] ESP32-Robot  192.168.1.105 🟢 Connected     │
│         Last: "heap:45320,batt:3.7V,dist:31cm"     │
│                                                     │
│  [WiFi] RPi4         raspberrypi   🟢 SSH Active    │
│         Last: "ROS2 Humble running"                 │
│                                                     │
│  [----] ESP8266      (scanning...) 🟡 Searching     │
│                                                     │
│  Cmd: broadcast {"cmd":"stop"}  [Enter]            │
└─────────────────────────────────────────────────────┘
```

---

## 6. SIMULATION WRAPPER SYSTEM

### 6.1 Auto-Generated Wrapper Files

When AETHER opens a simulation, it automatically generates a Python wrapper:

```python
# Generated wrapper: sim/wrappers/maze_3x3_wrapper.py
# Auto-generated by AETHER HERALD on 2025-04-07
# Scene: maze_3x3.ttt | Engine: CoppeliaSim | Robot: TurtleBot3

from core.tools.sim.coppeliasim import CoppeliaSimAdapter
from core.hardware.mcu_hub import MCUHub
from core.llm.openrouter_client import OpenRouterClient
import asyncio

class Maze3x3Simulation:
    """
    AETHER Simulation Wrapper for: maze_3x3.ttt
    Provides high-level control + AI analysis for this specific scene.
    """

    SCENE_PATH  = "sim/coppeliasim/navigation/maze_3x3.ttt"
    ROBOT_NAME  = "/TurtleBot3"
    LEFT_MOTOR  = "/LeftMotor"
    RIGHT_MOTOR = "/RightMotor"
    LIDAR       = "/LidarSensor"
    CAMERA      = "/Camera"

    def __init__(self):
        self.sim  = CoppeliaSimAdapter()
        self.llm  = OpenRouterClient()
        self.mcu  = MCUHub()
        self._running = False

    async def start(self) -> None:
        await self.sim.connect()
        await self.sim.load_scene(self.SCENE_PATH)
        print(f"✅ Maze 3×3 loaded. Robot: {self.ROBOT_NAME}")

    async def drive(self, left_vel: float, right_vel: float) -> None:
        await self.sim.set_joint_velocity(self.LEFT_MOTOR, left_vel)
        await self.sim.set_joint_velocity(self.RIGHT_MOTOR, right_vel)

    async def get_lidar_scan(self) -> dict:
        return await self.sim.get_sensor_data(self.LIDAR)

    async def get_camera_frame(self) -> bytes:
        return await self.sim.get_camera_frame(self.CAMERA)

    async def analyze_state(self) -> str:
        """AI-powered analysis of current simulation state"""
        scan   = await self.get_lidar_scan()
        img, _ = await self.get_camera_frame()

        response = await self.llm.complete("analysis", [
            {"role": "system", "content": "Analyze this robot's state in a maze."},
            {"role": "user",   "content": f"LiDAR data: {scan}. Describe obstacles and suggest next action."},
        ])
        return response

    async def solve_maze_ai(self) -> None:
        """Full AI-driven maze solving loop"""
        self._running = True
        iteration = 0
        while self._running:
            scan = await self.get_lidar_scan()

            # Ask AI for next move
            prompt = f"""
            Robot in maze. LiDAR readings (distances in meters):
            Front: {scan.get('front', 'N/A')}m
            Left:  {scan.get('left', 'N/A')}m
            Right: {scan.get('right', 'N/A')}m

            Return JSON: {{"action": "forward|left|right|stop", "left_vel": float, "right_vel": float}}
            """
            response = await self.llm.complete("navigation", [
                {"role": "system", "content": "You are a maze-solving robot AI. Return only JSON."},
                {"role": "user", "content": prompt}
            ])

            import json
            cmd = json.loads(response)
            await self.drive(cmd["left_vel"], cmd["right_vel"])
            await asyncio.sleep(0.1)
            iteration += 1

    async def stop(self) -> None:
        self._running = False
        await self.drive(0, 0)
        await self.sim.disconnect()


# ── AETHER CLI usage ──────────────────────────────────
if __name__ == "__main__":
    async def main():
        sim = Maze3x3Simulation()
        await sim.start()

        print("What should the robot do?")
        print("[1] Manual drive  [2] AI maze solving  [3] Analyze state")
        choice = input("> ")

        if choice == "1":
            # Manual drive mode
            while True:
                cmd = input("cmd (w/a/s/d/q): ")
                if cmd == "q": break
                actions = {"w":(2,2), "a":(-1,1), "d":(1,-1), "s":(-2,-2)}
                if cmd in actions:
                    await sim.drive(*actions[cmd])
        elif choice == "2":
            await sim.solve_maze_ai()
        elif choice == "3":
            analysis = await sim.analyze_state()
            print(f"\n🤖 AI Analysis:\n{analysis}")

        await sim.stop()

    asyncio.run(main())
```

---

## 7. SCREENSHOT ANALYSIS PIPELINE

```python
# core/vision/sim_analyst.py
import mss
import numpy as np
import cv2
import base64
import time
from pathlib import Path
from core.llm.openrouter_client import OpenRouterClient

class SimulationAnalyst:
    """
    Takes screenshots of any simulation window and performs AI analysis.
    Integrates with oneshot.zip for manual captures and mss for auto-capture.
    """

    OUTPUT_DIR = Path("logs/screenshots")

    def __init__(self, llm: OpenRouterClient):
        self.llm = llm
        self.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    async def capture_window(self, window_title: str) -> np.ndarray:
        """Capture a specific application window"""
        import subprocess
        # Get window geometry using xdotool (Linux)
        try:
            wid = subprocess.check_output(
                ["xdotool", "search", "--name", window_title],
                text=True
            ).strip().split("\n")[0]
            geo = subprocess.check_output(
                ["xdotool", "getwindowgeometry", wid],
                text=True
            )
            # Parse geometry
            import re
            pos  = re.search(r"Position: (\d+),(\d+)", geo)
            size = re.search(r"Geometry: (\d+)x(\d+)", geo)
            if pos and size:
                region = {
                    "top": int(pos.group(2)),
                    "left": int(pos.group(1)),
                    "width": int(size.group(1)),
                    "height": int(size.group(2)),
                }
                with mss.mss() as sct:
                    img = sct.grab(region)
                    return np.array(img)
        except Exception:
            pass
        # Fallback: full screen
        with mss.mss() as sct:
            return np.array(sct.grab(sct.monitors[0]))

    def save_screenshot(self, img: np.ndarray, label: str = "") -> Path:
        ts = time.strftime("%Y%m%d_%H%M%S")
        fname = self.OUTPUT_DIR / f"sim_{ts}_{label}.png"
        cv2.imwrite(str(fname), img)
        return fname

    def img_to_base64(self, img: np.ndarray) -> str:
        _, buffer = cv2.imencode(".png", img)
        return base64.b64encode(buffer).decode("utf-8")

    async def analyze(
        self,
        img: np.ndarray,
        context: str = "",
        save: bool = True,
    ) -> dict:
        """
        Full analysis pipeline:
        1. Save screenshot
        2. Send to vision LLM (Gemini Flash — supports vision)
        3. Return structured analysis report
        """
        if save:
            path = self.save_screenshot(img, "analysis")

        img_b64 = self.img_to_base64(img)

        ANALYSIS_PROMPT = f"""
You are SENTINEL, analyzing a robot simulation screenshot.
Context: {context}

Analyze and report:
1. SIMULATION STATE: What simulation software is open? What scene/world?
2. ROBOT POSITION: Where is the robot? Approximate coordinates if visible.
3. SENSOR READINGS: Any visible sensor data, maps, or visualizations?
4. OBSTACLES: Identify obstacles, walls, objects in the environment.
5. NAVIGATION STATUS: Is the robot stuck? Moving? Goal reached?
6. ANOMALIES: Any errors, warnings, or unexpected states?
7. RECOMMENDED ACTION: What should the robot do next?

Return a JSON report with these exact keys:
{{
  "sim_software": "...",
  "scene_name": "...",
  "robot_position": "...",
  "obstacles_detected": int,
  "navigation_status": "moving|stuck|goal_reached|idle",
  "anomalies": ["..."],
  "recommended_action": "...",
  "confidence": 0.0-1.0,
  "summary": "one sentence"
}}
"""

        # Use Gemini Flash (supports vision, free)
        response = await self.llm.client.chat.completions.create(
            model="google/gemini-2.0-flash-exp:free",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text",       "text": ANALYSIS_PROMPT},
                    {"type": "image_url",  "image_url": {"url": f"data:image/png;base64,{img_b64}"}},
                ]
            }],
            max_tokens=1000,
        )

        import json
        raw = response.choices[0].message.content
        try:
            result = json.loads(raw.replace("```json", "").replace("```", "").strip())
        except json.JSONDecodeError:
            result = {"raw": raw, "summary": raw[:200]}

        # Generate markdown report
        report_path = self.OUTPUT_DIR / f"analysis_{time.strftime('%Y%m%d_%H%M%S')}.md"
        self._write_report(result, report_path, path if save else None)

        return result

    def _write_report(self, analysis: dict, report_path: Path, screenshot_path: Path = None):
        lines = [
            f"# AETHER Simulation Analysis Report",
            f"**Generated**: {time.strftime('%Y-%m-%d %H:%M:%S')}",
            f"",
            f"## Summary",
            f"{analysis.get('summary', 'N/A')}",
            f"",
            f"## Details",
            f"| Field | Value |",
            f"|-------|-------|",
        ]
        for k, v in analysis.items():
            if k != "summary":
                lines.append(f"| {k} | {v} |")

        if screenshot_path:
            lines += ["", f"## Screenshot", f"![sim]({screenshot_path})"]

        report_path.write_text("\n".join(lines))
        print(f"📄 Analysis report saved: {report_path}")
```

---

## 8. LEARNING SYSTEM — ROS · ROS2 · EMBEDDED

### 8.1 Curriculum Structure

```
learn/
├── ros2/
│   ├── 01_intro_to_ros2.md
│   ├── 02_nodes_and_topics.md
│   ├── 03_publishers_subscribers.md
│   ├── 04_services_and_actions.md
│   ├── 05_launch_files.md
│   ├── 06_parameters.md
│   ├── 07_tf2_transforms.md
│   ├── 08_nav2_navigation.md
│   ├── 09_slam_toolbox.md
│   ├── 10_sensor_fusion.md
│   └── exercises/
│       ├── ex01_hello_robot.py
│       ├── ex02_move_turtlebot.py
│       └── ex03_slam_map.py
├── embedded/
│   ├── 01_arduino_basics.md
│   ├── 02_sensors_actuators.md
│   ├── 03_serial_communication.md
│   ├── 04_esp32_wifi.md
│   ├── 05_stm32_hal.md
│   ├── 06_rtos_basics.md
│   ├── 07_pid_controllers.md
│   ├── 08_motor_drivers.md
│   └── exercises/
│       ├── ex01_blink_led.ino
│       ├── ex02_read_ultrasonic.ino
│       └── ex03_pid_motor.ino
├── coppeliasim/
│   ├── 01_interface_tour.md
│   ├── 02_scene_creation.md
│   ├── 03_robot_control_python.md
│   ├── 04_sensors_in_sim.md
│   └── 05_zmq_api_deep_dive.md
├── eyrc_prep/
│   ├── 01_eyrc_overview.md
│   ├── 02_sample_problems.md
│   ├── 03_solution_strategies.md
│   └── challenges/
│       ├── challenge_maze.py
│       ├── challenge_pick_place.py
│       └── challenge_navigation.py
└── references/
    ├── ros2_cheatsheet.md
    ├── arduino_pinout.md
    └── common_errors.md
```

### 8.2 Interactive Lesson Player

```python
# core/learning/lesson_player.py

class LessonPlayer:
    """
    Interactive lesson system with:
    - AI explanation of concepts
    - Live code execution
    - Quiz questions
    - Progress tracking
    """

    async def run_lesson(self, lesson_path: str):
        import json
        from pathlib import Path

        content = Path(lesson_path).read_text()
        sections = self._parse_lesson(content)

        for section in sections:
            print(f"\n{'─'*50}")
            print(f"📚 {section['title']}")
            print(f"{'─'*50}\n")
            print(section['content'])

            if section.get('code'):
                run = InteractivePrompt.confirm("Run this code example?", True)
                if run:
                    exec(section['code'])

            if section.get('quiz'):
                await self._run_quiz(section['quiz'])

            input("\nPress Enter for next section...")

    async def ask_aether(self, question: str) -> str:
        """Ask AETHER to explain any concept"""
        response = await self.llm.complete("analysis", [
            {"role": "system", "content": """
You are AETHER's learning assistant. Explain robotics concepts clearly with:
1. Simple explanation (2-3 sentences)
2. Analogy to everyday life
3. Short code example if relevant
4. Common pitfalls to avoid
"""},
            {"role": "user", "content": question}
        ])
        return response
```

### 8.3 AETHER Learn Command

```
> aether learn

  📚 AETHER LEARNING CENTER
  ─────────────────────────────────────────

  [1] 🤖 ROS2 Fundamentals         (10 lessons)
  [2] ⚙️  Embedded Systems          (8 lessons)
  [3] 🎮 CoppeliaSim Mastery       (5 lessons)
  [4] 🏆 EYRC Preparation          (4 challenges)
  [5] 💬 Ask AETHER anything        (AI tutor)
  [6] 📈 My Progress               (view stats)

  > 5

  Ask me anything about ROS2, embedded systems, or robotics:
  > What is the difference between ROS topic and ROS service?

  🤖 AETHER explains:
  ─────────────────────
  A ROS2 Topic is a one-way continuous data stream — like a radio
  broadcast. Publishers send, subscribers receive, no acknowledgement.
  Use for sensor data (LiDAR, camera, IMU).

  A ROS2 Service is a request/response — like a phone call.
  Client sends request, server must reply. Use for commands that need
  confirmation ("is the arm at target position?").

  Analogy: Topic = TV broadcast, Service = phone call.

  Code example:
  publisher = node.create_publisher(String, '/my_topic', 10)
  client    = node.create_client(SetBool, '/enable_motor')
  ─────────────────────
```

---

## 9. HOST DEVICE CONTROL TOOLKIT

### 9.1 Full Tool Registry

```python
# core/tools/host_control.py
"""
AETHER can control the host device with these tools.
All actions logged. Dangerous actions require confirmation.
"""

TOOLS = {
    # ── Screen ──────────────────────────────
    "screenshot":      "Capture full screen or window",
    "find_window":     "Find window by title",
    "focus_window":    "Bring window to foreground",
    "resize_window":   "Resize a window",
    "close_window":    "Close a window (with confirm)",

    # ── Input Automation ────────────────────
    "mouse_click":     "Click at screen coordinates",
    "mouse_move":      "Move mouse to coordinates",
    "mouse_scroll":    "Scroll at position",
    "type_text":       "Type text into active window",
    "key_press":       "Press keyboard key/shortcut",
    "drag_drop":       "Drag from A to B",

    # ── App Control ─────────────────────────
    "open_app":        "Launch application by name",
    "close_app":       "Close application by name/PID",
    "list_processes":  "List running processes",
    "kill_process":    "Kill process (with confirm)",

    # ── File System ─────────────────────────
    "read_file":       "Read file contents",
    "write_file":      "Write to file (diff preview)",
    "copy_file":       "Copy file",
    "delete_file":     "Delete file (with confirm)",
    "list_dir":        "List directory contents",
    "search_files":    "Search for files by pattern",
    "watch_dir":       "Monitor directory for changes",
    "open_in_editor":  "Open file in VSCode/editor",

    # ── Network ─────────────────────────────
    "ping":            "Ping a host",
    "port_scan":       "Scan open ports on device",
    "ssh_connect":     "SSH into remote device",
    "curl_request":    "Make HTTP request",

    # ── System ──────────────────────────────
    "get_cpu_usage":   "Get CPU usage percent",
    "get_ram_usage":   "Get RAM usage",
    "get_disk_usage":  "Get disk space",
    "get_usb_devices": "List connected USB devices",
    "set_volume":      "Set system volume",
    "show_notification": "Show desktop notification",
    "run_command":     "Execute shell command (with confirm)",
    "clipboard_read":  "Read clipboard content",
    "clipboard_write": "Write to clipboard",
}
```

### 9.2 CoppeliaSim — Full API Access

```python
# core/tools/sim/coppeliasim_full.py
"""
Complete CoppeliaSim ZMQ Remote API wrapper.
AETHER has access to EVERY CoppeliaSim function.
"""

COPPELIASIM_API_COVERAGE = """
SCENE MANAGEMENT:
  sim.loadScene(path)              → Load .ttt scene
  sim.saveScene(path)             → Save current scene
  sim.closeScene()                → Close scene
  sim.newScene()                  → Create new empty scene
  sim.startSimulation()           → Start sim
  sim.stopSimulation()            → Stop sim
  sim.pauseSimulation()           → Pause sim
  sim.getSimulationState()        → Get state

OBJECT OPERATIONS:
  sim.getObject(name)             → Get object handle
  sim.createPrimitive(type, size) → Create box/sphere/cylinder
  sim.setObjectPosition(h, pos)   → Move object
  sim.setObjectOrientation(h, ori)→ Rotate object
  sim.getObjectPosition(h)        → Read position
  sim.getObjectVelocity(h)        → Read velocity
  sim.setObjectParent(h, parent)  → Set hierarchy
  sim.removeObject(h)             → Delete object
  sim.copyObjects([h], reset)     → Duplicate objects
  sim.setShapeColor(h, nil, 1, c) → Set color

JOINT CONTROL:
  sim.setJointTargetVelocity(h,v) → Set joint velocity
  sim.setJointTargetPosition(h,p) → Set joint position
  sim.getJointPosition(h)         → Read joint angle
  sim.getJointVelocity(h)         → Read joint speed
  sim.setJointForce(h, f)         → Apply joint torque

SENSOR READING:
  sim.readProximitySensor(h)      → Read proximity/ultrasonic
  sim.readVisionSensor(h)         → Read vision sensor
  sim.getVisionSensorImg(h)       → Get camera image
  sim.checkVisionSensorEx(h, ...) → Advanced vision check
  sim.getVisionSensorCharImage(h) → Raw image bytes
  sim.readForceSensor(h)          → Read force/torque
  sim.getLightParameters(h)       → Read light sensor

PATH PLANNING:
  sim.computePath(...)            → Compute robot path
  sim.getPathInterpolatedConfig() → Interpolate along path

PHYSICS:
  sim.addForceAndTorque(h, f, t)  → Apply force
  sim.setShapeMass(h, mass)       → Set mass
  sim.setShapeDynamicParameter()  → Set physics params

SCRIPTS:
  sim.setScriptStringParameter()  → Set script param
  sim.callScriptFunction()        → Call Lua function
  sim.executeScript(code)         → Run Lua code live

CAMERAS:
  sim.getVisionSensorImg(h)       → Get image
  sim.setVisionSensorImg(h, img)  → Set image (texture)
  sim.createVisionSensor(...)     → Create new camera

IMPORT/EXPORT:
  sim.importShape(mode, path, ...)→ Import .obj/.stl mesh
  sim.exportMesh(h, path, ...)    → Export mesh
  sim.importUrdf(path)            → Import URDF
"""
```

---

## 10. ALL LOGS ARCHITECTURE

```
logs/
├── aether.log                    # Main AETHER system log
├── agents/
│   ├── oracle.log                # ORACLE planning decisions
│   ├── herald.log                # HERALD code generation
│   ├── sentinel.log              # SENTINEL analysis + fixes
│   ├── navigator.log             # NAVIGATOR path planning
│   └── sensor.log                # SENSOR fusion data
├── mcu/
│   ├── usb_ttyUSB0.log           # Per-device serial logs
│   ├── usb_ttyACM0.log
│   ├── wifi_esp32_192_168_1_105.log
│   └── wifi_raspberrypi.log
├── sim/
│   ├── coppeliasim.log           # CoppeliaSim events
│   ├── gazebo.log                # Gazebo events
│   └── sessions/
│       ├── 20250407_143022.log   # Per-session sim logs
│       └── ...
├── screenshots/
│   ├── sim_20250407_143022.png   # Auto-captured screenshots
│   └── analysis_20250407_143100.md  # AI analysis reports
├── llm/
│   ├── requests.log              # All LLM requests
│   ├── responses.log             # All LLM responses
│   └── tokens.log                # Token usage tracking
├── host/
│   ├── desktop.log               # Desktop automation actions
│   ├── filesystem.log            # File operations
│   └── processes.log             # Process management
└── ros2/
    ├── topics.log                # ROS2 topic messages
    ├── nodes.log                 # Node start/stop events
    └── tf.log                    # Transform events
```

### 10.1 Structured Log Format

```python
# core/logging/logger.py
import structlog
import json
import time

log = structlog.get_logger()

class AetherLogger:
    def __init__(self, component: str):
        self.component = component

    def info(self, event: str, **kwargs):
        self._write("INFO", event, **kwargs)

    def warn(self, event: str, **kwargs):
        self._write("WARN", event, **kwargs)

    def error(self, event: str, **kwargs):
        self._write("ERROR", event, **kwargs)

    def _write(self, level: str, event: str, **kwargs):
        entry = {
            "ts":        time.time(),
            "level":     level,
            "component": self.component,
            "event":     event,
            **kwargs,
        }
        # Write to component-specific log file
        log_path = f"logs/{self.component.lower()}/{time.strftime('%Y%m%d')}.log"
        with open(log_path, "a") as f:
            f.write(json.dumps(entry) + "\n")
        # Also stream to CLI
        self._stream_to_cli(entry)

    def _stream_to_cli(self, entry: dict):
        # Send via gRPC to Rust CLI log panel
        pass
```

---

## 11. ONLINE RESOURCES & INTEGRATIONS

### 11.1 Documentation Sources AETHER Can Access

```python
ONLINE_RESOURCES = {
    "ROS2 Docs":           "https://docs.ros.org/en/humble/",
    "CoppeliaSim Manual":  "https://manual.coppeliarobotics.com/",
    "Arduino Reference":   "https://www.arduino.cc/reference/en/",
    "ESP-IDF Docs":        "https://docs.espressif.com/projects/esp-idf/",
    "STM32 HAL Docs":      "https://www.st.com/en/embedded-software/stm32cube-mcu-mpu-packages.html",
    "Nav2 Docs":           "https://navigation.ros.org/",
    "SLAM Toolbox":        "https://github.com/SteveMacenski/slam_toolbox",
    "PyBullet Docs":       "https://pybullet.org/wordpress/",
    "MuJoCo Docs":         "https://mujoco.readthedocs.io/",
    "OpenRouter Models":   "https://openrouter.ai/models",
    "Rivet agentOS":       "https://rivet.dev/docs/agent-os",
    "EYRC Portal":         "https://portal.e-yantra.org/",
    "ROS2 Packages":       "https://index.ros.org/",
    "URDF Tutorials":      "https://docs.ros.org/en/humble/Tutorials/Intermediate/URDF/",
}

# AETHER can fetch any of these on-demand:
# > aether docs ros2 topics
# → Fetches and summarizes the ROS2 topics documentation
# → AI explains it in simple terms with examples
```

### 11.2 Additional Capabilities AETHER Can Use

| Category | Tool / Resource | Status |
|----------|----------------|--------|
| **Code** | GitHub API (clone, search packages) | 🔴 Planned |
| **Code** | pip package auto-install | 🔴 Planned |
| **AI** | OpenRouter (free LLMs) | ✅ Integrated |
| **AI** | Ollama (local LLMs) | 🔴 Planned |
| **AI** | Gemini Flash Vision (screenshots) | ✅ Integrated |
| **Docs** | Web scraper for ROS docs | 🔴 Planned |
| **Sim** | ROS2 bag record/play | 🔴 Planned |
| **HW** | PlatformIO (multi-board flashing) | 🔴 Planned |
| **HW** | OpenOCD (JTAG debugging) | 🔴 Planned |
| **Maps** | SLAM map export (PNG/PGM) | 🔴 Planned |
| **Vision** | OpenCV image processing pipeline | 🔴 Planned |
| **RL** | Stable-Baselines3 (RL training) | 🔴 Planned |
| **Cloud** | AWS RoboMaker integration | 🔴 Future |
| **Collab** | Rivet agentOS multi-user | 🔴 Planned |
| **Monitor** | Prometheus + Grafana metrics | 🔴 Future |

---

## 12. COMPLETE MASTER TASK LIST

> All tasks unified here. Check off as you go.

### 🔧 PHASE 0 — Setup (Days 1-3)
- [ ] Init Rust workspace + Python venv
- [ ] Setup GitHub repo + .gitignore + LICENSE
- [ ] Install CoppeliaSim 4.6 Edu
- [ ] Install ROS2 Humble
- [ ] Get OpenRouter API key (free)
- [ ] Test all 5 free LLMs via curl
- [ ] Setup ChromaDB

### 🦀 PHASE 1 — Rust CLI (Week 1-2)
- [ ] Ratatui TUI layout (4-panel)
- [ ] Agent status panel with progress bars
- [ ] Log stream panel (color-coded)
- [ ] Task tree panel (collapsible)
- [ ] Sensor telemetry bar
- [ ] Input box with history (↑ arrow)
- [ ] Tab completion (scenes, ports, commands)
- [ ] Interactive prompt engine (confirm/pick/danger)
- [ ] Diff preview before file changes
- [ ] gRPC client to Python core
- [ ] Reconnect logic on core crash

### 🐍 PHASE 2 — Python Core (Week 2-4)
- [ ] FastAPI server + gRPC endpoints
- [ ] OpenRouter client (all 5 free models)
- [ ] Rate limiter + retry with backoff
- [ ] ORACLE agent (planning, DeepSeek R1)
- [ ] HERALD agent (code gen, Qwen 72B)
- [ ] SENTINEL agent (critic, Gemini Flash)
- [ ] NAVIGATOR agent (Nav2, Llama 70B)
- [ ] SENSOR agent (fusion, Gemini Flash)
- [ ] LangGraph state machine
- [ ] ChromaDB memory (episodic + procedural)
- [ ] Code sandbox (safety + timeout)
- [ ] Structured logger (all components)

### 🎮 PHASE 3 — Simulation (Week 3-5)
- [ ] CoppeliaSim ZMQ adapter (full API)
- [ ] 5 CoppeliaSim scene files (.ttt)
- [ ] EYRC arena scenes
- [ ] Gazebo Harmonic adapter
- [ ] Webots adapter
- [ ] PyBullet adapter
- [ ] Simulation factory + auto-detect
- [ ] Scene file picker (CLI menu)
- [ ] Drag-and-drop path handler
- [ ] AI scene generator (Lua/SDF from text)
- [ ] Screenshot capture pipeline (mss)
- [ ] AI analysis of screenshots (Gemini vision)
- [ ] Auto-generated wrapper files per scene
- [ ] Simulation wrapper generator (HERALD)

### 🖥️ PHASE 4 — OS Control (Week 4-5)
- [ ] DesktopAgent class (pyautogui + mss)
- [ ] App launcher (all major apps)
- [ ] Window finder (xdotool)
- [ ] Screen capture (mss)
- [ ] Mouse/keyboard automation
- [ ] File system tools (read/write/watch)
- [ ] Process manager (list/kill)
- [ ] USB hotplug detector
- [ ] Clipboard tools
- [ ] Desktop notification sender

### 🔌 PHASE 5 — MCU Hub (Week 5-6)
- [ ] USB serial auto-detect (all boards)
- [ ] MCUHub class (unified interface)
- [ ] Serial reader with log streaming
- [ ] WiFi WebSocket client
- [ ] MQTT client (for IoT MCUs)
- [ ] Multi-device simultaneous connect
- [ ] Broadcast command to all MCUs
- [ ] Per-device log files
- [ ] Arduino compile + flash pipeline
- [ ] ESP32 OTA flash
- [ ] STM32 st-flash pipeline
- [ ] MCU telemetry dashboard in CLI

### 📚 PHASE 6 — Learning System (Week 6-7)
- [ ] ROS2 curriculum (10 lessons)
- [ ] Embedded systems curriculum (8 lessons)
- [ ] CoppeliaSim mastery (5 lessons)
- [ ] EYRC challenges (4 scenarios)
- [ ] Interactive lesson player
- [ ] AI tutor (ask AETHER anything)
- [ ] Progress tracker (SQLite)
- [ ] Code snippet library

### 🧪 PHASE 7 — Testing (Week 7-8)
- [ ] E2E: "Solve the maze" → CoppeliaSim
- [ ] E2E: "Flash Arduino" → serial output
- [ ] E2E: "Open Chrome + navigate"
- [ ] E2E: "Analyze simulation screenshot"
- [ ] E2E: "Learn about ROS2 topics"
- [ ] E2E: Multi-MCU command broadcast
- [ ] Performance: CLI < 500ms startup
- [ ] Performance: LLM < 5s average
- [ ] Stability: 24hr run without crash

### 🚀 PHASE 8 — Polish & EYRC (Week 8-10)
- [ ] Demo video (5 min) — maze solving
- [ ] Demo video (3 min) — Arduino flash
- [ ] Screenshots for EYRC application
- [ ] Architecture diagram (final)
- [ ] Install script (one-line)
- [ ] aether doctor (check all deps)
- [ ] GitHub release with binary

---

## 13. ADDITIONAL CAPABILITIES ROADMAP

### Near-term (v2.1 — 1 month after launch)
- [ ] **Digital Twin sync**: live CoppeliaSim ↔ real robot sync
- [ ] **ROS2 bag replay**: analyze past sessions with AI
- [ ] **PlatformIO**: replace arduino-cli with broader support
- [ ] **URDF editor**: AI-assisted robot model editing
- [ ] **Map analyzer**: AI interprets SLAM maps
- [ ] **Behavior trees**: AI generates BT-CPP trees

### Medium-term (v2.5 — 3 months)
- [ ] **Multi-robot**: coordinate 3+ robots in one session
- [ ] **RL training**: PyBullet + Stable-Baselines3 pipeline
- [ ] **Computer vision**: OpenCV + YOLO object detection pipeline
- [ ] **Voice commands**: whisper.cpp STT → AETHER
- [ ] **Web dashboard**: React companion to CLI

### Long-term (v3.0 — 6+ months)
- [ ] **Isaac Sim**: NVIDIA GPU simulation support
- [ ] **LLM fine-tuning**: train on ROS2 + embedded codebases
- [ ] **Cloud deployment**: AETHER as a service
- [ ] **Marketplace**: community sim scenes + robot configs

---

*AETHER MASTER v2.0 | Mohit Singh | April 2025 | MIT License*
*Single source of truth — all features, all tasks, all capabilities*
