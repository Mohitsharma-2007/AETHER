// Header -- Big centered AETHER banner + info bar

use ratatui::{
    layout::{Alignment, Constraint, Direction, Layout, Rect},
    style::{Color, Modifier, Style},
    text::{Line, Span},
    widgets::{Block, Borders, Paragraph},
    Frame,
};
use crate::app::{App, InputMode, AgentState};
use crate::ui::dashboard::{BG, BORDER, ACCENT, TEXT, DIM, GREEN};

pub fn render(f: &mut Frame, app: &App, area: Rect) {
    let block = Block::default().style(Style::default().bg(BG));
    f.render_widget(block, area);

    let chunks = Layout::default()
        .direction(Direction::Vertical)
        .constraints([
            Constraint::Length(5),  // Banner
            Constraint::Length(3),  // Info bar
        ])
        .split(area);

    // ── Big Centered Banner ──
    let banner = vec![
        Line::from(""),
        Line::from(Span::styled(
            "    _    _____ _____ _   _ _____ ____  ",
            Style::default().fg(ACCENT).add_modifier(Modifier::BOLD),
        )),
        Line::from(Span::styled(
            "   / \\  | ____|_   _| | | | ____|  _ \\ ",
            Style::default().fg(ACCENT).add_modifier(Modifier::BOLD),
        )),
        Line::from(Span::styled(
            "  / _ \\ |  _|   | | | |_| |  _| | |_) |",
            Style::default().fg(ACCENT).add_modifier(Modifier::BOLD),
        )),
        Line::from(Span::styled(
            " / ___ \\| |___  | | |  _  | |___|  _ < ",
            Style::default().fg(Color::Rgb(120, 140, 100)),
        )),
    ];
    let banner_p = Paragraph::new(banner)
        .alignment(Alignment::Center)
        .style(Style::default().bg(BG));
    f.render_widget(banner_p, chunks[0]);

    // ── Info Bar ──
    let info_block = Block::default()
        .borders(Borders::TOP)
        .border_style(Style::default().fg(BORDER))
        .style(Style::default().bg(BG));

    let info_inner = info_block.inner(chunks[1]);
    f.render_widget(info_block, chunks[1]);

    let info_cols = Layout::default()
        .direction(Direction::Horizontal)
        .constraints([Constraint::Percentage(50), Constraint::Percentage(50)])
        .split(info_inner);

    let active_count = app.agents.iter().filter(|a| a.state != AgentState::Idle).count();
    let mode_str = match app.input_mode {
        InputMode::Insert => "INSERT",
        InputMode::Normal => "NORMAL",
    };

    let left = Paragraph::new(vec![
        Line::from(vec![
            Span::styled("  robot ", Style::default().fg(DIM)),
            Span::styled(&app.robot_name, Style::default().fg(TEXT)),
            Span::styled("  sim ", Style::default().fg(DIM)),
            Span::styled(&app.simulator, Style::default().fg(TEXT)),
        ]),
        Line::from(vec![
            Span::styled("  agents ", Style::default().fg(DIM)),
            Span::styled(
                if active_count > 0 { format!("{} {}/10 active", app.spinner_char(), active_count) } else { "0/10 active".to_string() }, 
                Style::default().fg(if active_count > 0 { GREEN } else { DIM })
            ),
            Span::styled("  up ", Style::default().fg(DIM)),
            Span::styled(app.uptime_str(), Style::default().fg(DIM)),
            Span::styled("  pass ", Style::default().fg(DIM)),
            Span::styled(format!("{}", app.tasks_passed), Style::default().fg(GREEN)),
            Span::styled("/", Style::default().fg(DIM)),
            Span::styled(format!("{}", app.tasks_failed), Style::default().fg(if app.tasks_failed > 0 { crate::ui::dashboard::RED } else { DIM })),
        ]),
    ]).style(Style::default().bg(BG));
    f.render_widget(left, info_cols[0]);

    let right = Paragraph::new(vec![
        Line::from(vec![
            Span::styled("  mode ", Style::default().fg(DIM)),
            Span::styled(mode_str, Style::default().fg(ACCENT).add_modifier(Modifier::BOLD)),
            Span::styled("  conn ", Style::default().fg(DIM)),
            Span::styled(
                &app.connection_mode,
                Style::default().fg(if app.ipc_client.is_some() { GREEN } else { Color::Rgb(180, 160, 100) }),
            ),
        ]),
        Line::from(vec![
            Span::styled("  keys ", Style::default().fg(DIM)),
            Span::styled("Tab", Style::default().fg(ACCENT)),
            Span::styled("=panel ", Style::default().fg(DIM)),
            Span::styled("PgUp/Dn", Style::default().fg(ACCENT)),
            Span::styled("=scroll ", Style::default().fg(DIM)),
            Span::styled("C-q", Style::default().fg(ACCENT)),
            Span::styled("=quit", Style::default().fg(DIM)),
        ]),
    ]).style(Style::default().bg(BG));
    f.render_widget(right, info_cols[1]);
}
