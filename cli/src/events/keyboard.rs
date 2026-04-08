// Keyboard event handler — key bindings for AETHER CLI

use crossterm::event::KeyCode;

/// Key bindings reference
///
/// Ctrl+Q / Ctrl+C — Quit
/// Tab              — Switch active panel
/// Esc              — Clear input / Cancel current operation  
/// Enter            — Submit command
/// ↑ / ↓            — Scroll logs / task tree
/// F1               — Help
#[allow(dead_code)]
pub fn describe_key(key: KeyCode) -> &'static str {
    match key {
        KeyCode::Tab => "Switch panel",
        KeyCode::Esc => "Clear / Cancel",
        KeyCode::Enter => "Submit",
        KeyCode::F(1) => "Help",
        _ => "",
    }
}
