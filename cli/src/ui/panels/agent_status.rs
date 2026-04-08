// Agent Status -- Compact dark cards for 10 agents

use ratatui::{
    layout::Rect,
    style::{Color, Modifier, Style},
    text::{Line, Span},
    widgets::{Block, Borders, Paragraph},
    Frame,
};
use crate::app::{App, AgentState};
use crate::ui::dashboard::{BG_PANEL, BORDER, ACCENT, TEXT, DIM, GREEN, YELLOW};

pub fn render(f: &mut Frame, app: &App, area: Rect) {
    let active = app.agents.iter().filter(|a| a.state != AgentState::Idle).count();
    let block = Block::default()
        .borders(Borders::ALL)
        .border_style(Style::default().fg(BORDER))
        .title(Span::styled(
            format!(" Agents {}/{} ", active, app.agents.len()),
            Style::default().fg(ACCENT).add_modifier(Modifier::BOLD),
        ))
        .style(Style::default().bg(BG_PANEL));

    let inner = block.inner(area);
    f.render_widget(block, area);

    let agent_colors: Vec<Color> = vec![
        Color::Rgb(100, 140, 200), // ORACLE
        Color::Rgb(120, 190, 120), // HERALD
        Color::Rgb(200, 180, 100), // SENTINEL
        Color::Rgb(100, 190, 200), // NAVIGATOR
        Color::Rgb(160, 130, 200), // SENSOR
        Color::Rgb(180, 160, 120), // COMPILER
        Color::Rgb(200, 130, 130), // DEBUGGER
        Color::Rgb(130, 180, 180), // VISION
        Color::Rgb(170, 150, 100), // DEPLOYER
        Color::Rgb(140, 140, 180), // MEMORY
    ];

    let mut lines: Vec<Line> = Vec::new();

    for (i, agent) in app.agents.iter().enumerate() {
        let color = agent_colors.get(i).copied().unwrap_or(TEXT);

        let (ind, ind_color) = match agent.state {
            AgentState::Idle      => (".", DIM),
            AgentState::Thinking  => ("~", YELLOW),
            AgentState::Executing => (">", GREEN),
            AgentState::Done      => ("+", GREEN),
            AgentState::Error     => ("!", Color::Rgb(200, 100, 100)),
        };

        // Compact: one line per agent
        let bar_w: usize = 6;
        let filled = (agent.progress * bar_w as f32) as usize;
        let bar_str = format!("{}{}", "#".repeat(filled), "-".repeat(bar_w - filled));

        lines.push(Line::from(vec![
            Span::styled(format!(" {} ", ind), Style::default().fg(ind_color)),
            Span::styled(
                format!("{:<9}", agent.name),
                Style::default().fg(color).add_modifier(Modifier::BOLD),
            ),
            Span::styled(
                bar_str,
                Style::default().fg(if agent.state == AgentState::Idle { DIM } else { color }),
            ),
        ]));
    }

    let paragraph = Paragraph::new(lines).style(Style::default().bg(BG_PANEL));
    f.render_widget(paragraph, inner);
}
