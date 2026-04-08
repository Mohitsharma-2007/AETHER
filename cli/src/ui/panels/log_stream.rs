// Log Stream -- Dark themed, scrollable log viewer with PgUp/PgDn

use ratatui::{
    layout::Rect,
    style::{Color, Modifier, Style},
    text::{Line, Span},
    widgets::{Block, Borders, Paragraph, Scrollbar, ScrollbarOrientation, ScrollbarState},
    Frame,
};
use crate::app::{App, LogLevel};
use crate::ui::dashboard::{BG_PANEL, BORDER, BLUE, TEXT, DIM, GREEN, YELLOW, RED, PURPLE};

pub fn render(f: &mut Frame, app: &App, area: Rect) {
    let log_count = app.logs.len();
    let scroll_info = if app.log_scroll > 0 { format!(" +{}", app.log_scroll) } else { String::new() };
    
    let active_count = app.agents.iter().filter(|a| a.state != crate::app::AgentState::Idle).count();
    let anim = if active_count > 0 { format!(" [{}] Executing... ", app.spinner_char()) } else { String::new() };

    let block = Block::default()
        .borders(Borders::ALL)
        .border_style(Style::default().fg(if active_count > 0 { GREEN } else { BORDER }))
        .title(Span::styled(
            format!(" Logs ({}) {}{} ", log_count, scroll_info, anim),
            Style::default().fg(if active_count > 0 { GREEN } else { BLUE }).add_modifier(Modifier::BOLD),
        ))
        .style(Style::default().bg(BG_PANEL));

    let inner = block.inner(area);
    f.render_widget(block, area);

    let max_visible = inner.height as usize;
    let width = inner.width.max(1) as usize;
    let mut total_visual_lines = 0;
    
    let lines: Vec<Line> = app.logs.iter().map(|log| {
        let tag_color = match log.level {
            LogLevel::Info    => GREEN,
            LogLevel::Warn    => YELLOW,
            LogLevel::Error   => RED,
            LogLevel::Debug   => DIM,
            LogLevel::Success => Color::Rgb(100, 220, 100),
            LogLevel::Agent   => PURPLE,
        };

        let msg_color = match log.level {
            LogLevel::Error   => Color::Rgb(220, 150, 150),
            LogLevel::Warn    => Color::Rgb(220, 200, 150),
            LogLevel::Agent   => Color::Rgb(200, 185, 220),
            LogLevel::Success => Color::Rgb(160, 220, 160),
            _ => TEXT,
        };

        let line = Line::from(vec![
            Span::styled(
                format!(" {} ", log.timestamp),
                Style::default().fg(Color::Rgb(60, 60, 70)),
            ),
            Span::styled(
                format!("{} ", log.level.tag()),
                Style::default().fg(tag_color).add_modifier(Modifier::BOLD),
            ),
            Span::styled(
                format!("{:>8} | ", log.source),
                Style::default().fg(Color::Rgb(80, 80, 95)),
            ),
            Span::styled(
                log.message.clone(),
                Style::default().fg(msg_color),
            ),
        ]);
        
        let text_len = log.timestamp.len() + 3 + log.level.tag().len() + 1 + log.source.len() + 3 + log.message.len();
        total_visual_lines += (text_len.saturating_sub(1) / width) + 1;
        line
    }).collect();

    let scroll_back = app.log_scroll as usize;
    let max_scroll = total_visual_lines.saturating_sub(max_visible);
    let current_scroll = max_scroll.saturating_sub(scroll_back);

    let paragraph = Paragraph::new(lines)
        .style(Style::default().bg(BG_PANEL))
        .wrap(ratatui::widgets::Wrap { trim: false })
        .scroll((current_scroll as u16, 0));
        
    f.render_widget(paragraph, inner);

    // Scroll indicator
    if total_visual_lines > max_visible {
        let position = if scroll_back == 0 { total_visual_lines } else { total_visual_lines.saturating_sub(scroll_back) };
        let mut scrollbar_state = ScrollbarState::new(total_visual_lines).position(position);
        let scrollbar = Scrollbar::new(ScrollbarOrientation::VerticalRight)
            .style(Style::default().fg(Color::Rgb(60, 60, 80)));
        f.render_stateful_widget(scrollbar, area, &mut scrollbar_state);
    }
}
