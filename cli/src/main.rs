// AETHER CLI — AI Embedded Terminal for Hardware Engineering & Robotics
// Startup splash animation + dark TUI

use ratatui::backend::CrosstermBackend;
use ratatui::Terminal;
use ratatui::layout::{Alignment, Rect};
use ratatui::style::{Color, Modifier, Style};
use ratatui::text::{Line, Span};
use ratatui::widgets::{Block, Clear, Paragraph};
use crossterm::{
    execute,
    terminal::{disable_raw_mode, enable_raw_mode, EnterAlternateScreen, LeaveAlternateScreen, SetTitle},
    style::{SetBackgroundColor, Color as CColor},
};
use std::io;
use std::time::{Duration, Instant};

mod app;
mod ui;
mod ipc;
mod events;
mod config;
mod interactive;

const BG_COLOR: CColor = CColor::Rgb { r: 30, g: 30, b: 35 };

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    // Setup terminal
    enable_raw_mode()?;
    let mut stdout = io::stdout();
    execute!(
        stdout,
        EnterAlternateScreen,
        SetTitle("AETHER - Agent OS for Robotics"),
        SetBackgroundColor(BG_COLOR),
    )?;
    let backend = CrosstermBackend::new(stdout);
    let mut terminal = Terminal::new(backend)?;
    terminal.clear()?;

    // ═══ Startup Splash Animation ═══
    run_splash(&mut terminal).await?;

    // Connect to backend with retry
    let mut ipc_client = None;
    for attempt in 1..=3 {
        match ipc::client::AetherClient::connect("http://[::1]:50051").await {
            Ok(client) => {
                ipc_client = Some(client);
                break;
            }
            Err(_) if attempt < 3 => {
                tokio::time::sleep(Duration::from_millis(300)).await;
            }
            Err(_) => {}
        }
    }

    // Initialize app
    let mut app = app::App::new(ipc_client);

    // Main render loop
    let result = app.run(&mut terminal).await;

    // Restore terminal
    disable_raw_mode()?;
    execute!(terminal.backend_mut(), LeaveAlternateScreen)?;
    terminal.show_cursor()?;
    result
}

async fn run_splash(terminal: &mut Terminal<CrosstermBackend<io::Stdout>>) -> anyhow::Result<()> {
    let bg = Color::Rgb(30, 30, 35);
    let accent = Color::Rgb(140, 160, 110);
    let dim = Color::Rgb(70, 70, 80);

    let banner_lines = vec![
        r"                                                                     ",
        r"       █████╗ ███████╗████████╗██╗  ██╗███████╗██████╗              ",
        r"      ██╔══██╗██╔════╝╚══██╔══╝██║  ██║██╔════╝██╔══██╗             ",
        r"      ███████║█████╗     ██║   ███████║█████╗  ██████╔╝             ",
        r"      ██╔══██║██╔══╝     ██║   ██╔══██║██╔══╝  ██╔══██╗             ",
        r"      ██║  ██║███████╗   ██║   ██║  ██║███████╗██║  ██║             ",
        r"      ╚═╝  ╚═╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝             ",
    ];

    let sub_lines = vec![
        "",
        "AI  Embedded  Terminal  for  Hardware  Engineering  &  Robotics",
        "",
        "v1.0.0",
    ];

    let loading_stages = vec![
        "Initializing kernel...",
        "Loading 10 AI agents...",
        "Connecting LLM models...",
        "Mounting sensor drivers...",
        "Starting agent orchestrator...",
        "Ready.",
    ];

    let start = Instant::now();

    // Phase 1: Banner fade-in (0-1.5s)
    // Phase 2: Subtitle appears (1.5-2.5s)
    // Phase 3: Loading stages (2.5-5s)
    // Phase 4: Wipe transition (5-5.5s)
    loop {
        let elapsed = start.elapsed().as_millis() as u64;
        if elapsed > 5500 { break; }

        // Check for skip (any key)
        if crossterm::event::poll(Duration::from_millis(30))? {
            if let crossterm::event::Event::Key(_) = crossterm::event::read()? {
                break; // Skip animation
            }
        }

        terminal.draw(|f| {
            let area = f.size();
            f.render_widget(Clear, area);
            f.render_widget(Block::default().style(Style::default().bg(bg)), area);

            let center_y = area.height / 2;
            let banner_start_y = center_y.saturating_sub(10);

            // Wipe-out transition at end
            if elapsed > 5000 {
                let progress = ((elapsed - 5000) as f32 / 500.0).min(1.0);
                let wipe_x = (area.width as f32 * progress) as u16;
                let dark_block = Block::default().style(Style::default().bg(bg));
                if wipe_x < area.width {
                    f.render_widget(dark_block, Rect::new(0, 0, wipe_x, area.height));
                }
                return;
            }

            // Banner brightness based on time
            let banner_alpha = if elapsed < 1500 { elapsed as f32 / 1500.0 } else { 1.0 };
            let r = (140.0 * banner_alpha) as u8;
            let g = (160.0 * banner_alpha) as u8;
            let b = (110.0 * banner_alpha) as u8;
            let banner_color = Color::Rgb(r, g, b);

            // Render banner
            let mut lines: Vec<Line> = Vec::new();
            for line in &banner_lines {
                lines.push(Line::from(Span::styled(
                    *line,
                    Style::default().fg(banner_color).add_modifier(Modifier::BOLD),
                )));
            }

            // Subtitle (appears after 1.5s)
            if elapsed > 1500 {
                for line in &sub_lines {
                    lines.push(Line::from(Span::styled(
                        *line,
                        Style::default().fg(if line.contains("v1") { dim } else { accent }),
                    )));
                }
            }

            // Loading stages (appear progressively after 2.5s)
            if elapsed > 2500 {
                lines.push(Line::from(""));
                let stage_time = elapsed - 2500;
                let visible_stages = ((stage_time / 400) as usize).min(loading_stages.len());
                for (i, stage) in loading_stages[..visible_stages].iter().enumerate() {
                    let is_last = i == visible_stages - 1;
                    let prefix = if is_last && *stage != "Ready." { "> " } else if *stage == "Ready." { "* " } else { "  " };
                    let color = if *stage == "Ready." { Color::Rgb(100, 220, 100) } else if is_last { accent } else { dim };
                    lines.push(Line::from(Span::styled(
                        format!("                    {}{}", prefix, stage),
                        Style::default().fg(color),
                    )));
                }
            }

            let p = Paragraph::new(lines)
                .alignment(Alignment::Left)
                .style(Style::default().bg(bg));

            let render_area = Rect::new(0, banner_start_y, area.width, area.height - banner_start_y);
            f.render_widget(p, render_area);
        })?;

        tokio::time::sleep(Duration::from_millis(33)).await; // ~30fps
    }

    terminal.clear()?;
    Ok(())
}
