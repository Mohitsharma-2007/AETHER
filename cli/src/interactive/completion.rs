// Tab Completion — context-aware command completions

/// Tab completer for AETHER CLI commands
pub struct TabCompleter {
    /// All known command prefixes
    commands: Vec<String>,
    /// Last completion state
    last_prefix: String,
    last_index: usize,
}

#[allow(dead_code)]
impl TabCompleter {
    pub fn new() -> Self {
        let commands = vec![
            // Built-in commands
            "help", "clear", "status", "reset", "history", "score", "agents", "quit",
            // Slash commands
            "/ros topic list", "/ros node list", "/ros launch",
            "/sim", "/sim list", "/sim start", "/sim open", "/sim load", "/sim stop", "/sim analyze",
            "/hw scan", "/hw flash", "/hw connect", "/hw send", "/hw monitor", "/hw devices",
            "/nav goto", "/nav slam start", "/nav slam save",
            "/vision detect", "/vision analyze", "/vision cam",
            "/debug",
            "/edit", "/run", "/exec", "/ls", "/files",
            "/mem search", "/mem store", "/mem recall",
            "/search", "/browse",
            // Natural language starters
            "navigate to", "move to", "go to",
            "pick up", "grab", "place",
            "flash firmware to",
            "open", "launch", "start",
            "compile", "build",
            "detect", "scan for",
            "connect to",
            // Learning
            "learn", "learn ros2", "learn embedded", "learn coppeliasim", "learn eyrc", "learn ai",
            "ask",
            // System
            "doctor", "config", "logs",
            "workspace", "ws",
        ]
        .into_iter()
        .map(String::from)
        .collect();

        Self {
            commands,
            last_prefix: String::new(),
            last_index: 0,
        }
    }

    /// Get completions matching the current input
    pub fn complete(&mut self, input: &str) -> Vec<String> {
        let lower = input.to_lowercase();
        self.commands
            .iter()
            .filter(|c| c.to_lowercase().starts_with(&lower))
            .cloned()
            .collect()
    }

    /// Get the next tab completion cycling through matches
    pub fn next_completion(&mut self, input: &str) -> Option<String> {
        let lower = input.to_lowercase();

        // Reset cycle if prefix changed
        if lower != self.last_prefix {
            self.last_prefix = lower.clone();
            self.last_index = 0;
        }

        let matches: Vec<&String> = self
            .commands
            .iter()
            .filter(|c| c.to_lowercase().starts_with(&lower))
            .collect();

        if matches.is_empty() {
            return None;
        }

        let result = matches[self.last_index % matches.len()].clone();
        self.last_index += 1;
        Some(result)
    }

    /// Add dynamic completions (e.g., discovered COM ports, scene names)
    pub fn add_completions(&mut self, items: Vec<String>) {
        for item in items {
            if !self.commands.contains(&item) {
                self.commands.push(item);
            }
        }
    }

    /// Add discovered serial ports (Windows COM ports)
    pub fn add_serial_ports(&mut self, ports: Vec<String>) {
        for port in ports {
            self.add_completions(vec![
                format!("/hw connect {}", port),
                format!("/hw flash {}", port),
                format!("/hw monitor {}", port),
            ]);
        }
    }

    /// Add discovered simulation scenes
    pub fn add_scenes(&mut self, scenes: Vec<String>) {
        for scene in scenes {
            self.add_completions(vec![
                format!("/sim load {}", scene),
                format!("/sim open {}", scene),
            ]);
        }
    }
}
