// Input Box â€” Feynman-style clean dark input with cursor

use ratatui::{
    layout::Rect,
    style::{Color, Modifier, Style},
    text::{Line, Span},
    widgets::{Block, Borders, Paragraph},
    Frame,
};
use crate::app::{App, InputMode};
use crate::ui::dashboard::{BG_INPUT, BG_PANEL, BORDER, ACCENT, TEXT, DIM};

pub fn render(f: &mut Frame, app: &App, area: Rect) {
    let (border_color, bg) = match app.input_mode {
        InputMode::Insert => (ACCENT, BG_INPUT),
        InputMode::Normal => (BORDER, BG_PANEL),
    };

    let title = match app.input_mode {
        InputMode::Insert => " > Type a command (Esc=normal) ",
        InputMode::Normal => " Press i to type ",
    };

    let block = Block::default()
        .borders(Borders::ALL)
        .border_style(Style::default().fg(border_color))
        .title(Span::styled(title, Style::default().fg(border_color)))
        .style(Style::default().bg(bg));

    let inner = block.inner(area);
    f.render_widget(block, area);

    // Build input display
    let mut spans = Vec::new();

    spans.push(Span::styled(
        " > ",
        Style::default().fg(ACCENT).add_modifier(Modifier::BOLD),
    ));

    if app.input.is_empty() && app.input_mode == InputMode::Insert {
        // Cursor on empty input
        spans.push(Span::styled(
            " ",
            Style::default().fg(Color::Black).bg(ACCENT),
        ));
        spans.push(Span::styled(
            "  type task or command... (up/down=history)",
            Style::default().fg(DIM),
        ));
    } else if app.input.is_empty() {
        spans.push(Span::styled(
            "  press i to start typing...",
            Style::default().fg(DIM),
        ));
    } else {
        // Text before cursor
        if app.cursor_position > 0 {
            spans.push(Span::styled(
                &app.input[..app.cursor_position],
                Style::default().fg(TEXT),
            ));
        }

        // Cursor character
        if app.input_mode == InputMode::Insert {
            if app.cursor_position < app.input.len() {
                spans.push(Span::styled(
                    &app.input[app.cursor_position..app.cursor_position + 1],
                    Style::default().fg(Color::Black).bg(ACCENT),
                ));
                if app.cursor_position + 1 < app.input.len() {
                    spans.push(Span::styled(
                        &app.input[app.cursor_position + 1..],
                        Style::default().fg(TEXT),
                    ));
                }
            } else {
                spans.push(Span::styled(
                    " ",
                    Style::default().fg(Color::Black).bg(ACCENT),
                ));
            }
        } else {
            spans.push(Span::styled(
                &app.input[app.cursor_position..],
                Style::default().fg(DIM),
            ));
        }
    }

    let paragraph = Paragraph::new(Line::from(spans))
        .style(Style::default().bg(bg));
    f.render_widget(paragraph, inner);
}
