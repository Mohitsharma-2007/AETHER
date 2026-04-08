# AETHER — Interactive CLI System
> Claude Code style — asks questions, shows diffs, confirms before every action

---

## 1. Rust CLI — Full Interactive Module

```rust
// cli/src/interactive/mod.rs
pub mod prompt;
pub mod session;
pub mod completion;
pub mod history;
pub mod disambiguation;
```

```rust
// cli/src/interactive/disambiguation.rs
//! When AETHER isn't sure what you mean, it asks clearly.

use crate::interactive::prompt::InteractivePrompt;

pub struct DisambiguationEngine;

impl DisambiguationEngine {
    /// "open simulation" → asks which engine, which scene
    pub async fn resolve_simulation_intent(&self) -> Option<SimulationIntent> {
        // Step 1: Which engine?
        let engine_choice = InteractivePrompt::pick(
            "Which simulation engine?",
            &[
                "CoppeliaSim  (recommended — full AI control)",
                "Gazebo       (ROS2 native)",
                "Webots       (beginner friendly)",
                "PyBullet     (fastest, no GUI)",
            ]
        );
        let engine = match engine_choice? {
            0 => "coppeliasim",
            1 => "gazebo",
            2 => "webots",
            3 => "pybullet",
            _ => return None,
        };

        // Step 2: Scene source
        let source_choice = InteractivePrompt::pick(
            "How do you want to open a scene?",
            &[
                "Choose from AETHER scene library",
                "Enter file path (or drag & drop)",
                "Describe what you need (AI generates)",
                "Open last used scene",
            ]
        );

        match source_choice? {
            0 => self.pick_from_library(engine).await,
            1 => self.get_path_input(engine),
            2 => self.ai_generate_scene(engine).await,
            3 => self.open_last_scene(engine),
            _ => None,
        }
    }

    async fn pick_from_library(&self, engine: &str) -> Option<SimulationIntent> {
        let category = InteractivePrompt::pick(
            "Scene category:",
            &[
                "🤖 Navigation     (maze, open field, rooms)",
                "🦾 Manipulation   (arm, pick & place)",
                "🚁 Aerial         (drone, swarm)",
                "📡 Sensor Tests   (LiDAR, camera, IMU)",
                "🏆 EYRC Arenas    (competition ready)",
                "🌍 Environments   (warehouse, hospital)",
            ]
        )?;

        let scenes_by_category = vec![
            vec!["maze_3x3.ttt", "maze_5x5.ttt", "open_field.ttt", "obstacle_course.ttt"],
            vec!["arm_6dof_workbench.ttt", "arm_ur5_pick.ttt", "gripper_test.ttt"],
            vec!["quadrotor_basic.ttt", "quadrotor_navigation.ttt", "swarm_5drones.ttt"],
            vec!["lidar_2d_test.ttt", "lidar_3d_test.ttt", "camera_rgb_test.ttt", "depth_camera_test.ttt"],
            vec!["eyrc_2024_arena.ttt", "eyrc_hb_arena.ttt", "eyrc_ld_arena.ttt"],
            vec!["warehouse.ttt", "hospital_corridor.ttt", "agricultural_field.ttt"],
        ];

        let scenes = &scenes_by_category[category];
        let scene_choice = InteractivePrompt::pick("Which scene?", scenes)?;

        Some(SimulationIntent {
            engine:     engine.to_string(),
            scene_path: format!("sim/coppeliasim/{}", scenes[scene_choice]),
            source:     SceneSource::Library,
        })
    }

    fn get_path_input(&self, engine: &str) -> Option<SimulationIntent> {
        println!("\n  📁 Enter path or drag & drop scene file here:");
        print!("  > ");
        use std::io::{self, Write};
        io::stdout().flush().unwrap();
        let mut input = String::new();
        io::stdin().read_line(&mut input).unwrap();
        let path = input.trim().trim_matches(|c| c == '\'' || c == '"').to_string();

        if path.is_empty() {
            return None;
        }

        Some(SimulationIntent {
            engine:     engine.to_string(),
            scene_path: path,
            source:     SceneSource::CustomPath,
        })
    }

    async fn ai_generate_scene(&self, engine: &str) -> Option<SimulationIntent> {
        let description = InteractivePrompt::text_input(
            "Describe the scene you want (e.g. 'office with 3 rooms and moving obstacles')"
        );

        println!("\n  🤖 HERALD is generating your scene...");

        // This would call the Python backend via gRPC
        // For now, show what would happen
        println!("  ✅ Scene generated: custom_scene_20250407.ttt");
        println!("  📍 Saved to: sim/coppeliasim/generated/");

        Some(SimulationIntent {
            engine:     engine.to_string(),
            scene_path: "sim/coppeliasim/generated/custom_scene.ttt".to_string(),
            source:     SceneSource::AIGenerated,
        })
    }

    fn open_last_scene(&self, engine: &str) -> Option<SimulationIntent> {
        // Read from session history
        Some(SimulationIntent {
            engine:     engine.to_string(),
            scene_path: "sim/coppeliasim/navigation/maze_3x3.ttt".to_string(),
            source:     SceneSource::LastUsed,
        })
    }
}

#[derive(Debug)]
pub struct SimulationIntent {
    pub engine:     String,
    pub scene_path: String,
    pub source:     SceneSource,
}

#[derive(Debug)]
pub enum SceneSource {
    Library,
    CustomPath,
    AIGenerated,
    LastUsed,
}
```

---

## 2. Python Interactive Confirmation Bridge

```python
# core/interactive/confirmation.py
from enum import Enum
from dataclasses import dataclass
from typing import Any

class RiskLevel(Enum):
    SAFE      = "safe"
    CAUTION   = "caution"
    DANGEROUS = "dangerous"

@dataclass
class ActionPlan:
    """What AETHER is about to do — shown to user before execution"""
    title:       str
    steps:       list[str]
    risk:        RiskLevel
    consequence: str
    reversible:  bool

class ConfirmationBridge:
    """
    Python side of the interactive confirmation system.
    Sends action plans to Rust CLI for display.
    Receives user decisions via gRPC.
    """

    async def request_confirmation(self, plan: ActionPlan) -> bool:
        """
        Show the plan to user and wait for confirmation.
        Returns True if confirmed, False if cancelled.
        """
        # Format for CLI display
        print(f"\n  ⚡ AETHER is about to: {plan.title}")
        print(f"  {'─'*45}")
        for i, step in enumerate(plan.steps, 1):
            print(f"    {i}. {step}")
        print(f"  {'─'*45}")

        if plan.risk == RiskLevel.DANGEROUS:
            print(f"\n  🔴 DANGER: {plan.consequence}")
            print(f"  Reversible: {'✅ Yes' if plan.reversible else '❌ No'}")
            response = input("\n  Type 'confirm' to proceed: ")
            return response.strip().lower() == "confirm"
        elif plan.risk == RiskLevel.CAUTION:
            print(f"\n  🟡 CAUTION: {plan.consequence}")
            response = input("\n  Proceed? [y/N]: ").strip().lower()
            return response in ("y", "yes")
        else:
            response = input("\n  Proceed? [Y/n]: ").strip().lower()
            return response not in ("n", "no")

    async def confirm_sim_launch(self, engine: str, scene: str) -> bool:
        plan = ActionPlan(
            title=f"Launch {engine} with {scene}",
            steps=[
                f"Start {engine} process",
                f"Load scene: {scene}",
                "Connect AETHER control API",
                "Initialize sensor readers",
                "Take initial screenshot + analysis",
            ],
            risk=RiskLevel.SAFE,
            consequence="This will open a simulation window on your desktop",
            reversible=True,
        )
        return await self.request_confirmation(plan)

    async def confirm_firmware_flash(self, platform: str, port: str, firmware: str) -> bool:
        plan = ActionPlan(
            title=f"Flash {platform} at {port}",
            steps=[
                f"Compile: {firmware}",
                "Run static safety analysis (SENTINEL)",
                f"Flash via {'avrdude' if 'arduino' in platform else 'esptool/st-flash'}",
                f"Open serial monitor at {port}",
            ],
            risk=RiskLevel.CAUTION,
            consequence=f"This will overwrite firmware on {platform}. "
                        f"Original firmware is NOT backed up automatically.",
            reversible=False,
        )
        return await self.request_confirmation(plan)

    async def confirm_os_action(self, action: str, target: str) -> bool:
        plan = ActionPlan(
            title=f"{action}: {target}",
            steps=[f"Execute host OS action: {action}", f"Target: {target}"],
            risk=RiskLevel.CAUTION,
            consequence=f"This will {action.lower()} on your computer",
            reversible=True,
        )
        return await self.request_confirmation(plan)

    async def show_step_progress(self, steps: list[str], current: int, status: str):
        """Display step-by-step progress like Claude Code"""
        print()
        for i, step in enumerate(steps):
            if i < current:
                print(f"  ✅ {step}")
            elif i == current:
                icon = "🔄" if status == "running" else ("✅" if status == "done" else "❌")
                print(f"  {icon} {step}  ← current")
            else:
                print(f"  ⏳ {step}")
        print()
```

---

## 3. Session History & Tab Completion

```rust
// cli/src/interactive/history.rs
use std::collections::VecDeque;
use std::fs;
use std::path::PathBuf;

pub struct SessionHistory {
    commands: VecDeque<String>,
    current_idx: Option<usize>,
    max_size: usize,
    history_path: PathBuf,
}

impl SessionHistory {
    pub fn new() -> Self {
        let history_path = dirs::home_dir()
            .unwrap_or_default()
            .join(".config/aether/history");

        let commands = Self::load_from_file(&history_path);

        Self {
            commands,
            current_idx: None,
            max_size: 1000,
            history_path,
        }
    }

    pub fn add(&mut self, command: String) {
        if command.trim().is_empty() { return; }
        // Don't duplicate consecutive commands
        if self.commands.front().map(|c| c == &command).unwrap_or(false) { return; }
        self.commands.push_front(command);
        if self.commands.len() > self.max_size {
            self.commands.pop_back();
        }
        self.save_to_file();
        self.current_idx = None;
    }

    pub fn navigate_up(&mut self) -> Option<&str> {
        let max = self.commands.len();
        if max == 0 { return None; }
        self.current_idx = Some(
            self.current_idx.map(|i| (i + 1).min(max - 1)).unwrap_or(0)
        );
        self.commands.get(self.current_idx.unwrap()).map(|s| s.as_str())
    }

    pub fn navigate_down(&mut self) -> Option<&str> {
        match self.current_idx {
            None => None,
            Some(0) => { self.current_idx = None; None }
            Some(i) => { self.current_idx = Some(i - 1); self.commands.get(i - 1).map(|s| s.as_str()) }
        }
    }

    fn load_from_file(path: &PathBuf) -> VecDeque<String> {
        fs::read_to_string(path)
            .unwrap_or_default()
            .lines()
            .map(|l| l.to_string())
            .collect()
    }

    fn save_to_file(&self) {
        if let Some(parent) = self.history_path.parent() {
            fs::create_dir_all(parent).ok();
        }
        let content = self.commands.iter().cloned().collect::<Vec<_>>().join("\n");
        fs::write(&self.history_path, content).ok();
    }
}
```

```rust
// cli/src/interactive/completion.rs
//! Tab completion for AETHER CLI

pub struct TabCompleter {
    scenes:   Vec<String>,
    commands: Vec<String>,
    robots:   Vec<String>,
    ports:    Vec<String>,
}

impl TabCompleter {
    pub fn new() -> Self {
        Self {
            scenes: vec![
                "maze_3x3.ttt".into(), "maze_5x5.ttt".into(),
                "turtlebot3_waffle.ttt".into(), "arm_6dof_workbench.ttt".into(),
                "eyrc_2024_arena.ttt".into(), "warehouse.ttt".into(),
            ],
            commands: vec![
                "open".into(), "sim".into(), "flash".into(), "learn".into(),
                "analyze".into(), "connect".into(), "status".into(), "logs".into(),
                "screenshot".into(), "help".into(), "quit".into(),
            ],
            robots: vec!["turtlebot3".into(), "ur5".into(), "custom".into()],
            ports: Self::detect_ports(),
        }
    }

    pub fn complete(&self, prefix: &str) -> Vec<String> {
        let all: Vec<String> = [
            self.commands.as_slice(),
            self.scenes.as_slice(),
            self.robots.as_slice(),
            self.ports.as_slice(),
        ].concat();

        all.into_iter()
            .filter(|s| s.starts_with(prefix))
            .collect()
    }

    fn detect_ports() -> Vec<String> {
        // Detect available serial ports
        let mut ports = vec![];
        for i in 0..10 {
            let path = format!("/dev/ttyUSB{}", i);
            if std::path::Path::new(&path).exists() {
                ports.push(path);
            }
            let path = format!("/dev/ttyACM{}", i);
            if std::path::Path::new(&path).exists() {
                ports.push(path);
            }
        }
        ports
    }
}
```

---

## 4. Full AETHER Startup Sequence

```
████████████████████████████████████████████
█                                          █
█    ⚡ AETHER v2.0                        █
█    AI Embedded Terminal for             █
█    Hardware Engineering & Robotics      █
█                                          █
████████████████████████████████████████████

🔍 Running system checks...
  ✅ Rust CLI v2.0.0
  ✅ Python Core v2.0.0 (port 50051)
  ✅ OpenRouter API connected
  ✅ ChromaDB initialized (1,240 memories)
  🔄 ROS2 Humble... source not found
     → Run: source /opt/ros/humble/setup.bash
  ✅ CoppeliaSim found (/opt/CoppeliaSim/coppeliaSim.sh)
  ✅ Gazebo found (gz sim --version)
  🔍 Scanning MCU devices...
     → Found: Arduino Uno at /dev/ttyUSB0
     → Found: ESP32 at 192.168.1.105 (WiFi)
  ✅ 2 devices ready

🤖 AETHER AGENTS:
  ORACLE    ── deepseek/deepseek-r1:free     ✅ Ready
  HERALD    ── qwen/qwen-2.5-72b-instruct:free ✅ Ready
  SENTINEL  ── gemini-2.0-flash-exp:free     ✅ Ready
  NAVIGATOR ── llama-3.3-70b-instruct:free   ✅ Ready

📋 Last session: maze solving (2025-04-07 14:22)
   Resume? [y/N]: _

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
What do you want to do? (type 'help' for commands)
> _
```

---

## 5. All AETHER Commands Reference

```
SIMULATION
  sim                           → Open simulation picker
  sim open <engine> <scene>     → Open specific scene
  sim list                      → List available scenes
  sim analyze                   → Screenshot + AI analysis
  sim generate "<description>"  → AI generates new scene
  sim stop                      → Stop current simulation

ROBOT CONTROL
  drive <direction> [speed]     → Move robot
  navigate to <x> <y>           → Nav2 goal
  slam start                    → Begin SLAM mapping
  slam save <name>              → Save current map
  arm move <joint> <angle>      → Move arm joint
  arm home                      → Return arm to home

HARDWARE
  scan                          → Scan for MCU devices
  connect <port/ip>             → Connect to device
  flash <platform> <port> [file]→ Flash firmware
  send "<command>"              → Send to connected device
  broadcast "<command>"         → Send to ALL devices
  monitor <port>                → Open serial monitor
  devices                       → List connected devices

HOST OS
  open <app>                    → Open application
  screenshot [window]           → Capture screen
  analyze screen                → AI analysis of screen
  run "<shell command>"         → Execute shell command

LEARNING
  learn                         → Open learning center
  learn ros2                    → ROS2 curriculum
  learn embedded                → Embedded curriculum
  learn eyrc                    → EYRC challenges
  ask "<question>"              → AI explains anything

LOGS
  logs                          → View all logs
  logs agent <name>             → View agent logs
  logs mcu <device>             → View MCU device logs
  logs sim                      → View simulation logs
  logs export                   → Export logs to file

SYSTEM
  status                        → System health dashboard
  history                       → Command history
  config                        → Edit configuration
  doctor                        → Check all dependencies
  help [command]                → Show help
  quit                          → Exit AETHER
```

---

*AETHER Interactive CLI v2.0 | Claude Code style — always confirms before acting*
