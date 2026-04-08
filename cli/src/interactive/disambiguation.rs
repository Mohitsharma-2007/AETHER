// Disambiguation — multi-step guided selection for ambiguous commands

use super::prompt::{PromptAction, PromptState};

/// Simulation engines available
const SIM_ENGINES: &[&str] = &["CoppeliaSim", "Gazebo", "Webots"];

/// Flash target platforms
const FLASH_PLATFORMS: &[&str] = &["Arduino (avrdude)", "ESP32 (esptool)", "STM32 (st-flash)", "Raspberry Pi Pico"];

/// Drive/navigation modes
const NAV_MODES: &[&str] = &["Autonomous (Nav2)", "Manual teleop", "Waypoint following", "SLAM mapping"];

/// Resolve an ambiguous "sim" command by showing engine picker
pub fn resolve_simulation_intent(args: &str) -> PromptState {
    if args.is_empty() || args == "start" || args == "open" {
        PromptState::Pick {
            title: "Select Simulation Engine".into(),
            options: SIM_ENGINES.iter().map(|s| s.to_string()).collect(),
            selected: 0,
            on_select: PromptAction::LaunchSim {
                engine: String::new(), // Will be filled by picker
            },
        }
    } else {
        // Has specific args, no disambiguation needed
        PromptState::None
    }
}

/// Resolve an ambiguous "flash" command by showing platform picker
pub fn resolve_flash_intent(args: &str) -> PromptState {
    if args.is_empty() {
        PromptState::Pick {
            title: "Select Flash Target".into(),
            options: FLASH_PLATFORMS.iter().map(|s| s.to_string()).collect(),
            selected: 0,
            on_select: PromptAction::FlashTarget {
                platform: String::new(),
            },
        }
    } else {
        PromptState::None
    }
}

/// Resolve an ambiguous "drive" / "navigate" command
pub fn resolve_drive_intent(args: &str) -> PromptState {
    if args.is_empty() || args == "start" {
        PromptState::Pick {
            title: "Select Navigation Mode".into(),
            options: NAV_MODES.iter().map(|s| s.to_string()).collect(),
            selected: 0,
            on_select: PromptAction::Navigate {
                command: String::new(),
            },
        }
    } else {
        PromptState::None
    }
}

/// Check if a command is ambiguous and needs disambiguation
pub fn needs_disambiguation(cmd: &str) -> Option<PromptState> {
    let lower = cmd.trim().to_lowercase();

    if lower == "sim" || lower == "sim start" || lower == "sim open" {
        let args = lower.strip_prefix("sim").unwrap_or("").trim();
        let prompt = resolve_simulation_intent(args);
        if prompt.is_active() {
            return Some(prompt);
        }
    }

    if lower == "flash" || lower == "/hw flash" {
        let args = lower.strip_prefix("flash")
            .or_else(|| lower.strip_prefix("/hw flash"))
            .unwrap_or("")
            .trim();
        let prompt = resolve_flash_intent(args);
        if prompt.is_active() {
            return Some(prompt);
        }
    }

    if lower == "drive" || lower == "navigate" || lower == "nav" {
        let args = "";
        let prompt = resolve_drive_intent(args);
        if prompt.is_active() {
            return Some(prompt);
        }
    }

    None
}
