// Prompt Overlay — TUI overlay rendering for interactive prompts
// Renders on top of the main dashboard when a prompt is active

use ratatui::{
    layout::Rect,
    style::{Color, Modifier, Style},
    text::{Line, Span},
    widgets::{Block, Borders, Clear, Paragraph},
    Frame,
};
use crate::interactive::prompt::PromptState;
use crate::ui::dashboard::{ACCENT, TEXT, DIM, GREEN, YELLOW, RED};

const OVERLAY_BG: Color = Color::Rgb(35, 35, 42);
const OVERLAY_BORDER: Color = Color::Rgb(140, 160, 110);

pub fn render(f: &mut Frame, prompt: &PromptState) {
    if !prompt.is_active() {
        return;
    }

    let area = f.size();

    // Center the overlay — 50% width, varies by prompt type
    let overlay_width = (area.width * 50 / 100).max(40).min(area.width - 4);
    let overlay_height = match prompt {
        PromptState::Confirm { .. } => 7,
        PromptState::Pick { options, .. } => (options.len() as u16 + 6).min(area.height - 4),
        PromptState::DangerConfirm { .. } => 9,
        PromptState::TextInput { .. } => 7,
        PromptState::None => return,
    };

    let x = (area.width.saturating_sub(overlay_width)) / 2;
    let y = (area.height.saturating_sub(overlay_height)) / 2;
    let overlay_area = Rect::new(x, y, overlay_width, overlay_height);

    // Clear the overlay area
    f.render_widget(Clear, overlay_area);

    match prompt {
        PromptState::Confirm { title, message, .. } => {
            render_confirm(f, overlay_area, title, message);
        }
        PromptState::Pick {
            title,
            options,
            selected,
            ..
        } => {
            render_pick(f, overlay_area, title, options, *selected);
        }
        PromptState::DangerConfirm {
            title,
            message,
            typed,
            ..
        } => {
            render_danger_confirm(f, overlay_area, title, message, typed);
        }
        PromptState::TextInput {
            title,
            placeholder,
            value,
            cursor,
            ..
        } => {
            render_text_input(f, overlay_area, title, placeholder, value, *cursor);
        }
        PromptState::None => {}
    }
}

fn render_confirm(f: &mut Frame, area: Rect, title: &str, message: &str) {
    let block = Block::default()
        .borders(Borders::ALL)
        .border_style(Style::default().fg(OVERLAY_BORDER))
        .title(Span::styled(
            format!(" {} ", title),
            Style::default().fg(ACCENT).add_modifier(Modifier::BOLD),
        ))
        .style(Style::default().bg(OVERLAY_BG));

    let inner = block.inner(area);
    f.render_widget(block, area);

    let lines = vec![
        Line::from(""),
        Line::from(Span::styled(
            format!("  {}", message),
            Style::default().fg(TEXT),
        )),
        Line::from(""),
        Line::from(vec![
            Span::styled("  [", Style::default().fg(DIM)),
            Span::styled("Y", Style::default().fg(GREEN).add_modifier(Modifier::BOLD)),
            Span::styled("]es  [", Style::default().fg(DIM)),
            Span::styled("N", Style::default().fg(RED).add_modifier(Modifier::BOLD)),
            Span::styled("]o  [", Style::default().fg(DIM)),
            Span::styled("Esc", Style::default().fg(YELLOW)),
            Span::styled("] cancel", Style::default().fg(DIM)),
        ]),
    ];

    f.render_widget(
        Paragraph::new(lines).style(Style::default().bg(OVERLAY_BG)),
        inner,
    );
}

fn render_pick(f: &mut Frame, area: Rect, title: &str, options: &[String], selected: usize) {
    let block = Block::default()
        .borders(Borders::ALL)
        .border_style(Style::default().fg(OVERLAY_BORDER))
        .title(Span::styled(
            format!(" {} ", title),
            Style::default().fg(ACCENT).add_modifier(Modifier::BOLD),
        ))
        .style(Style::default().bg(OVERLAY_BG));

    let inner = block.inner(area);
    f.render_widget(block, area);

    let mut lines = vec![
        Line::from(Span::styled(
            "  Use j/k or arrows, Enter to select, Esc to cancel",
            Style::default().fg(DIM),
        )),
        Line::from(""),
    ];

    for (i, option) in options.iter().enumerate() {
        let is_selected = i == selected;
        let prefix = if is_selected { " > " } else { "   " };
        let color = if is_selected { ACCENT } else { TEXT };
        let modifier = if is_selected { Modifier::BOLD } else { Modifier::empty() };

        lines.push(Line::from(vec![
            Span::styled(
                prefix,
                Style::default().fg(if is_selected { GREEN } else { DIM }),
            ),
            Span::styled(
                format!("{}", option),
                Style::default().fg(color).add_modifier(modifier),
            ),
        ]));
    }

    lines.push(Line::from(""));
    lines.push(Line::from(Span::styled(
        format!("  {}/{}", selected + 1, options.len()),
        Style::default().fg(DIM),
    )));

    f.render_widget(
        Paragraph::new(lines).style(Style::default().bg(OVERLAY_BG)),
        inner,
    );
}

fn render_danger_confirm(
    f: &mut Frame,
    area: Rect,
    title: &str,
    message: &str,
    typed: &str,
) {
    let block = Block::default()
        .borders(Borders::ALL)
        .border_style(Style::default().fg(RED))
        .title(Span::styled(
            format!(" !! {} !! ", title),
            Style::default().fg(RED).add_modifier(Modifier::BOLD),
        ))
        .style(Style::default().bg(OVERLAY_BG));

    let inner = block.inner(area);
    f.render_widget(block, area);

    let target = "confirm";
    let typed_display: Vec<Span> = typed
        .chars()
        .enumerate()
        .map(|(i, c)| {
            let matches = target.chars().nth(i).map_or(false, |tc| tc == c);
            Span::styled(
                c.to_string(),
                Style::default().fg(if matches { GREEN } else { RED }),
            )
        })
        .collect();

    let mut confirm_line = vec![Span::styled("  Type: ", Style::default().fg(DIM))];
    confirm_line.extend(typed_display);
    // Show remaining letters dimly
    if typed.len() < target.len() {
        confirm_line.push(Span::styled(
            &target[typed.len()..],
            Style::default().fg(Color::Rgb(60, 60, 70)),
        ));
    }

    let lines = vec![
        Line::from(""),
        Line::from(Span::styled(
            format!("  {}", message),
            Style::default().fg(YELLOW),
        )),
        Line::from(""),
        Line::from(Span::styled(
            "  Type 'confirm' to proceed, Esc to cancel",
            Style::default().fg(DIM),
        )),
        Line::from(confirm_line),
    ];

    f.render_widget(
        Paragraph::new(lines).style(Style::default().bg(OVERLAY_BG)),
        inner,
    );
}

fn render_text_input(
    f: &mut Frame,
    area: Rect,
    title: &str,
    placeholder: &str,
    value: &str,
    cursor: usize,
) {
    let block = Block::default()
        .borders(Borders::ALL)
        .border_style(Style::default().fg(OVERLAY_BORDER))
        .title(Span::styled(
            format!(" {} ", title),
            Style::default().fg(ACCENT).add_modifier(Modifier::BOLD),
        ))
        .style(Style::default().bg(OVERLAY_BG));

    let inner = block.inner(area);
    f.render_widget(block, area);

    let mut input_spans = vec![Span::styled("  > ", Style::default().fg(ACCENT))];

    if value.is_empty() {
        input_spans.push(Span::styled(
            " ",
            Style::default().fg(Color::Black).bg(ACCENT),
        ));
        input_spans.push(Span::styled(
            format!(" {}", placeholder),
            Style::default().fg(DIM),
        ));
    } else {
        if cursor > 0 {
            input_spans.push(Span::styled(
                &value[..cursor],
                Style::default().fg(TEXT),
            ));
        }
        if cursor < value.len() {
            input_spans.push(Span::styled(
                &value[cursor..cursor + 1],
                Style::default().fg(Color::Black).bg(ACCENT),
            ));
            if cursor + 1 < value.len() {
                input_spans.push(Span::styled(
                    &value[cursor + 1..],
                    Style::default().fg(TEXT),
                ));
            }
        } else {
            input_spans.push(Span::styled(
                " ",
                Style::default().fg(Color::Black).bg(ACCENT),
            ));
        }
    }

    let lines = vec![
        Line::from(""),
        Line::from(Span::styled(
            "  Enter to submit, Esc to cancel",
            Style::default().fg(DIM),
        )),
        Line::from(""),
        Line::from(input_spans),
    ];

    f.render_widget(
        Paragraph::new(lines).style(Style::default().bg(OVERLAY_BG)),
        inner,
    );
}
