// AETHER UI styles and color theme

use ratatui::style::{Color, Modifier, Style};

#[allow(dead_code)]
pub struct Theme;

#[allow(dead_code)]
impl Theme {
    pub fn header() -> Style {
        Style::default().fg(Color::Cyan).add_modifier(Modifier::BOLD)
    }

    pub fn border() -> Style {
        Style::default().fg(Color::DarkGray)
    }

    pub fn border_active() -> Style {
        Style::default().fg(Color::Cyan)
    }

    pub fn info() -> Style {
        Style::default().fg(Color::Green)
    }

    pub fn warn() -> Style {
        Style::default().fg(Color::Yellow)
    }

    pub fn error() -> Style {
        Style::default().fg(Color::Red)
    }

    pub fn debug() -> Style {
        Style::default().fg(Color::Cyan)
    }

    pub fn agent_oracle() -> Style {
        Style::default().fg(Color::Blue).add_modifier(Modifier::BOLD)
    }

    pub fn agent_herald() -> Style {
        Style::default().fg(Color::Green).add_modifier(Modifier::BOLD)
    }

    pub fn agent_sentinel() -> Style {
        Style::default().fg(Color::Yellow).add_modifier(Modifier::BOLD)
    }

    pub fn agent_navigator() -> Style {
        Style::default().fg(Color::Cyan).add_modifier(Modifier::BOLD)
    }

    pub fn agent_sensor() -> Style {
        Style::default().fg(Color::Magenta).add_modifier(Modifier::BOLD)
    }
}
