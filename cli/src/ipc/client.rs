// gRPC client to Python AETHER Core backend

use tonic::transport::Channel;
use tokio_stream::StreamExt;

// The generated proto module will be included at compile time
pub mod proto {
    tonic::include_proto!("aether");
}

use proto::aether_core_client::AetherCoreClient;
use proto::{TaskRequest, Empty, SensorRequest, CancelRequest};

/// AETHER gRPC client wrapper
#[allow(dead_code)]
pub struct AetherClient {
    inner: AetherCoreClient<Channel>,
}

/// Parsed backend event for the TUI
#[derive(Debug, Clone)]
#[allow(dead_code)]
pub struct GrpcEvent {
    pub task_id: String,
    pub agent: String,
    pub event_type: String,
    pub payload: String,
    pub log_level: String,
}

/// Agent status from the backend
#[derive(Debug, Clone)]
#[allow(dead_code)]
pub struct RemoteAgentStatus {
    pub name: String,
    pub state: String,
    pub current_task: String,
}

#[allow(dead_code)]
impl AetherClient {
    pub async fn connect(addr: &str) -> Result<Self, tonic::transport::Error> {
        let inner = AetherCoreClient::connect(addr.to_string()).await?;
        Ok(Self { inner })
    }

    /// Submit a task and return collected events.
    pub async fn submit_task(
        &mut self,
        description: String,
    ) -> Result<Vec<GrpcEvent>, tonic::Status> {
        let request = tonic::Request::new(TaskRequest {
            task_id: uuid::Uuid::new_v4().to_string(),
            description,
            robot_type: String::new(),
            simulator: String::new(),
            sensors: vec![],
        });

        let mut stream = self.inner.submit_task(request).await?.into_inner();
        let mut events = Vec::new();

        while let Some(event) = stream.next().await {
            match event {
                Ok(task_event) => {
                    events.push(GrpcEvent {
                        task_id: task_event.task_id,
                        agent: task_event.agent,
                        event_type: task_event.event_type,
                        payload: task_event.payload,
                        log_level: task_event.log_level,
                    });
                }
                Err(e) => {
                    events.push(GrpcEvent {
                        task_id: String::new(),
                        agent: "SYSTEM".into(),
                        event_type: "error".into(),
                        payload: format!("Stream error: {}", e),
                        log_level: "error".into(),
                    });
                    break;
                }
            }
        }

        Ok(events)
    }

    /// Get status of all agents from the backend
    pub async fn get_agent_status(&mut self) -> Result<Vec<RemoteAgentStatus>, tonic::Status> {
        let request = tonic::Request::new(Empty {});
        let response: proto::AgentStatusResponse =
            self.inner.get_agent_status(request).await?.into_inner();

        Ok(response
            .agents
            .into_iter()
            .map(|a| RemoteAgentStatus {
                name: a.name,
                state: a.status,
                current_task: a.current_task,
            })
            .collect())
    }

    /// Get sensor data from the simulation
    pub async fn get_sensor_data(
        &mut self,
        sensor_name: &str,
    ) -> Result<proto::SensorData, tonic::Status> {
        let request = tonic::Request::new(SensorRequest {
            sensor_name: sensor_name.to_string(),
        });
        let response: proto::SensorData =
            self.inner.get_sensor_data(request).await?.into_inner();
        Ok(response)
    }

    /// Cancel a running task
    pub async fn cancel_task(&mut self, task_id: String) -> Result<bool, tonic::Status> {
        let request = tonic::Request::new(CancelRequest { task_id });
        let response: proto::AckResponse =
            self.inner.cancel_task(request).await?.into_inner();
        Ok(response.success)
    }
}
