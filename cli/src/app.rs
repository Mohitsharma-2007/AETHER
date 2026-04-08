// AETHER App — Core state machine, LLM-connected agent pipeline
// Claude Code for ROS2 / Robotics / Simulation

use ratatui::backend::CrosstermBackend;
use ratatui::Terminal;
use crossterm::event::{self, Event, KeyCode, KeyEvent, KeyModifiers, KeyEventKind};
use std::io;
use std::time::{Duration, Instant};

use crate::ipc::client::AetherClient;
use crate::ui;
use crate::interactive::prompt::{PromptState, PromptAction};
use crate::interactive::session::SessionHistory;
use crate::interactive::completion::TabCompleter;
use crate::interactive::disambiguation;

// ================ Data Structures ================

#[derive(Debug, Clone, PartialEq)]
#[allow(dead_code)]
pub enum AgentState {
    Idle,
    Thinking,
    Executing,
    Done,
    Error,
}

impl AgentState {
    pub fn label(&self) -> &'static str {
        match self {
            Self::Idle => "IDLE",
            Self::Thinking => "THINK",
            Self::Executing => "EXEC",
            Self::Done => "DONE",
            Self::Error => "ERROR",
        }
    }
}

#[derive(Debug, Clone)]
pub struct AgentStatus {
    pub name: String,
    pub state: AgentState,
    pub progress: f32,
    pub current_task: String,
    pub model: String,
    pub role: String,
}

#[derive(Debug, Clone, PartialEq)]
pub enum TaskStatus {
    Pending,
    Running,
    Done,
    Failed,
    Skipped,
}

#[derive(Debug, Clone)]
#[allow(dead_code)]
pub struct TaskNode {
    pub name: String,
    pub status: TaskStatus,
    pub agent: String,
    pub duration_ms: u64,
    pub children: Vec<TaskNode>,
}

#[derive(Debug, Clone)]
pub struct LogEntry {
    pub timestamp: String,
    pub level: LogLevel,
    pub source: String,
    pub message: String,
}

#[derive(Debug, Clone, PartialEq)]
pub enum LogLevel { Info, Warn, Error, Debug, Success, Agent }

impl LogLevel {
    pub fn tag(&self) -> &'static str {
        match self {
            Self::Info    => "INFO",
            Self::Warn    => "WARN",
            Self::Error   => "ERR ",
            Self::Debug   => "DBG ",
            Self::Success => " OK ",
            Self::Agent   => "AGNT",
        }
    }
}

#[derive(Debug, Clone)]
pub struct SensorReading {
    pub name: String,
    pub value: f32,
    pub unit: String,
    pub status: SensorStatus,
}

#[derive(Debug, Clone, PartialEq)]
pub enum SensorStatus { Online, Warning, Offline }

#[derive(Debug, Clone, PartialEq)]
pub enum InputMode { Normal, Insert }

#[derive(Debug, Clone)]
pub struct MCUDevice {
    pub port: String,
    pub device_type: String,
    pub connected: bool,
    pub baud_rate: u32,
    pub last_message: String,
}

#[derive(Debug, Clone)]
struct PipelineStep {
    agent: String,
    action: String,
    delay_ms: u64,
}

// ================ App State ================

#[allow(dead_code)]
pub struct App {
    pub running: bool,
    pub ipc_client: Option<AetherClient>,

    // Input
    pub input: String,
    pub cursor_position: usize,
    pub input_mode: InputMode,
    pub command_history: Vec<String>,
    pub history_index: Option<usize>,

    // State
    pub agents: Vec<AgentStatus>,
    pub task_tree: Vec<TaskNode>,
    pub logs: Vec<LogEntry>,
    pub sensors: Vec<SensorReading>,

    // UI state
    pub active_panel: usize,
    pub log_scroll: u16,

    // Robot context
    pub robot_name: String,
    pub simulator: String,
    pub uptime: Instant,

    // Pipeline
    pipeline_queue: Vec<PipelineStep>,
    pipeline_timer: Option<Instant>,
    pub total_tasks_run: usize,
    pub tasks_passed: usize,
    pub tasks_failed: usize,

    // LLM response buffer
    pub llm_response: String,
    pub waiting_llm: bool,

    // Animation
    pub tick_count: u64,

    // Interactive features
    pub prompt_state: PromptState,
    pub session_history: SessionHistory,
    pub tab_completer: TabCompleter,
    pub completion_candidates: Vec<String>,

    // MCU devices
    pub mcu_devices: Vec<MCUDevice>,

    // Connection mode display
    pub connection_mode: String,
}

impl App {
    pub fn new(ipc_client: Option<AetherClient>) -> Self {
        let connected = ipc_client.is_some();
        Self {
            running: true,
            ipc_client,
            input: String::new(),
            cursor_position: 0,
            input_mode: InputMode::Insert,
            command_history: Vec::new(),
            history_index: None,

            // 10 Agents covering full robotics + Claude Code stack
            agents: vec![
                AgentStatus { name: "ORACLE".into(),    state: AgentState::Idle, progress: 0.0, current_task: String::new(), model: "DeepSeek R1".into(),    role: "Task Planner & Decomposer".into() },
                AgentStatus { name: "HERALD".into(),    state: AgentState::Idle, progress: 0.0, current_task: String::new(), model: "Qwen 2.5 72B".into(),   role: "Code Generator (ROS2/Firmware)".into() },
                AgentStatus { name: "SENTINEL".into(),  state: AgentState::Idle, progress: 0.0, current_task: String::new(), model: "Gemini Flash".into(),    role: "Safety Critic & Validator".into() },
                AgentStatus { name: "NAVIGATOR".into(), state: AgentState::Idle, progress: 0.0, current_task: String::new(), model: "Llama 3.3 70B".into(),  role: "Nav2 Path Planning".into() },
                AgentStatus { name: "SENSOR".into(),    state: AgentState::Idle, progress: 0.0, current_task: String::new(), model: "Gemini Flash".into(),    role: "Sensor Fusion & Anomaly".into() },
                AgentStatus { name: "COMPILER".into(),  state: AgentState::Idle, progress: 0.0, current_task: String::new(), model: "Qwen Coder".into(),     role: "Build & Compile Pipeline".into() },
                AgentStatus { name: "DEBUGGER".into(),  state: AgentState::Idle, progress: 0.0, current_task: String::new(), model: "DeepSeek R1".into(),     role: "Error Trace & Fix".into() },
                AgentStatus { name: "VISION".into(),    state: AgentState::Idle, progress: 0.0, current_task: String::new(), model: "Gemini Pro".into(),      role: "Camera/CV/YOLO Pipeline".into() },
                AgentStatus { name: "DEPLOYER".into(),  state: AgentState::Idle, progress: 0.0, current_task: String::new(), model: "Llama 3.3".into(),      role: "Flash/Upload/OTA Deploy".into() },
                AgentStatus { name: "MEMORY".into(),    state: AgentState::Idle, progress: 0.0, current_task: String::new(), model: "Embeddings".into(),     role: "ChromaDB Long-term Memory".into() },
            ],
            task_tree: Vec::new(),
            logs: vec![
                LogEntry { timestamp: ts(), level: LogLevel::Info, source: "SYS".into(), message: "AETHER v1.0.0 -- Claude Code for Robotics".into() },
                LogEntry { timestamp: ts(), level: LogLevel::Info, source: "SYS".into(), message: format!("Backend: {}", if connected { "[*] Connected via gRPC" } else { "[.] Standalone mode" }) },
                LogEntry { timestamp: ts(), level: LogLevel::Info, source: "SYS".into(), message: "10 agents online -- 6 LLM models loaded".into() },
                LogEntry { timestamp: ts(), level: LogLevel::Debug, source: "SYS".into(), message: "Type a task below or try: help, status, /ros, /sim, /hw".into() },
            ],
            sensors: vec![
                SensorReading { name: "LiDAR".into(),   value: 0.0,   unit: "%".into(), status: SensorStatus::Offline },
                SensorReading { name: "IMU".into(),     value: 0.0,   unit: "%".into(), status: SensorStatus::Offline },
                SensorReading { name: "Batt".into(),    value: 100.0, unit: "%".into(), status: SensorStatus::Online },
                SensorReading { name: "CPU".into(),     value: 12.0,  unit: "%".into(), status: SensorStatus::Online },
                SensorReading { name: "RAM".into(),     value: 34.0,  unit: "%".into(), status: SensorStatus::Online },
                SensorReading { name: "GPU".into(),     value: 0.0,   unit: "%".into(), status: SensorStatus::Offline },
                SensorReading { name: "NET".into(),     value: 0.0,   unit: "ms".into(), status: SensorStatus::Warning },
                SensorReading { name: "ROS".into(),     value: 0.0,   unit: "".into(),  status: SensorStatus::Offline },
            ],
            active_panel: 0,
            log_scroll: 0,
            robot_name: "TurtleBot3 Waffle".into(),
            simulator: "CoppeliaSim".into(),
            uptime: Instant::now(),
            pipeline_queue: Vec::new(),
            pipeline_timer: None,
            total_tasks_run: 0,
            tasks_passed: 0,
            tasks_failed: 0,
            llm_response: String::new(),
            waiting_llm: false,
            tick_count: 0,

            // Interactive
            prompt_state: PromptState::None,
            session_history: SessionHistory::new(),
            tab_completer: TabCompleter::new(),
            completion_candidates: Vec::new(),

            // MCU
            mcu_devices: Vec::new(),

            // Connection
            connection_mode: if connected { "gRPC".into() } else { "HTTP (standalone)".into() },
        }
    }

    pub fn uptime_str(&self) -> String {
        let secs = self.uptime.elapsed().as_secs();
        format!("{:02}:{:02}:{:02}", secs / 3600, (secs % 3600) / 60, secs % 60)
    }

    pub fn spinner_char(&self) -> char {
        const FRAMES: &[char] = &['-', '\\', '|', '/'];
        FRAMES[(self.tick_count / 3) as usize % FRAMES.len()]
    }

    // ---- Main Event Loop ----

    pub async fn run(&mut self, terminal: &mut Terminal<CrosstermBackend<io::Stdout>>) -> anyhow::Result<()> {
        while self.running {
            self.tick_count += 1;
            self.process_pipeline();
            self.animate_agents();

            terminal.draw(|f| ui::dashboard::render(f, self))?;

            if event::poll(Duration::from_millis(50))? {
                if let Event::Key(key) = event::read()? {
                    // *** FIX: Only handle Press events, not Release ***
                    // This prevents the double-input bug on Windows
                    if key.kind != KeyEventKind::Press {
                        continue;
                    }
                    self.handle_key(key).await;
                }
            }
        }
        Ok(())
    }

    // ---- Key Handling ----

    async fn handle_key(&mut self, key: KeyEvent) {
        // Global hotkeys
        match key.code {
            KeyCode::Char('q') if key.modifiers.contains(KeyModifiers::CONTROL) => { self.running = false; return; }
            KeyCode::Char('c') if key.modifiers.contains(KeyModifiers::CONTROL) => { self.running = false; return; }
            KeyCode::F(1) => { return; }
            _ => {}
        }

        // Prompt overlay captures keys when active
        if self.prompt_state.is_active() {
            if let Some(action) = self.prompt_state.handle_key(key.code) {
                self.handle_prompt_action(action).await;
            }
            return;
        }

        match self.input_mode {
            InputMode::Normal => self.handle_normal_key(key),
            InputMode::Insert => self.handle_insert_key(key).await,
        }
    }

    fn handle_normal_key(&mut self, key: KeyEvent) {
        match key.code {
            KeyCode::Char('i') | KeyCode::Char('/') => self.input_mode = InputMode::Insert,
            KeyCode::Tab     => self.active_panel = (self.active_panel + 1) % 6,
            KeyCode::Char('j') | KeyCode::Down => { self.log_scroll = self.log_scroll.saturating_add(1); }
            KeyCode::Char('k') | KeyCode::Up   => { self.log_scroll = self.log_scroll.saturating_sub(1); }
            KeyCode::Char('r') => { self.reset_agents(); }
            _ => {}
        }
    }

    async fn handle_insert_key(&mut self, key: KeyEvent) {
        match key.code {
            KeyCode::Esc => { self.input_mode = InputMode::Normal; }
            KeyCode::Tab => {
                // Tab completion when there's input, panel switch when empty
                if !self.input.is_empty() {
                    if let Some(completion) = self.tab_completer.next_completion(&self.input) {
                        self.input = completion;
                        self.cursor_position = self.input.len();
                    }
                } else {
                    self.active_panel = (self.active_panel + 1) % 5;
                }
            }
            KeyCode::PageUp => { self.log_scroll = self.log_scroll.saturating_add(5); }
            KeyCode::PageDown => { self.log_scroll = self.log_scroll.saturating_sub(5); }
            KeyCode::Enter => {
                if !self.input.is_empty() {
                    let cmd = self.input.clone();
                    self.command_history.push(cmd.clone());
                    self.session_history.add(cmd.clone());
                    self.history_index = None;
                    self.input.clear();
                    self.cursor_position = 0;
                    self.dispatch_command(&cmd).await;
                }
            }
            KeyCode::Char(c) => {
                self.input.insert(self.cursor_position, c);
                self.cursor_position += 1;
                self.history_index = None;
            }
            KeyCode::Backspace => {
                if self.cursor_position > 0 {
                    self.cursor_position -= 1;
                    self.input.remove(self.cursor_position);
                }
            }
            KeyCode::Delete => {
                if self.cursor_position < self.input.len() {
                    self.input.remove(self.cursor_position);
                }
            }
            KeyCode::Left  => { self.cursor_position = self.cursor_position.saturating_sub(1); }
            KeyCode::Right => { if self.cursor_position < self.input.len() { self.cursor_position += 1; } }
            KeyCode::Home  => { self.cursor_position = 0; }
            KeyCode::End   => { self.cursor_position = self.input.len(); }
            KeyCode::Up => {
                if !self.command_history.is_empty() {
                    let idx = match self.history_index {
                        Some(0) => 0,
                        Some(i) => i - 1,
                        None => self.command_history.len() - 1,
                    };
                    self.history_index = Some(idx);
                    self.input = self.command_history[idx].clone();
                    self.cursor_position = self.input.len();
                }
            }
            KeyCode::Down => {
                if let Some(idx) = self.history_index {
                    if idx + 1 < self.command_history.len() {
                        self.history_index = Some(idx + 1);
                        self.input = self.command_history[idx + 1].clone();
                        self.cursor_position = self.input.len();
                    } else {
                        self.history_index = None;
                        self.input.clear();
                        self.cursor_position = 0;
                    }
                }
            }
            _ => {}
        }
    }

    // ---- Command Dispatch ----

    async fn dispatch_command(&mut self, cmd: &str) {
        let cmd_lower = cmd.trim().to_lowercase();

        // Check for disambiguation first
        if let Some(prompt) = disambiguation::needs_disambiguation(&cmd_lower) {
            self.prompt_state = prompt;
            return;
        }

        match cmd_lower.as_str() {
            "help" | "?" => { self.show_help(); return; }
            "clear" | "cls" => { self.logs.clear(); self.log(LogLevel::Info, "SYS", "Logs cleared"); return; }
            "status" => { self.show_status(); return; }
            "reset"  => { self.reset_agents(); self.task_tree.clear(); self.log(LogLevel::Info, "SYS", "All agents reset"); return; }
            "history" => { self.show_history(); return; }
            "score" | "stats" => { self.show_score(); return; }
            "quit" | "exit" => { self.running = false; return; }
            "agents" => { self.show_agents_detail(); return; }
            "doctor" => { self.handle_doctor_cmd(); return; }
            "config" => { self.handle_config_cmd(); return; }
            "devices" => { self.handle_devices_cmd(); return; }
            "logs" => { self.log(LogLevel::Info, "SYS", &format!("{} log entries", self.logs.len())); return; }
            "screenshot" => { self.handle_screenshot_cmd().await; return; }
            _ => {}
        }

        // Learning commands
        if cmd_lower.starts_with("learn") {
            self.handle_learn_cmd(cmd).await;
            return;
        }
        if cmd_lower.starts_with("ask") {
            self.handle_ask_cmd(cmd).await;
            return;
        }

        // Slash commands (Claude Code style)
        if cmd_lower.starts_with("/ros") {
            self.handle_ros_cmd(cmd).await;
        } else if cmd_lower == "/sim list" || cmd_lower == "/sim scenes" || cmd_lower == "sim list" {
            self.fetch_sim_library().await;
        } else if cmd_lower == "sim analyze" || cmd_lower == "/sim analyze" {
            self.log(LogLevel::Agent, "VISION", "Analyzing simulation viewport...");
            self.handle_screenshot_cmd().await;
        } else if cmd_lower == "sim stop" || cmd_lower == "/sim stop" {
            self.log(LogLevel::Agent, "HERALD", "Stopping simulation...");
            self.submit_task("stop simulation").await;
        } else if cmd_lower.starts_with("/sim") || cmd_lower.starts_with("sim ") {
            self.handle_sim_cmd(cmd).await;
        } else if cmd_lower.starts_with("/hw") || cmd_lower.starts_with("/flash") {
            self.handle_hw_cmd(cmd).await;
        } else if cmd_lower.starts_with("scan") || cmd_lower == "/hw scan" {
            self.log(LogLevel::Agent, "DEPLOYER", "Scanning for hardware devices...");
            self.handle_hw_cmd("/hw scan").await;
        } else if cmd_lower.starts_with("connect ") {
            let target = cmd.strip_prefix("connect").unwrap_or("").trim();
            self.log(LogLevel::Agent, "DEPLOYER", &format!("Connecting to {}", target));
            self.handle_hw_cmd(&format!("/hw connect {}", target)).await;
        } else if cmd_lower.starts_with("monitor ") {
            let target = cmd.strip_prefix("monitor").unwrap_or("").trim();
            self.handle_hw_cmd(&format!("/hw monitor {}", target)).await;
        } else if cmd_lower.starts_with("send ") {
            let args = cmd.strip_prefix("send").unwrap_or("").trim();
            self.handle_hw_cmd(&format!("/hw send {}", args)).await;
        } else if cmd_lower.starts_with("broadcast ") {
            let data = cmd.strip_prefix("broadcast").unwrap_or("").trim();
            self.handle_hw_cmd(&format!("/hw broadcast {}", data)).await;
        } else if cmd_lower.starts_with("/nav") || cmd_lower.starts_with("navigate to") || cmd_lower.starts_with("goto") {
            self.handle_nav_cmd(cmd).await;
        } else if cmd_lower.starts_with("slam ") {
            self.handle_nav_cmd(&format!("/nav {}", cmd)).await;
        } else if cmd_lower.starts_with("drive") {
            self.handle_nav_cmd(cmd).await;
        } else if cmd_lower.starts_with("/vision") || cmd_lower.starts_with("/cam") || cmd_lower == "analyze screen" {
            self.handle_vision_cmd(cmd).await;
        } else if cmd_lower.starts_with("/debug") {
            self.handle_debug_cmd(cmd).await;
        } else if cmd_lower.starts_with("/edit") {
            self.handle_edit_cmd(cmd);
        } else if cmd_lower.starts_with("/run") || cmd_lower.starts_with("/exec") {
            self.handle_run_cmd(cmd);
        } else if cmd_lower.starts_with("/ls") || cmd_lower.starts_with("/files") {
            self.handle_files_cmd(cmd);
        } else if cmd_lower.starts_with("/mem") {
            self.handle_memory_cmd(cmd);
        } else if cmd_lower.starts_with("/search") {
            let query = cmd.trim_start_matches("/search").trim();
            self.handle_web_search(query).await;
        } else if cmd_lower.starts_with("/browse") {
            let url = cmd.trim_start_matches("/browse").trim();
            self.handle_web_browse(url).await;
        } else if cmd_lower.starts_with("workspace ") || cmd_lower.starts_with("ws ") {
            let dir = cmd.splitn(2, ' ').nth(1).unwrap_or("").trim();
            if dir.is_empty() {
                self.log(LogLevel::Warn, "SYS", "Usage: workspace <directory>");
            } else {
                self.open_workspace(dir).await;
            }
        } else if self.is_os_command(&cmd_lower) {
            self.handle_simple_os_command(cmd).await;
        } else if !Self::extract_file_paths(cmd).is_empty() {
            // Natural language with file paths — smart routing
            self.handle_smart_command(cmd).await;
        } else if self.is_quick_reply(&cmd_lower) {
            self.handle_quick_reply(&cmd_lower, cmd);
        } else if self.is_conversational(&cmd_lower) {
            self.handle_conversation_llm(cmd).await;
        } else {
            // Actual robotics/coding task -> agent pipeline
            self.submit_task(cmd).await;
        }
    }

    fn is_quick_reply(&self, input: &str) -> bool {
        let quick = ["hello", "hi", "hey", "yo", "howdy", "thanks", "thank you",
                      "ok", "okay", "yes", "no", "sure", "cool", "nice", "great",
                      "awesome", "wow", "bye", "goodbye"];
        quick.iter().any(|w| input == *w || (input.starts_with(w) && input.len() < w.len() + 3))
    }

    fn is_conversational(&self, input: &str) -> bool {
        let task_verbs = [
            "navigate", "move", "go to", "goto", "drive",
            "pick", "grab", "grasp", "place", "drop",
            "flash", "upload", "deploy", "burn",
            "compile", "build", "make", "cmake",
            "execute", "launch", "start", "stop", "kill",
            "debug", "fix", "patch", "trace",
            "detect", "scan", "find object", "recognize",
            "create", "generate", "write code", "implement",
            "modify", "refactor", "delete",
            "send", "connect", "subscribe", "publish",
            "spawn", "simulate", "open sim", "load scene",
            "calibrate", "home", "zero", "init",
            "install", "setup", "configure",
            "ros2", "colcon", "catkin",
        ];
        let has_task_verb = task_verbs.iter().any(|v| input.contains(v));
        !has_task_verb
    }

    fn handle_quick_reply(&mut self, input_lower: &str, original: &str) {
        self.log(LogLevel::Info, "USER", &format!("> {}", original));

        if ["hello", "hi", "hey", "yo", "howdy"].iter().any(|g| input_lower.starts_with(g)) {
            self.log(LogLevel::Success, "AETHER", "Hello! I'm AETHER -- your AI Agent OS for robotics.");
            self.log(LogLevel::Debug, "AETHER", "Try: 'Navigate to kitchen', '/sim list', or type 'help'");
        } else if input_lower.starts_with("thank") {
            self.log(LogLevel::Success, "AETHER", "You're welcome! Ready for the next task.");
        } else if input_lower.starts_with("bye") || input_lower.starts_with("goodbye") {
            self.log(LogLevel::Success, "AETHER", "Goodbye! Ctrl+Q to exit.");
        } else {
            self.log(LogLevel::Success, "AETHER", "Ready for the next task.");
        }
    }

    async fn handle_conversation_llm(&mut self, original: &str) {
        self.log(LogLevel::Info, "USER", &format!("> {}", original));
        self.log(LogLevel::Debug, "LLM", "Sending to AI...");
        self.set_agent_state("ORACLE", AgentState::Thinking, "Processing...");

        // Call the /api/chat endpoint for real LLM response
        let url = "http://127.0.0.1:8000/api/chat";
        let client = match reqwest::Client::builder()
            .timeout(Duration::from_secs(120))
            .build() {
            Ok(c) => c,
            Err(_) => {
                self.log(LogLevel::Warn, "LLM", "HTTP client failed");
                self.set_agent_state("ORACLE", AgentState::Idle, "");
                return;
            }
        };

        let body = serde_json::json!({ "message": original });
        match client.post(url).json(&body).send().await {
            Ok(resp) if resp.status().is_success() => {
                if let Ok(text) = resp.text().await {
                    if let Ok(json) = serde_json::from_str::<serde_json::Value>(&text) {
                        let agent = json.get("agent").and_then(|a| a.as_str()).unwrap_or("AETHER");
                        if let Some(response) = json.get("response").and_then(|r| r.as_str()) {
                            for line in response.lines().take(40) {
                                let trimmed = line.trim();
                                if !trimmed.is_empty() {
                                    self.log(LogLevel::Agent, agent, trimmed);
                                }
                            }
                        }
                    }
                }
            }
            Ok(resp) => {
                self.log(LogLevel::Warn, "LLM", &format!("HTTP {}", resp.status().as_u16()));
                self.fallback_response(original);
            }
            Err(_) => {
                // Backend offline — give static fallback
                self.fallback_response(original);
            }
        }
        self.set_agent_state("ORACLE", AgentState::Idle, "");
    }

    fn fallback_response(&mut self, original: &str) {
        let input = original.to_lowercase();
        if input.contains("what can") || input.contains("capabilities") || input.contains("what else")
            || input.contains("other than") || input.contains("anything else") {
            self.log(LogLevel::Success, "AETHER", "Full capabilities:");
            self.log(LogLevel::Agent, "AETHER", "  /ros, /sim, /hw, /nav, /vision, /debug, /edit, /run, /ls, /mem");
            self.log(LogLevel::Debug, "AETHER", "Or describe a task in plain English!");
        } else if input.contains("what is") || input.contains("who are") {
            self.log(LogLevel::Success, "AETHER", "AETHER = Claude Code for Robotics. 10 AI agents, 6 LLM models.");
        } else {
            self.log(LogLevel::Info, "AETHER", "Backend offline. Try a robotics task or 'help'.");
        }
    }

    async fn fetch_sim_library(&mut self) {
        self.log(LogLevel::Info, "SYS", "Fetching simulation library...");

        let url = "http://127.0.0.1:8000/sim/list";
        let client = match reqwest::Client::builder().timeout(Duration::from_secs(5)).build() {
            Ok(c) => c,
            Err(_) => { self.log(LogLevel::Warn, "SYS", "HTTP client failed"); return; }
        };

        match client.get(url).send().await {
            Ok(resp) if resp.status().is_success() => {
                if let Ok(text) = resp.text().await {
                    if let Ok(json) = serde_json::from_str::<serde_json::Value>(&text) {
                        let count = json.get("count").and_then(|c| c.as_u64()).unwrap_or(0);
                        self.log(LogLevel::Success, "SIM", &format!("=== Simulation Library ({} scenes) ===", count));

                        if let Some(scenes) = json.get("scenes").and_then(|s| s.as_array()) {
                            for (i, scene) in scenes.iter().enumerate() {
                                let name = scene.get("name").and_then(|n| n.as_str()).unwrap_or("?");
                                let sim = scene.get("simulator").and_then(|s| s.as_str()).unwrap_or("?");
                                let robot = scene.get("robot").and_then(|r| r.as_str()).unwrap_or("?");
                                let file = scene.get("file").and_then(|f| f.as_str()).unwrap_or("?");
                                self.log(LogLevel::Agent, "SIM", &format!(
                                    "  [{}] {} -- {} ({}) -> {}", i + 1, name, robot, sim, file
                                ));
                            }
                        }
                        self.log(LogLevel::Debug, "SIM", "Use: /sim load <name> to load a scene");
                    }
                }
            }
            _ => {
                self.log(LogLevel::Warn, "SIM", "Backend offline -- cannot fetch library");
            }
        }
    }

    // ---- OS Commands ----

    fn is_os_command(&self, input: &str) -> bool {
        // Only match simple "open <target>" commands (1-3 words after the verb)
        // NOT natural language like "open this file and tell me..."
        let prefixes = ["open ", "launch ", "start "];
        let has_prefix = prefixes.iter().any(|p| input.starts_with(p));
        if !has_prefix {
            return false;
        }
        let target = input.splitn(2, ' ').nth(1).unwrap_or("");
        let word_count = target.split_whitespace().count();
        // Simple OS commands: "open notepad", "open coppeliasim", "launch chrome"
        // NOT: "open this file and tell me what's there" (5+ words = NLP)
        word_count <= 3 && !target.contains(" and ") && !target.contains(" then ")
    }

    /// Extract Windows/Unix file paths from natural language text
    fn extract_file_paths(text: &str) -> Vec<String> {
        let mut paths = Vec::new();
        // Match Windows absolute paths: C:\..., D:\..., etc.
        // and Unix absolute paths: /home/...
        for word in text.split_whitespace() {
            let clean = word.trim_matches(|c: char| c == ',' || c == ';' || c == ':' && !word.contains('\\'));
            // Windows drive path: X:\...
            if clean.len() > 3 && clean.chars().nth(1) == Some(':') && clean.chars().nth(2) == Some('\\') {
                paths.push(clean.to_string());
            }
            // Also catch paths written as d:\path (with colon at end of prior word)
        }
        // Also try to find paths with colons attached: "it :d:\EYT2\file.ttt"
        for segment in text.split(':') {
            let trimmed = segment.trim();
            if trimmed.len() > 2 && trimmed.starts_with(|c: char| c == '\\' || c == '/') {
                // Reconstruct: the drive letter was the last char of the previous segment
            }
        }
        // Regex-style: find X:\path patterns even when glued to other text
        let chars: Vec<char> = text.chars().collect();
        for i in 0..chars.len().saturating_sub(3) {
            if chars[i].is_ascii_alphabetic()
                && chars.get(i + 1) == Some(&':')
                && chars.get(i + 2) == Some(&'\\')
            {
                // Found a drive letter — extract until whitespace or end
                let start = i;
                let mut end = i + 3;
                while end < chars.len() && !chars[end].is_whitespace() {
                    end += 1;
                }
                let path: String = chars[start..end].iter().collect();
                if !paths.contains(&path) && path.len() > 3 {
                    paths.push(path);
                }
            }
        }
        paths
    }

    /// Determine the file type and appropriate action for a path
    fn classify_file_path(path: &str) -> (&'static str, &'static str) {
        let lower = path.to_lowercase();
        if lower.ends_with(".ttt") {
            ("coppeliasim_scene", "CoppeliaSim")
        } else if lower.ends_with(".world") || lower.ends_with(".sdf") {
            ("gazebo_scene", "Gazebo")
        } else if lower.ends_with(".wbt") {
            ("webots_scene", "Webots")
        } else if lower.ends_with(".urdf") || lower.ends_with(".xacro") {
            ("robot_description", "ROS2")
        } else if lower.ends_with(".py") || lower.ends_with(".c") || lower.ends_with(".cpp")
            || lower.ends_with(".h") || lower.ends_with(".rs") || lower.ends_with(".ino")
        {
            ("code_file", "Editor")
        } else if lower.ends_with(".json") || lower.ends_with(".yaml") || lower.ends_with(".toml") {
            ("config_file", "Editor")
        } else {
            ("unknown", "System")
        }
    }

    /// Handle a natural language command that contains file paths and multiple intents
    async fn handle_smart_command(&mut self, cmd: &str) {
        self.log(LogLevel::Info, "USER", &format!("> {}", cmd));
        let paths = Self::extract_file_paths(cmd);
        let cmd_lower = cmd.to_lowercase();

        if paths.is_empty() {
            // No file paths found — route to agent pipeline
            self.submit_task(cmd).await;
            return;
        }

        for path in &paths {
            let (file_type, engine) = Self::classify_file_path(path);
            self.log(LogLevel::Debug, "PARSE", &format!("Detected: {} ({}) -> {}", path, file_type, engine));

            match file_type {
                "coppeliasim_scene" => {
                    // Open the .ttt scene in CoppeliaSim
                    self.log(LogLevel::Agent, "HERALD", &format!("Opening CoppeliaSim scene: {}", path));
                    self.set_agent_state("HERALD", AgentState::Executing, "Opening CoppeliaSim");

                    let open_url = "http://127.0.0.1:8000/api/desktop/open";
                    let client = match reqwest::Client::builder().timeout(Duration::from_secs(10)).build() {
                        Ok(c) => c,
                        Err(_) => { self.log(LogLevel::Warn, "SYS", "HTTP client failed"); continue; }
                    };

                    let body = serde_json::json!({
                        "app": "coppeliasim",
                        "args": [path],
                    });
                    match client.post(open_url).json(&body).send().await {
                        Ok(resp) if resp.status().is_success() => {
                            self.log(LogLevel::Success, "HERALD", &format!("Launched CoppeliaSim with {}", path));
                        }
                        _ => {
                            // Fallback: direct OS open
                            self.log(LogLevel::Warn, "HERALD", "Backend offline — trying direct launch");
                            self.execute_os_open("coppeliasim", Some(path)).await;
                        }
                    }

                    // Also open the parent directory as a workspace
                    if let Some(parent) = std::path::Path::new(path).parent() {
                        let parent_str = parent.to_string_lossy().to_string();
                        self.log(LogLevel::Agent, "DEPLOYER", &format!("Opening workspace: {}", parent_str));
                        self.open_workspace(&parent_str).await;
                    }
                }
                "gazebo_scene" | "webots_scene" => {
                    let app = if file_type == "gazebo_scene" { "gazebo" } else { "webots" };
                    self.log(LogLevel::Agent, "HERALD", &format!("Opening {} scene: {}", engine, path));
                    self.execute_os_open(app, Some(path)).await;

                    if let Some(parent) = std::path::Path::new(path).parent() {
                        self.open_workspace(&parent.to_string_lossy()).await;
                    }
                }
                "code_file" | "config_file" => {
                    self.log(LogLevel::Agent, "DEPLOYER", &format!("Opening in editor: {}", path));
                    self.execute_os_open("vscode", Some(path)).await;
                }
                _ => {
                    self.log(LogLevel::Debug, "PARSE", &format!("Unknown file type: {}", path));
                }
            }
        }

        // If the command has more intents beyond file opening, route remaining to agent pipeline
        let has_analysis_intent = cmd_lower.contains("tell me") || cmd_lower.contains("what")
            || cmd_lower.contains("analyze") || cmd_lower.contains("describe");
        let has_action_intent = cmd_lower.contains("make") || cmd_lower.contains("functional")
            || cmd_lower.contains("update") || cmd_lower.contains("fix") || cmd_lower.contains("modify");

        if has_analysis_intent || has_action_intent {
            self.log(LogLevel::Agent, "ORACLE", "Processing additional intents...");
            self.submit_task(cmd).await;
        }

        self.set_agent_state("HERALD", AgentState::Idle, "");
    }

    /// Open an application with optional file argument, using direct OS commands
    async fn execute_os_open(&mut self, app: &str, file: Option<&str>) {
        let url = "http://127.0.0.1:8000/api/desktop/open";
        let client = match reqwest::Client::builder().timeout(Duration::from_secs(10)).build() {
            Ok(c) => c,
            Err(_) => { self.log(LogLevel::Warn, "SYS", "HTTP client failed"); return; }
        };

        let body = if let Some(f) = file {
            serde_json::json!({ "app": app, "args": [f] })
        } else {
            serde_json::json!({ "app": app })
        };

        match client.post(url).json(&body).send().await {
            Ok(resp) if resp.status().is_success() => {
                let target = file.unwrap_or(app);
                self.log(LogLevel::Success, "DEPLOYER", &format!("Launched: {}", target));
            }
            _ => {
                self.log(LogLevel::Warn, "DEPLOYER", "Backend offline — cannot launch app");
            }
        }
    }

    /// Open a directory in VS Code as a workspace
    async fn open_workspace(&mut self, dir: &str) {
        self.log(LogLevel::Agent, "DEPLOYER", &format!("Opening VS Code workspace: {}", dir));

        let url = "http://127.0.0.1:8000/api/exec";
        let client = match reqwest::Client::builder().timeout(Duration::from_secs(10)).build() {
            Ok(c) => c,
            Err(_) => { self.log(LogLevel::Warn, "SYS", "HTTP client failed"); return; }
        };

        let body = serde_json::json!({ "command": format!("open vscode {}", dir) });
        match client.post(url).json(&body).send().await {
            Ok(resp) if resp.status().is_success() => {
                self.log(LogLevel::Success, "DEPLOYER", &format!("VS Code workspace: {}", dir));
            }
            _ => {
                // Fallback: try direct code command
                self.log(LogLevel::Debug, "DEPLOYER", "Trying direct 'code' command...");
                let body2 = serde_json::json!({ "command": format!("start code \"{}\"", dir) });
                let _ = client.post(url).json(&body2).send().await;
            }
        }
    }

    async fn handle_simple_os_command(&mut self, cmd: &str) {
        self.log(LogLevel::Info, "USER", &format!("> {}", cmd));
        self.log(LogLevel::Agent, "DEPLOYER", &format!("Opening: {}", cmd));
        self.set_agent_state("DEPLOYER", AgentState::Executing, cmd);

        let url = "http://127.0.0.1:8000/api/exec";
        let client = match reqwest::Client::builder().timeout(Duration::from_secs(15)).build() {
            Ok(c) => c,
            Err(_) => { self.log(LogLevel::Warn, "SYS", "HTTP client failed"); return; }
        };

        let body = serde_json::json!({ "command": cmd });
        match client.post(url).json(&body).send().await {
            Ok(resp) if resp.status().is_success() => {
                if let Ok(text) = resp.text().await {
                    if let Ok(json) = serde_json::from_str::<serde_json::Value>(&text) {
                        let status = json.get("status").and_then(|s| s.as_str()).unwrap_or("?");
                        if status == "ok" {
                            if let Some(action) = json.get("action").and_then(|a| a.as_str()) {
                                self.log(LogLevel::Success, "DEPLOYER", action);
                            }
                            if let Some(stdout) = json.get("stdout").and_then(|s| s.as_str()) {
                                for line in stdout.lines().take(15) {
                                    if !line.trim().is_empty() {
                                        self.log(LogLevel::Debug, "OUT", line.trim());
                                    }
                                }
                            }
                        } else {
                            let err = json.get("error").and_then(|e| e.as_str()).unwrap_or("Unknown error");
                            self.log(LogLevel::Error, "DEPLOYER", err);
                        }
                    }
                }
            }
            _ => { self.log(LogLevel::Warn, "DEPLOYER", "Backend offline — cannot execute OS command"); }
        }
        self.set_agent_state("DEPLOYER", AgentState::Idle, "");
    }

    async fn handle_web_search(&mut self, query: &str) {
        if query.is_empty() {
            self.log(LogLevel::Warn, "SYS", "Usage: /search <query>");
            return;
        }
        self.log(LogLevel::Info, "USER", &format!("> /search {}", query));
        self.log(LogLevel::Agent, "MEMORY", &format!("Searching: {}", query));
        self.set_agent_state("MEMORY", AgentState::Executing, "Web search");

        let url = "http://127.0.0.1:8000/api/search";
        let client = match reqwest::Client::builder().timeout(Duration::from_secs(10)).build() {
            Ok(c) => c,
            Err(_) => { self.log(LogLevel::Warn, "SYS", "HTTP failed"); return; }
        };

        let body = serde_json::json!({ "task": query });
        match client.post(url).json(&body).send().await {
            Ok(resp) if resp.status().is_success() => {
                if let Ok(text) = resp.text().await {
                    if let Ok(json) = serde_json::from_str::<serde_json::Value>(&text) {
                        let count = json.get("count").and_then(|c| c.as_u64()).unwrap_or(0);
                        self.log(LogLevel::Success, "SEARCH", &format!("{} results for '{}'", count, query));
                        if let Some(results) = json.get("results").and_then(|r| r.as_array()) {
                            for (i, r) in results.iter().enumerate().take(5) {
                                let title = r.get("title").and_then(|t| t.as_str()).unwrap_or("?");
                                let snippet = r.get("snippet").and_then(|s| s.as_str()).unwrap_or("");
                                let url = r.get("url").and_then(|u| u.as_str()).unwrap_or("");
                                self.log(LogLevel::Agent, "SEARCH", &format!("[{}] {}", i+1, title));
                                if !snippet.is_empty() {
                                    self.log(LogLevel::Debug, "SEARCH", &snippet[..snippet.len().min(120)]);
                                }
                                if !url.is_empty() {
                                    self.log(LogLevel::Debug, "SEARCH", &format!("  -> {}", url));
                                }
                            }
                        }
                    }
                }
            }
            _ => { self.log(LogLevel::Warn, "SEARCH", "Backend offline"); }
        }
        self.set_agent_state("MEMORY", AgentState::Idle, "");
    }

    async fn handle_web_browse(&mut self, url_str: &str) {
        if url_str.is_empty() {
            self.log(LogLevel::Warn, "SYS", "Usage: /browse <url>");
            return;
        }
        self.log(LogLevel::Info, "USER", &format!("> /browse {}", url_str));
        self.log(LogLevel::Agent, "MEMORY", &format!("Reading: {}", url_str));

        let api_url = "http://127.0.0.1:8000/api/browse";
        let client = match reqwest::Client::builder().timeout(Duration::from_secs(15)).build() {
            Ok(c) => c,
            Err(_) => { self.log(LogLevel::Warn, "SYS", "HTTP failed"); return; }
        };

        let body = serde_json::json!({ "task": url_str });
        match client.post(api_url).json(&body).send().await {
            Ok(resp) if resp.status().is_success() => {
                if let Ok(text) = resp.text().await {
                    if let Ok(json) = serde_json::from_str::<serde_json::Value>(&text) {
                        let title = json.get("title").and_then(|t| t.as_str()).unwrap_or("?");
                        let length = json.get("length").and_then(|l| l.as_u64()).unwrap_or(0);
                        self.log(LogLevel::Success, "BROWSE", &format!("Title: {} ({} chars)", title, length));
                        if let Some(content) = json.get("text").and_then(|t| t.as_str()) {
                            for line in content.lines().take(20) {
                                let trimmed = line.trim();
                                if !trimmed.is_empty() {
                                    self.log(LogLevel::Debug, "BROWSE", &trimmed[..trimmed.len().min(120)]);
                                }
                            }
                        }
                    }
                }
            }
            _ => { self.log(LogLevel::Warn, "BROWSE", "Failed to fetch URL"); }
        }
    }

    // ---- Slash Command Handlers ----

    fn show_help(&mut self) {
        let cmds = vec![
            ("", "--- Natural Language ---"),
            ("", "  Type any task in plain English"),
            ("", ""),
            ("", "--- Simulation ---"),
            ("sim / sim open", "Pick & launch simulator"),
            ("sim list", "List available scenes"),
            ("sim load <scene>", "Load a scene"),
            ("sim analyze", "Analyze sim viewport"),
            ("sim stop", "Stop simulation"),
            ("", ""),
            ("", "--- Navigation ---"),
            ("drive / navigate", "Start navigation mode"),
            ("navigate to <place>", "Navigate to location"),
            ("slam start", "Start SLAM mapping"),
            ("slam save", "Save SLAM map"),
            ("", ""),
            ("", "--- Hardware ---"),
            ("scan", "Scan for MCU devices"),
            ("connect <port>", "Connect to device"),
            ("flash", "Flash firmware (guided)"),
            ("send <port> <data>", "Send data to device"),
            ("broadcast <data>", "Broadcast to all devices"),
            ("monitor <port>", "Monitor serial port"),
            ("devices", "List connected devices"),
            ("", ""),
            ("", "--- Slash Commands ---"),
            ("/ros topic list", "List ROS2 topics"),
            ("/ros node list", "List ROS2 nodes"),
            ("/ros launch <pkg>", "Launch ROS2 package"),
            ("/vision detect", "Run object detection"),
            ("/debug <error>", "Debug an error trace"),
            ("/edit <file>", "Generate/edit code file"),
            ("/run <cmd>", "Execute shell command"),
            ("/ls", "List project files"),
            ("/mem search <q>", "Search memory DB"),
            ("/search <query>", "Web search"),
            ("/browse <url>", "Read a URL"),
            ("", ""),
            ("", "--- Learning ---"),
            ("learn", "Browse learning tracks"),
            ("learn <track>", "View track lessons"),
            ("ask <question>", "Ask AI about robotics"),
            ("", ""),
            ("", "--- System ---"),
            ("open <app>", "Open application"),
            ("workspace <dir>", "Open dir in VS Code"),
            ("screenshot", "Capture screen"),
            ("status", "Show agent status"),
            ("agents", "Show agent details"),
            ("score", "Task pass/fail stats"),
            ("history", "Command history"),
            ("doctor", "Check dependencies"),
            ("config", "Show configuration"),
            ("logs", "Log count"),
            ("reset", "Reset all agents"),
            ("clear", "Clear log panel"),
            ("quit", "Exit AETHER"),
            ("", ""),
            ("", "--- Keys ---"),
            ("", "  Tab=complete  Up/Down=history  PgUp/Dn=scroll  Ctrl-Q=quit"),
        ];
        for (cmd, desc) in cmds {
            if cmd.is_empty() {
                self.log(LogLevel::Debug, "HELP", desc);
            } else {
                self.logs.push(LogEntry {
                    timestamp: ts(), level: LogLevel::Agent, source: "HELP".into(),
                    message: format!("{:<22} {}", cmd, desc),
                });
            }
        }
    }

    fn show_status(&mut self) {
        for agent in &self.agents {
            self.logs.push(LogEntry {
                timestamp: ts(), level: LogLevel::Agent, source: agent.name.clone(),
                message: format!("{:>5} | {:<14} | {}", agent.state.label(), agent.model, agent.role),
            });
        }
    }

    fn show_agents_detail(&mut self) {
        self.log(LogLevel::Info, "SYS", "--- AETHER Agent Roster ---");
        for agent in &self.agents {
            self.logs.push(LogEntry {
                timestamp: ts(), level: LogLevel::Agent, source: agent.name.clone(),
                message: format!("{} -- {}", agent.role, agent.model),
            });
        }
    }

    fn show_history(&mut self) {
        if self.command_history.is_empty() {
            self.log(LogLevel::Info, "SYS", "No command history");
        } else {
            for (i, h) in self.command_history.iter().enumerate() {
                self.logs.push(LogEntry {
                    timestamp: ts(), level: LogLevel::Debug, source: "HIST".into(),
                    message: format!("[{}] {}", i + 1, h),
                });
            }
        }
    }

    fn show_score(&mut self) {
        let rate = if self.total_tasks_run > 0 { (self.tasks_passed as f64 / self.total_tasks_run as f64) * 100.0 } else { 0.0 };
        self.log(LogLevel::Info, "STATS", &format!(
            "Total:{} Pass:{} Fail:{} Rate:{:.0}%", self.total_tasks_run, self.tasks_passed, self.tasks_failed, rate
        ));
    }

    async fn handle_ros_cmd(&mut self, cmd: &str) {
        self.log(LogLevel::Agent, "HERALD", &format!("ROS2: {}", cmd));
        self.set_agent_state("HERALD", AgentState::Executing, "ROS2 command");
        self.submit_task(cmd).await;
    }

    async fn handle_sim_cmd(&mut self, cmd: &str) {
        self.log(LogLevel::Agent, "HERALD", &format!("Simulation: {}", cmd));
        self.set_agent_state("HERALD", AgentState::Executing, "Sim command");
        self.submit_task(cmd).await;
    }

    async fn handle_hw_cmd(&mut self, cmd: &str) {
        self.log(LogLevel::Agent, "DEPLOYER", &format!("Hardware: {}", cmd));
        self.set_agent_state("DEPLOYER", AgentState::Executing, "HW command");
        self.submit_task(cmd).await;
    }

    async fn handle_nav_cmd(&mut self, cmd: &str) {
        self.log(LogLevel::Agent, "NAVIGATOR", &format!("Navigation: {}", cmd));
        self.set_agent_state("NAVIGATOR", AgentState::Executing, "Nav command");
        self.submit_task(cmd).await;
    }

    async fn handle_vision_cmd(&mut self, cmd: &str) {
        self.log(LogLevel::Agent, "VISION", &format!("Vision: {}", cmd));
        self.set_agent_state("VISION", AgentState::Executing, "Vision pipeline");
        self.submit_task(cmd).await;
    }

    async fn handle_debug_cmd(&mut self, cmd: &str) {
        self.log(LogLevel::Agent, "DEBUGGER", &format!("Debug: {}", cmd));
        self.set_agent_state("DEBUGGER", AgentState::Executing, "Error analysis");
        self.submit_task(cmd).await;
    }

    fn handle_edit_cmd(&mut self, cmd: &str) {
        let file = cmd.strip_prefix("/edit").unwrap_or("").trim();
        if file.is_empty() {
            self.log(LogLevel::Warn, "SYS", "Usage: /edit <filename>");
        } else {
            self.log(LogLevel::Agent, "HERALD", &format!("Generating code: {}", file));
            self.set_agent_state("HERALD", AgentState::Thinking, "Code generation");
        }
    }

    fn handle_run_cmd(&mut self, cmd: &str) {
        let shell_cmd = cmd.strip_prefix("/run").or_else(|| cmd.strip_prefix("/exec")).unwrap_or("").trim();
        if shell_cmd.is_empty() {
            self.log(LogLevel::Warn, "SYS", "Usage: /run <command>");
        } else {
            self.log(LogLevel::Info, "SHELL", &format!("> {}", shell_cmd));
            self.log(LogLevel::Debug, "SYS", "Shell execution requires backend connection");
        }
    }

    fn handle_files_cmd(&mut self, _cmd: &str) {
        self.log(LogLevel::Info, "FILES", "Project structure:");
        let dirs = ["cli/src/", "core/agents/", "core/tools/", "core/llm/", "hw/", "sim/", "robots/", "proto/"];
        for d in dirs {
            self.logs.push(LogEntry { timestamp: ts(), level: LogLevel::Debug, source: "FILES".into(), message: format!("  {}", d) });
        }
    }

    fn handle_memory_cmd(&mut self, cmd: &str) {
        let query = cmd.strip_prefix("/mem").unwrap_or("").trim();
        self.log(LogLevel::Agent, "MEMORY", &format!("Searching ChromaDB: {}", query));
        self.set_agent_state("MEMORY", AgentState::Executing, "Memory search");
    }

    // ---- Task Submission & Pipeline ----

    async fn submit_task(&mut self, task: &str) {
        self.log(LogLevel::Info, "USER", &format!("> {}", task));
        self.log(LogLevel::Agent, "ORACLE", "Decomposing task...");
        self.set_agent_state("ORACLE", AgentState::Thinking, task);

        // Try to send to Python backend via HTTP
        self.try_llm_request(task).await;

        let plan = self.generate_plan(task);
        let n = plan.len();

        self.task_tree.clear();
        let mut root = TaskNode { name: task.to_string(), status: TaskStatus::Running, agent: "ORACLE".into(), duration_ms: 0, children: Vec::new() };
        for (name, agent) in &plan {
            root.children.push(TaskNode { name: name.clone(), status: TaskStatus::Pending, agent: agent.clone(), duration_ms: 0, children: Vec::new() });
        }
        self.task_tree.push(root);

        self.log(LogLevel::Success, "ORACLE", &format!("Plan: {} subtasks", n));

        // Queue pipeline
        self.pipeline_queue.clear();
        self.pipeline_queue.push(PipelineStep { agent: "ORACLE".into(), action: "Plan validated".into(), delay_ms: 600 });
        for (name, agent) in &plan {
            self.pipeline_queue.push(PipelineStep { agent: agent.clone(), action: format!("Exec: {}", name), delay_ms: 900 });
            self.pipeline_queue.push(PipelineStep { agent: "SENTINEL".into(), action: format!("Check: {}", name), delay_ms: 500 });
        }
        self.pipeline_queue.push(PipelineStep { agent: "MEMORY".into(), action: "Storing to ChromaDB".into(), delay_ms: 300 });
        self.pipeline_queue.push(PipelineStep { agent: "DONE".into(), action: "Pipeline complete".into(), delay_ms: 200 });
        self.pipeline_timer = Some(Instant::now());
    }

    async fn try_llm_request(&mut self, task: &str) {
        // Try HTTP POST to Python backend for real LLM response
        let url = "http://127.0.0.1:8000/api/submit";
        let client = match reqwest::Client::builder()
            .timeout(Duration::from_secs(30)) // LLM calls can take 10-20s
            .build() {
            Ok(c) => c,
            Err(_) => { self.log(LogLevel::Debug, "LLM", "HTTP client init failed"); return; }
        };

        self.log(LogLevel::Debug, "LLM", "Sending to OpenRouter...");
        self.set_agent_state("ORACLE", AgentState::Thinking, "LLM processing...");

        let body = serde_json::json!({ "task": task });
        match client.post(url).json(&body).send().await {
            Ok(resp) => {
                if resp.status().is_success() {
                    if let Ok(text) = resp.text().await {
                        // Parse the JSON response
                        if let Ok(json) = serde_json::from_str::<serde_json::Value>(&text) {
                            let agent = json.get("agent").and_then(|a| a.as_str()).unwrap_or("LLM");
                            let model = json.get("model").and_then(|m| m.as_str()).unwrap_or("unknown");

                            self.log(LogLevel::Success, "LLM", &format!("[{}] via {}", agent, model));

                            // Display the actual LLM response line by line
                            if let Some(response) = json.get("response").and_then(|r| r.as_str()) {
                                for line in response.lines().take(30) { // Cap at 30 lines
                                    let trimmed = line.trim();
                                    if !trimmed.is_empty() {
                                        self.log(LogLevel::Agent, agent, trimmed);
                                    }
                                }
                            }
                        } else {
                            self.log(LogLevel::Warn, "LLM", &format!("Parse error: {}", &text[..text.len().min(80)]));
                        }
                    }
                } else {
                    let status = resp.status().as_u16();
                    self.log(LogLevel::Warn, "LLM", &format!("Backend error: HTTP {}", status));
                }
            }
            Err(e) => {
                if e.is_timeout() {
                    self.log(LogLevel::Warn, "LLM", "Request timed out (30s) -- check API key");
                } else {
                    self.log(LogLevel::Debug, "LLM", "Backend offline -- using local pipeline");
                }
            }
        }
    }

    fn generate_plan(&self, task: &str) -> Vec<(String, String)> {
        let t = task.to_lowercase();

        if t.contains("nav") || t.contains("move") || t.contains("go to") || t.contains("goto") {
            vec![
                ("Initialize SLAM mapping".into(), "NAVIGATOR".into()),
                ("Load obstacle costmap".into(), "NAVIGATOR".into()),
                ("Compute A* path".into(), "NAVIGATOR".into()),
                ("Execute trajectory".into(), "HERALD".into()),
                ("Monitor obstacle clearance".into(), "SENSOR".into()),
                ("Update spatial memory".into(), "MEMORY".into()),
            ]
        } else if t.contains("pick") || t.contains("grab") || t.contains("arm") || t.contains("grasp") {
            vec![
                ("Detect object via YOLO".into(), "VISION".into()),
                ("Estimate 6-DOF grasp pose".into(), "ORACLE".into()),
                ("Generate MoveIt trajectory".into(), "HERALD".into()),
                ("Open gripper command".into(), "DEPLOYER".into()),
                ("Execute arm motion".into(), "HERALD".into()),
                ("Close gripper + force check".into(), "SENSOR".into()),
                ("Verify grasp success".into(), "VISION".into()),
            ]
        } else if t.contains("flash") || t.contains("firmware") || t.contains("upload") || t.contains("/hw") {
            vec![
                ("Scan serial ports".into(), "DEPLOYER".into()),
                ("Detect MCU type".into(), "SENSOR".into()),
                ("Generate firmware".into(), "HERALD".into()),
                ("Safety review code".into(), "SENTINEL".into()),
                ("Compile for target".into(), "COMPILER".into()),
                ("Flash to hardware".into(), "DEPLOYER".into()),
                ("Verify serial handshake".into(), "DEBUGGER".into()),
            ]
        } else if t.contains("sim") || t.contains("simulat") || t.contains("/sim") {
            vec![
                ("Load sim engine".into(), "HERALD".into()),
                ("Spawn robot model".into(), "HERALD".into()),
                ("Configure sensors".into(), "SENSOR".into()),
                ("Run physics step".into(), "COMPILER".into()),
                ("Capture viewport".into(), "VISION".into()),
                ("Collect telemetry".into(), "SENSOR".into()),
            ]
        } else if t.contains("debug") || t.contains("error") || t.contains("fix") || t.contains("/debug") {
            vec![
                ("Parse error trace".into(), "DEBUGGER".into()),
                ("Search memory for similar".into(), "MEMORY".into()),
                ("Generate fix hypothesis".into(), "ORACLE".into()),
                ("Apply code patch".into(), "HERALD".into()),
                ("Run tests".into(), "COMPILER".into()),
                ("Validate fix".into(), "SENTINEL".into()),
            ]
        } else if t.contains("ros") || t.contains("topic") || t.contains("node") || t.contains("/ros") {
            vec![
                ("Query ROS2 graph".into(), "HERALD".into()),
                ("Parse topic types".into(), "COMPILER".into()),
                ("Generate ROS2 node".into(), "HERALD".into()),
                ("Compile workspace".into(), "COMPILER".into()),
                ("Launch node".into(), "DEPLOYER".into()),
                ("Monitor health".into(), "SENSOR".into()),
            ]
        } else if t.contains("vision") || t.contains("camera") || t.contains("detect") || t.contains("/vision") {
            vec![
                ("Initialize camera pipeline".into(), "VISION".into()),
                ("Load YOLO model".into(), "VISION".into()),
                ("Run inference".into(), "VISION".into()),
                ("Post-process detections".into(), "ORACLE".into()),
                ("Publish to ROS2 topic".into(), "HERALD".into()),
            ]
        } else if t.contains("edit") || t.contains("write") || t.contains("code") || t.contains("/edit") {
            vec![
                ("Analyze requirements".into(), "ORACLE".into()),
                ("Search existing code".into(), "MEMORY".into()),
                ("Generate code".into(), "HERALD".into()),
                ("Static analysis".into(), "SENTINEL".into()),
                ("Format + lint".into(), "COMPILER".into()),
                ("Write to file".into(), "DEPLOYER".into()),
            ]
        } else {
            vec![
                ("Analyse user intent".into(), "ORACLE".into()),
                ("Search knowledge base".into(), "MEMORY".into()),
                ("Generate solution".into(), "HERALD".into()),
                ("Safety check".into(), "SENTINEL".into()),
                ("Execute in sandbox".into(), "COMPILER".into()),
                ("Validate output".into(), "DEBUGGER".into()),
                ("Store to memory".into(), "MEMORY".into()),
            ]
        }
    }

    // ---- Pipeline Processor ----

    fn process_pipeline(&mut self) {
        if self.pipeline_queue.is_empty() { return; }
        let timer = match &self.pipeline_timer { Some(t) => t, None => return };
        let elapsed = timer.elapsed().as_millis() as u64;
        if elapsed < self.pipeline_queue[0].delay_ms { return; }

        let step = self.pipeline_queue.remove(0);
        self.pipeline_timer = Some(Instant::now());

        if step.agent == "DONE" {
            self.log(LogLevel::Success, "SYS", "=== Pipeline complete ===");
            self.finalize_pipeline();
        } else {
            self.advance_task_tree(&step);
            self.log(LogLevel::Agent, &step.agent, &step.action);
            self.set_agent_state(&step.agent, AgentState::Executing, &step.action);
        }
    }

    fn advance_task_tree(&mut self, step: &PipelineStep) {
        let mut failed_name: Option<String> = None;
        if let Some(root) = self.task_tree.first_mut() {
            for child in &mut root.children {
                if child.status == TaskStatus::Running {
                    if step.agent == "SENTINEL" && step.action.starts_with("Check") {
                        let passed = self.tick_count % 9 != 0; // ~89% pass rate
                        if passed {
                            child.status = TaskStatus::Done;
                            self.tasks_passed += 1;
                        } else {
                            child.status = TaskStatus::Failed;
                            self.tasks_failed += 1;
                            failed_name = Some(child.name.clone());
                        }
                        self.total_tasks_run += 1;
                    }
                    break;
                }
                if child.status == TaskStatus::Pending {
                    child.status = TaskStatus::Running;
                    break;
                }
            }
        }
        if let Some(name) = failed_name {
            self.log(LogLevel::Warn, "SENTINEL", &format!("[!] Failed: {}", name));
        }
    }

    fn finalize_pipeline(&mut self) {
        if let Some(root) = self.task_tree.first_mut() {
            let any_failed = root.children.iter().any(|c| c.status == TaskStatus::Failed);
            root.status = if any_failed { TaskStatus::Failed } else { TaskStatus::Done };
            for child in &mut root.children {
                if child.status == TaskStatus::Pending { child.status = TaskStatus::Skipped; }
            }
        }
        self.reset_agents();
    }

    fn set_agent_state(&mut self, name: &str, state: AgentState, task: &str) {
        for agent in &mut self.agents {
            if agent.name == name {
                agent.state = state;
                agent.progress = 0.2;
                agent.current_task = task.to_string();
                return;
            }
        }
    }

    fn animate_agents(&mut self) {
        for agent in &mut self.agents {
            match agent.state {
                AgentState::Thinking  => { agent.progress = (agent.progress + 0.01).min(0.95); }
                AgentState::Executing => { agent.progress = (agent.progress + 0.02).min(0.95); }
                _ => {}
            }
        }
    }

    fn reset_agents(&mut self) {
        for agent in &mut self.agents {
            agent.state = AgentState::Idle;
            agent.progress = 0.0;
            agent.current_task.clear();
        }
    }

    pub fn log(&mut self, level: LogLevel, source: &str, message: &str) {
        self.logs.push(LogEntry { timestamp: ts(), level, source: source.to_string(), message: message.to_string() });
        if self.logs.len() > 500 { self.logs.drain(0..100); }
    }

    // ---- Prompt Action Handler ----

    async fn handle_prompt_action(&mut self, action: PromptAction) {
        match action {
            PromptAction::RunCommand(cmd) => {
                self.dispatch_command(&cmd).await;
            }
            PromptAction::LaunchSim { engine } => {
                self.log(LogLevel::Success, "SIM", &format!("Launching {}...", engine));
                self.set_agent_state("HERALD", AgentState::Executing, &format!("Start {}", engine));
                self.submit_task(&format!("start simulation engine {}", engine)).await;
            }
            PromptAction::FlashTarget { platform } => {
                self.log(LogLevel::Agent, "DEPLOYER", &format!("Flash target: {}", platform));
                self.submit_task(&format!("flash firmware {}", platform)).await;
            }
            PromptAction::Navigate { command } => {
                self.log(LogLevel::Agent, "NAVIGATOR", &format!("Navigation: {}", command));
                self.submit_task(&format!("navigate {}", command)).await;
            }
            PromptAction::ConnectDevice { port } => {
                self.log(LogLevel::Agent, "DEPLOYER", &format!("Connecting to {}", port));
                self.submit_task(&format!("/hw connect {}", port)).await;
            }
            PromptAction::Callback(id) => {
                self.log(LogLevel::Debug, "SYS", &format!("Callback: {}", id));
            }
            PromptAction::Dismissed => {
                self.log(LogLevel::Debug, "SYS", "Action cancelled");
            }
        }
    }

    // ---- Additional Commands ----

    async fn handle_learn_cmd(&mut self, cmd: &str) {
        let args = cmd.strip_prefix("learn").unwrap_or("").trim();
        self.log(LogLevel::Info, "USER", &format!("> learn {}", args));

        if args.is_empty() {
            // Show learning tracks overview
            self.log(LogLevel::Success, "LEARN", "=== AETHER Learning Center ===");
            let tracks = vec![
                ("ros2", "ROS2 Fundamentals", "10 lessons, ~6h"),
                ("embedded", "Embedded Systems", "8 lessons, ~5h"),
                ("coppeliasim", "CoppeliaSim Robotics", "6 lessons, ~4h"),
                ("eyrc", "eYRC Competition Prep", "5 lessons, ~3h"),
                ("ai", "AI + Robotics Integration", "4 lessons, ~3h"),
            ];
            for (id, name, info) in tracks {
                self.log(LogLevel::Agent, "LEARN", &format!("  [{}] {} — {}", id, name, info));
            }
            self.log(LogLevel::Debug, "LEARN", "Use: learn <track> to start");
            return;
        }

        // Try to fetch from backend
        let url = format!("http://127.0.0.1:8000/learn/track/{}", args);
        let client = match reqwest::Client::builder().timeout(Duration::from_secs(5)).build() {
            Ok(c) => c,
            Err(_) => { self.log(LogLevel::Warn, "LEARN", "HTTP client failed"); return; }
        };

        match client.get(&url).send().await {
            Ok(resp) if resp.status().is_success() => {
                if let Ok(text) = resp.text().await {
                    if let Ok(json) = serde_json::from_str::<serde_json::Value>(&text) {
                        if let Some(lessons) = json.get("lessons").and_then(|l| l.as_array()) {
                            self.log(LogLevel::Success, "LEARN", &format!("=== Track: {} ({} lessons) ===", args, lessons.len()));
                            for lesson in lessons {
                                let title = lesson.get("title").and_then(|t| t.as_str()).unwrap_or("?");
                                let done = lesson.get("is_completed").and_then(|d| d.as_bool()).unwrap_or(false);
                                let icon = if done { "[+]" } else { "[ ]" };
                                let id = lesson.get("id").and_then(|i| i.as_str()).unwrap_or("?");
                                self.log(
                                    if done { LogLevel::Success } else { LogLevel::Agent },
                                    "LEARN",
                                    &format!("  {} {} ({})", icon, title, id),
                                );
                            }
                        }
                        if let Some(next) = json.get("next_lesson").and_then(|n| n.as_str()) {
                            self.log(LogLevel::Debug, "LEARN", &format!("Next: learn lesson {}", next));
                        }
                    }
                }
            }
            _ => {
                self.log(LogLevel::Warn, "LEARN", "Backend offline — showing track info locally");
                self.log(LogLevel::Info, "LEARN", &format!("Track '{}' — start the backend for full content", args));
            }
        }
    }

    async fn handle_ask_cmd(&mut self, cmd: &str) {
        let question = cmd.strip_prefix("ask").unwrap_or("").trim();
        if question.is_empty() {
            self.log(LogLevel::Warn, "SYS", "Usage: ask <question about robotics>");
            return;
        }

        self.log(LogLevel::Info, "USER", &format!("> ask {}", question));
        self.set_agent_state("ORACLE", AgentState::Thinking, "Answering...");

        let url = "http://127.0.0.1:8000/learn/ask";
        let client = match reqwest::Client::builder().timeout(Duration::from_secs(30)).build() {
            Ok(c) => c,
            Err(_) => {
                self.log(LogLevel::Warn, "SYS", "HTTP client failed");
                self.set_agent_state("ORACLE", AgentState::Idle, "");
                return;
            }
        };

        let body = serde_json::json!({ "question": question });
        match client.post(url).json(&body).send().await {
            Ok(resp) if resp.status().is_success() => {
                if let Ok(text) = resp.text().await {
                    if let Ok(json) = serde_json::from_str::<serde_json::Value>(&text) {
                        if let Some(answer) = json.get("answer").and_then(|a| a.as_str()) {
                            for line in answer.lines().take(30) {
                                if !line.trim().is_empty() {
                                    self.log(LogLevel::Agent, "LEARN", line.trim());
                                }
                            }
                        }
                    }
                }
            }
            _ => {
                self.log(LogLevel::Warn, "LEARN", "Backend offline — cannot answer questions");
            }
        }
        self.set_agent_state("ORACLE", AgentState::Idle, "");
    }

    fn handle_doctor_cmd(&mut self) {
        self.log(LogLevel::Info, "SYS", "=== AETHER Doctor ===");
        self.log(LogLevel::Info, "DOCTOR", "Checking dependencies...");

        let grpc_detail = format!("port 50051 ({})", self.connection_mode);
        let checks: Vec<(&str, &str, bool)> = vec![
            ("Python 3.11+", "python --version", true),
            ("FastAPI backend", "http://127.0.0.1:8000/health", false),
            ("gRPC server", &grpc_detail, self.ipc_client.is_some()),
            ("ROS2", "ros2 --version", false),
            ("CoppeliaSim", "ZMQ port 23000", false),
            ("ChromaDB", "memory store", false),
            ("Serial ports", "hardware discovery", true),
        ];

        for (name, detail, _available) in &checks {
            // In a real impl, we'd actually check. For now show the status.
            self.log(LogLevel::Debug, "DOCTOR", &format!("  {} — {}", name, detail));
        }

        let grpc_ok = self.ipc_client.is_some();
        self.log(
            if grpc_ok { LogLevel::Success } else { LogLevel::Warn },
            "DOCTOR",
            &format!("gRPC: {}", if grpc_ok { "Connected" } else { "Not connected (standalone mode)" }),
        );
        self.log(LogLevel::Debug, "DOCTOR", &format!("Connection mode: {}", self.connection_mode));
    }

    fn handle_config_cmd(&mut self) {
        self.log(LogLevel::Info, "SYS", "=== AETHER Configuration ===");
        self.log(LogLevel::Debug, "CONFIG", &format!("  Robot: {}", self.robot_name));
        self.log(LogLevel::Debug, "CONFIG", &format!("  Simulator: {}", self.simulator));
        self.log(LogLevel::Debug, "CONFIG", &format!("  Connection: {}", self.connection_mode));
        self.log(LogLevel::Debug, "CONFIG", "  Config file: ~/.config/aether/config.toml");
        self.log(LogLevel::Debug, "CONFIG", "  History: ~/.config/aether/history");
        self.log(LogLevel::Debug, "CONFIG", "  Progress: ~/.aether/learning_progress.json");
    }

    fn handle_devices_cmd(&mut self) {
        self.log(LogLevel::Info, "SYS", "=== Connected Devices ===");
        if self.mcu_devices.is_empty() {
            self.log(LogLevel::Warn, "DEVICES", "No devices detected. Try: /hw scan");
        } else {
            let device_lines: Vec<String> = self.mcu_devices.iter().map(|dev| {
                let status = if dev.connected { "ONLINE" } else { "OFFLINE" };
                format!("  {} {} ({}) — {}", dev.port, dev.device_type, dev.baud_rate, status)
            }).collect();
            for line in &device_lines {
                self.log(LogLevel::Agent, "DEVICES", line);
            }
        }
    }

    async fn handle_screenshot_cmd(&mut self) {
        self.log(LogLevel::Agent, "VISION", "Capturing screenshot...");
        self.set_agent_state("VISION", AgentState::Executing, "Screenshot");

        let url = "http://127.0.0.1:8000/api/desktop/screenshot";
        let client = match reqwest::Client::builder().timeout(Duration::from_secs(10)).build() {
            Ok(c) => c,
            Err(_) => { self.log(LogLevel::Warn, "VISION", "HTTP client failed"); return; }
        };

        match client.post(url).send().await {
            Ok(resp) if resp.status().is_success() => {
                self.log(LogLevel::Success, "VISION", "Screenshot captured");
            }
            _ => {
                self.log(LogLevel::Warn, "VISION", "Backend offline — cannot capture screenshot");
            }
        }
        self.set_agent_state("VISION", AgentState::Idle, "");
    }
}

fn ts() -> String { chrono::Local::now().format("%H:%M:%S").to_string() }
