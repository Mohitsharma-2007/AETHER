// Task Tree â€” Dark themed hierarchical plan view

use ratatui::{
    layout::Rect,
    style::{Color, Modifier, Style},
    text::{Line, Span},
    widgets::{Block, Borders, Paragraph},
    Frame,
};
use crate::app::{App, TaskStatus};
use crate::ui::dashboard::{BG_PANEL, BORDER, ACCENT, TEXT, DIM, GREEN, YELLOW, RED};

pub fn render(f: &mut Frame, app: &App, area: Rect) {
    let block = Block::default()
        .borders(Borders::ALL)
        .border_style(Style::default().fg(BORDER))
        .title(Span::styled(" Task Plan ", Style::default().fg(GREEN).add_modifier(Modifier::BOLD)))
        .style(Style::default().bg(BG_PANEL));

    let inner = block.inner(area);
    f.render_widget(block, area);

    let mut lines: Vec<Line> = Vec::new();

    if app.task_tree.is_empty() {
        lines.push(Line::from(""));
        lines.push(Line::from(Span::styled(
            "  No active task plan",
            Style::default().fg(DIM),
        )));
        lines.push(Line::from(""));
        lines.push(Line::from(Span::styled(
            "  Try these commands:",
            Style::default().fg(DIM),
        )));
        lines.push(Line::from(vec![
            Span::styled("  > ", Style::default().fg(ACCENT)),
            Span::styled("Navigate to kitchen", Style::default().fg(Color::Rgb(110, 130, 90))),
        ]));
        lines.push(Line::from(vec![
            Span::styled("  > ", Style::default().fg(ACCENT)),
            Span::styled("Flash firmware to ESP32", Style::default().fg(Color::Rgb(110, 130, 90))),
        ]));
        lines.push(Line::from(vec![
            Span::styled("  > ", Style::default().fg(ACCENT)),
            Span::styled("Pick up the red cube", Style::default().fg(Color::Rgb(110, 130, 90))),
        ]));
    } else {
        for task in &app.task_tree {
            let (icon, color) = status_style(&task.status);
            lines.push(Line::from(vec![
                Span::styled(format!(" {} ", icon), Style::default().fg(color)),
                Span::styled(
                    truncate(&task.name, inner.width as usize - 6),
                    Style::default().fg(TEXT).add_modifier(Modifier::BOLD),
                ),
            ]));

            let total = task.children.len();
            let done = task.children.iter().filter(|c| c.status == TaskStatus::Done).count();
            let failed = task.children.iter().filter(|c| c.status == TaskStatus::Failed).count();

            lines.push(Line::from(vec![
                Span::styled(
                    format!("   {}/{} done", done, total),
                    Style::default().fg(DIM),
                ),
                if failed > 0 {
                    Span::styled(format!(" {} failed", failed), Style::default().fg(RED))
                } else {
                    Span::raw("")
                },
            ]));
            lines.push(Line::from(""));

            for (i, child) in task.children.iter().enumerate() {
                let is_last = i == task.children.len() - 1;
                let (icon, color) = status_style(&child.status);
                let conn = if is_last { "`-" } else { "|-" };

                lines.push(Line::from(vec![
                    Span::styled(format!("   {} ", conn), Style::default().fg(BORDER)),
                    Span::styled(format!("{} ", icon), Style::default().fg(color)),
                    Span::styled(
                        truncate(&child.name, inner.width as usize - 14),
                        Style::default().fg(match child.status {
                            TaskStatus::Done => GREEN,
                            TaskStatus::Failed => RED,
                            TaskStatus::Running => YELLOW,
                            _ => DIM,
                        }),
                    ),
                    Span::styled(
                        format!(" <{}>", child.agent),
                        Style::default().fg(Color::Rgb(70, 70, 80)),
                    ),
                ]));
            }
        }
    }

    let paragraph = Paragraph::new(lines)
        .style(Style::default().bg(BG_PANEL));
    f.render_widget(paragraph, inner);
}

fn status_style(status: &TaskStatus) -> (&'static str, Color) {
    match status {
        TaskStatus::Pending => ("[ ]", DIM),
        TaskStatus::Running => ("[>]", YELLOW),
        TaskStatus::Done    => ("[+]", GREEN),
        TaskStatus::Failed  => ("[!]", RED),
        TaskStatus::Skipped => ("[-]", DIM),
    }
}

fn truncate(s: &str, max: usize) -> String {
    if s.len() <= max { s.to_string() } else { format!("{}..", &s[..max.saturating_sub(2)]) }
}
