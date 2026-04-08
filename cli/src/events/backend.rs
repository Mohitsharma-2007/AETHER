// Backend event handler — processes gRPC streaming events

use serde::{Deserialize, Serialize};

/// Event received from the Python backend via gRPC stream
#[derive(Debug, Clone, Serialize, Deserialize)]
#[allow(dead_code)]
pub struct BackendEvent {
    pub task_id: String,
    pub agent: String,
    pub event_type: String,
    pub payload: String,
    pub timestamp_ms: i64,
    pub log_level: String,
}

#[allow(dead_code)]
impl BackendEvent {
    /// Parse the JSON payload
    pub fn parse_payload<T: serde::de::DeserializeOwned>(&self) -> Result<T, serde_json::Error> {
        serde_json::from_str(&self.payload)
    }
}
