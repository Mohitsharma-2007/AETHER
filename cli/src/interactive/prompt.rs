// Interactive Prompt Engine — TUI-native overlays (not stdin)
// Renders confirm, picker, danger-confirm, and text-input as ratatui overlays

/// Active prompt state — when not None, the prompt overlay captures all key events
#[derive(Debug, Clone)]
#[allow(dead_code)]
pub enum PromptState {
    /// No active prompt
    None,

    /// Simple yes/no confirmation
    Confirm {
        title: String,
        message: String,
        on_yes: PromptAction,
    },

    /// Pick one item from a list
    Pick {
        title: String,
        options: Vec<String>,
        selected: usize,
        on_select: PromptAction,
    },

    /// Dangerous action confirmation — requires typing "confirm" to proceed
    DangerConfirm {
        title: String,
        message: String,
        typed: String,
        on_confirm: PromptAction,
    },

    /// Free text input prompt
    TextInput {
        title: String,
        placeholder: String,
        value: String,
        cursor: usize,
        on_submit: PromptAction,
    },
}

/// What to do when a prompt resolves
#[derive(Debug, Clone)]
#[allow(dead_code)]
pub enum PromptAction {
    /// Execute a command string
    RunCommand(String),
    /// Launch a sim engine with a scene
    LaunchSim { engine: String },
    /// Flash firmware to a target
    FlashTarget { platform: String },
    /// Navigate to coordinates
    Navigate { command: String },
    /// Connect to a device
    ConnectDevice { port: String },
    /// Generic callback with an ID
    Callback(String),
    /// No action (dismissed)
    Dismissed,
}

impl PromptState {
    pub fn is_active(&self) -> bool {
        !matches!(self, PromptState::None)
    }

    /// Handle a key event while prompt is active. Returns Some(PromptAction) if resolved.
    pub fn handle_key(&mut self, key: crossterm::event::KeyCode) -> Option<PromptAction> {
        use crossterm::event::KeyCode;

        match self {
            PromptState::None => None,

            PromptState::Confirm { on_yes, .. } => match key {
                KeyCode::Char('y') | KeyCode::Char('Y') | KeyCode::Enter => {
                    let action = on_yes.clone();
                    *self = PromptState::None;
                    Some(action)
                }
                KeyCode::Char('n') | KeyCode::Char('N') | KeyCode::Esc => {
                    *self = PromptState::None;
                    Some(PromptAction::Dismissed)
                }
                _ => None,
            },

            PromptState::Pick {
                options,
                selected,
                on_select,
                ..
            } => match key {
                KeyCode::Up | KeyCode::Char('k') => {
                    *selected = selected.saturating_sub(1);
                    None
                }
                KeyCode::Down | KeyCode::Char('j') => {
                    if *selected + 1 < options.len() {
                        *selected += 1;
                    }
                    None
                }
                KeyCode::Enter => {
                    // Embed the selection in the action
                    let mut action = on_select.clone();
                    match &mut action {
                        PromptAction::RunCommand(ref mut cmd) => {
                            let choice = &options[*selected];
                            *cmd = cmd.replace("{}", choice);
                        }
                        PromptAction::LaunchSim { ref mut engine } => {
                            *engine = options[*selected].clone();
                        }
                        PromptAction::FlashTarget { ref mut platform } => {
                            *platform = options[*selected].clone();
                        }
                        _ => {}
                    }
                    *self = PromptState::None;
                    Some(action)
                }
                KeyCode::Esc => {
                    *self = PromptState::None;
                    Some(PromptAction::Dismissed)
                }
                _ => None,
            },

            PromptState::DangerConfirm {
                typed,
                on_confirm,
                ..
            } => match key {
                KeyCode::Char(c) => {
                    typed.push(c);
                    if typed == "confirm" {
                        let action = on_confirm.clone();
                        *self = PromptState::None;
                        Some(action)
                    } else {
                        None
                    }
                }
                KeyCode::Backspace => {
                    typed.pop();
                    None
                }
                KeyCode::Esc => {
                    *self = PromptState::None;
                    Some(PromptAction::Dismissed)
                }
                _ => None,
            },

            PromptState::TextInput {
                value,
                cursor,
                on_submit,
                ..
            } => match key {
                KeyCode::Char(c) => {
                    value.insert(*cursor, c);
                    *cursor += 1;
                    None
                }
                KeyCode::Backspace => {
                    if *cursor > 0 {
                        *cursor -= 1;
                        value.remove(*cursor);
                    }
                    None
                }
                KeyCode::Left => {
                    *cursor = cursor.saturating_sub(1);
                    None
                }
                KeyCode::Right => {
                    if *cursor < value.len() {
                        *cursor += 1;
                    }
                    None
                }
                KeyCode::Enter => {
                    let mut action = on_submit.clone();
                    if let PromptAction::RunCommand(ref mut cmd) = action {
                        *cmd = cmd.replace("{}", value);
                    }
                    *self = PromptState::None;
                    Some(action)
                }
                KeyCode::Esc => {
                    *self = PromptState::None;
                    Some(PromptAction::Dismissed)
                }
                _ => None,
            },
        }
    }
}
