// MCU Devices Panel — shows connected hardware with status

use ratatui::{
    layout::Rect,
    style::{Color, Modifier, Style},
    text::{Line, Span},
    widgets::{Block, Borders, Paragraph},
    Frame,
};
use crate::app::App;
use crate::ui::dashboard::{BG_PANEL, BORDER, ACCENT, TEXT, DIM, GREEN, CYAN};

pub fn render(f: &mut Frame, app: &App, area: Rect) {
    let device_count = app.mcu_devices.len();
    let connected = app.mcu_devices.iter().filter(|d| d.connected).count();

    let block = Block::default()
        .borders(Borders::ALL)
        .border_style(Style::default().fg(BORDER))
        .title(Span::styled(
            format!(" MCU Devices {}/{} ", connected, device_count),
            Style::default().fg(CYAN).add_modifier(Modifier::BOLD),
        ))
        .style(Style::default().bg(BG_PANEL));

    let inner = block.inner(area);
    f.render_widget(block, area);

    let mut lines: Vec<Line> = Vec::new();

    if app.mcu_devices.is_empty() {
        lines.push(Line::from(""));
        lines.push(Line::from(Span::styled(
            "  No devices detected",
            Style::default().fg(DIM),
        )));
        lines.push(Line::from(Span::styled(
            "  Try: /hw scan",
            Style::default().fg(DIM),
        )));
    } else {
        for device in &app.mcu_devices {
            let (icon, color) = if device.connected {
                ("*", GREEN)
            } else {
                (".", DIM)
            };

            lines.push(Line::from(vec![
                Span::styled(format!(" {} ", icon), Style::default().fg(color)),
                Span::styled(
                    format!("{:<12}", device.port),
                    Style::default().fg(if device.connected { TEXT } else { DIM }),
                ),
                Span::styled(
                    format!("{:<10}", device.device_type),
                    Style::default().fg(ACCENT),
                ),
            ]));

            if device.connected {
                lines.push(Line::from(vec![
                    Span::styled("   ", Style::default().fg(DIM)),
                    Span::styled(
                        format!("{}baud", device.baud_rate),
                        Style::default().fg(DIM),
                    ),
                    Span::styled(" | ", Style::default().fg(Color::Rgb(50, 50, 60))),
                    Span::styled(
                        &device.last_message,
                        Style::default().fg(Color::Rgb(120, 120, 140)),
                    ),
                ]));
            }
        }
    }

    let paragraph = Paragraph::new(lines).style(Style::default().bg(BG_PANEL));
    f.render_widget(paragraph, inner);
}
