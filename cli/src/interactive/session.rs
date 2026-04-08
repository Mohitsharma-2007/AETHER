// Session History — persistent command history with file backing

use std::fs;
use std::path::PathBuf;

/// Persistent session history stored at ~/.config/aether/history
pub struct SessionHistory {
    entries: Vec<String>,
    cursor: Option<usize>,
    file_path: PathBuf,
    max_entries: usize,
}

#[allow(dead_code)]
impl SessionHistory {
    pub fn new() -> Self {
        let home = std::env::var("HOME")
            .or_else(|_| std::env::var("USERPROFILE"))
            .unwrap_or_else(|_| ".".to_string());
        let file_path = PathBuf::from(home)
            .join(".config")
            .join("aether")
            .join("history");

        let mut history = Self {
            entries: Vec::new(),
            cursor: None,
            file_path,
            max_entries: 1000,
        };
        history.load_from_file();
        history
    }

    fn load_from_file(&mut self) {
        if let Ok(content) = fs::read_to_string(&self.file_path) {
            self.entries = content
                .lines()
                .filter(|l| !l.is_empty())
                .map(String::from)
                .collect();
            // Trim to max
            if self.entries.len() > self.max_entries {
                let start = self.entries.len() - self.max_entries;
                self.entries = self.entries[start..].to_vec();
            }
        }
    }

    pub fn save_to_file(&self) {
        if let Some(parent) = self.file_path.parent() {
            let _ = fs::create_dir_all(parent);
        }
        let content = self.entries.join("\n");
        let _ = fs::write(&self.file_path, content);
    }

    pub fn add(&mut self, entry: String) {
        // Don't add duplicates of the last entry
        if self.entries.last().map(|s| s.as_str()) == Some(entry.as_str()) {
            return;
        }
        self.entries.push(entry);
        if self.entries.len() > self.max_entries {
            self.entries.remove(0);
        }
        self.cursor = None;
        self.save_to_file();
    }

    pub fn navigate_up(&mut self) -> Option<&str> {
        if self.entries.is_empty() {
            return None;
        }
        let idx = match self.cursor {
            Some(0) => 0,
            Some(i) => i - 1,
            None => self.entries.len() - 1,
        };
        self.cursor = Some(idx);
        Some(&self.entries[idx])
    }

    pub fn navigate_down(&mut self) -> Option<&str> {
        match self.cursor {
            Some(idx) if idx + 1 < self.entries.len() => {
                self.cursor = Some(idx + 1);
                Some(&self.entries[idx + 1])
            }
            _ => {
                self.cursor = None;
                None
            }
        }
    }

    pub fn reset_cursor(&mut self) {
        self.cursor = None;
    }

    pub fn entries(&self) -> &[String] {
        &self.entries
    }

    pub fn len(&self) -> usize {
        self.entries.len()
    }

    pub fn is_empty(&self) -> bool {
        self.entries.is_empty()
    }
}
