// AETHER Dashboard — Feynman-inspired dark layout
// Dark charcoal bg, olive/sage accents, clean spacing

use ratatui::{
    layout::{Constraint, Direction, Layout},
    style::{Color, Style},
    widgets::{Block, Clear},
    Frame,
};
use crate::app::App;

// ── Color Palette ──
pub const BG:       Color = Color::Rgb(30, 30, 35);
pub const BG_PANEL: Color = Color::Rgb(38, 38, 44);
pub const BG_INPUT: Color = Color::Rgb(45, 50, 42);
pub const BORDER:   Color = Color::Rgb(55, 55, 65);
pub const ACCENT:   Color = Color::Rgb(140, 160, 110);  // olive green
pub const TEXT:     Color = Color::Rgb(190, 190, 185);
pub const DIM:      Color = Color::Rgb(90, 90, 100);
pub const BLUE:     Color = Color::Rgb(100, 140, 200);
pub const GREEN:    Color = Color::Rgb(120, 190, 120);
pub const YELLOW:   Color = Color::Rgb(200, 180, 100);
pub const RED:      Color = Color::Rgb(200, 100, 100);
pub const PURPLE:   Color = Color::Rgb(160, 130, 200);
pub const CYAN:     Color = Color::Rgb(100, 190, 200);

pub fn render(f: &mut Frame, app: &App) {
    // Fill entire screen with dark bg
    let full = f.size();
    f.render_widget(Clear, full);
    f.render_widget(
        Block::default().style(Style::default().bg(BG)),
        full,
    );

    let chunks = Layout::default()
        .direction(Direction::Vertical)
        .constraints([
            Constraint::Length(8),    // Banner + info
            Constraint::Min(0),      // Main content
            Constraint::Length(3),    // Telemetry
            Constraint::Length(3),    // Input box
        ])
        .split(full);

    // Left sidebar: agent status + MCU devices
    // Main area: task tree + log stream
    let main_chunks = Layout::default()
        .direction(Direction::Horizontal)
        .constraints([
            Constraint::Length(26),      // Left sidebar
            Constraint::Percentage(40),  // Task tree
            Constraint::Percentage(60),  // Log stream
        ])
        .split(chunks[1]);

    // Split left sidebar between agents and MCU panel
    let sidebar_height = main_chunks[0].height;
    let left_chunks = if !app.mcu_devices.is_empty() && sidebar_height > 16 {
        Layout::default()
            .direction(Direction::Vertical)
            .constraints([
                Constraint::Min(12),     // Agent status
                Constraint::Length(sidebar_height.saturating_sub(12).max(4)), // MCU devices
            ])
            .split(main_chunks[0])
    } else {
        // No MCU devices — agents take full sidebar
        Layout::default()
            .direction(Direction::Vertical)
            .constraints([Constraint::Min(0)])
            .split(main_chunks[0])
    };

    super::panels::header::render(f, app, chunks[0]);
    super::panels::agent_status::render(f, app, left_chunks[0]);

    // MCU panel only if devices present and space available
    if left_chunks.len() > 1 {
        super::panels::mcu_panel::render(f, app, left_chunks[1]);
    }

    super::panels::task_tree::render(f, app, main_chunks[1]);
    super::panels::log_stream::render(f, app, main_chunks[2]);
    super::panels::sensor_bar::render(f, app, chunks[2]);
    super::panels::input_box::render(f, app, chunks[3]);

    // Prompt overlay — renders on top of everything when active
    super::panels::prompt_overlay::render(f, &app.prompt_state);
}
