// Sensor/Telemetry Bar â€” Compact dark inline readouts

use ratatui::{
    layout::Rect,
    style::{Modifier, Style},
    text::{Line, Span},
    widgets::{Block, Borders, Paragraph},
    Frame,
};
use crate::app::{App, SensorStatus};
use crate::ui::dashboard::{BG_PANEL, BORDER, TEXT, DIM, GREEN, YELLOW};

pub fn render(f: &mut Frame, app: &App, area: Rect) {
    let block = Block::default()
        .borders(Borders::ALL)
        .border_style(Style::default().fg(BORDER))
        .title(Span::styled(" Telemetry ", Style::default().fg(YELLOW).add_modifier(Modifier::BOLD)))
        .style(Style::default().bg(BG_PANEL));

    let inner = block.inner(area);
    f.render_widget(block, area);

    let spans: Vec<Span> = app.sensors.iter().flat_map(|sensor| {
        let (dot, color) = match sensor.status {
            SensorStatus::Online  => ("*", GREEN),
            SensorStatus::Warning => ("~", YELLOW),
            SensorStatus::Offline => (".", DIM),
        };

        let val_color = match sensor.status {
            SensorStatus::Online  => TEXT,
            SensorStatus::Warning => YELLOW,
            SensorStatus::Offline => DIM,
        };

        vec![
            Span::raw(" "),
            Span::styled(dot, Style::default().fg(color)),
            Span::styled(format!("{}:", sensor.name), Style::default().fg(DIM)),
            Span::styled(
                format!("{:.0}{}", sensor.value, sensor.unit),
                Style::default().fg(val_color).add_modifier(Modifier::BOLD),
            ),
            Span::raw("  "),
        ]
    }).collect();

    let paragraph = Paragraph::new(vec![Line::from(spans)])
        .style(Style::default().bg(BG_PANEL));
    f.render_widget(paragraph, inner);
}
