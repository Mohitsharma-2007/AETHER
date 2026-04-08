// AETHER Settings — loads from ~/.config/aether/config.toml

use serde::Deserialize;
use std::path::PathBuf;

#[derive(Debug, Deserialize, Clone)]
#[allow(dead_code)]
pub struct AetherConfig {
    pub core: CoreConfig,
    pub llm: LlmConfig,
    pub robot: RobotConfig,
    pub simulators: SimConfig,
    pub hardware: HardwareConfig,
    pub memory: MemoryConfig,
}

#[derive(Debug, Deserialize, Clone)]
#[allow(dead_code)]
pub struct CoreConfig {
    pub host: String,
    pub grpc_port: u16,
}

#[derive(Debug, Deserialize, Clone)]
#[allow(dead_code)]
pub struct LlmConfig {
    pub provider: String,
    pub default_model_type: String,
    pub max_retries: u32,
    pub timeout_seconds: u64,
}

#[derive(Debug, Deserialize, Clone)]
#[allow(dead_code)]
pub struct RobotConfig {
    pub r#type: String,
    pub ros_version: String,
    pub default_simulator: String,
}

#[derive(Debug, Deserialize, Clone)]
#[allow(dead_code)]
pub struct SimConfig {
    pub coppeliasim_host: String,
    pub coppeliasim_port: u16,
    pub gazebo_world: String,
}

#[derive(Debug, Deserialize, Clone)]
#[allow(dead_code)]
pub struct HardwareConfig {
    pub default_port: String,
    pub default_baud: u32,
    pub dry_run: bool,
}

#[derive(Debug, Deserialize, Clone)]
#[allow(dead_code)]
pub struct MemoryConfig {
    pub persist_dir: String,
    pub embedding_model: String,
}

#[allow(dead_code)]
impl AetherConfig {
    pub fn load() -> anyhow::Result<Self> {
        let config_path = Self::config_path();
        if config_path.exists() {
            let content = std::fs::read_to_string(&config_path)?;
            let config: AetherConfig = toml::from_str(&content)?;
            Ok(config)
        } else {
            Ok(Self::default())
        }
    }

    fn config_path() -> PathBuf {
        dirs_path().join("config.toml")
    }
}

#[allow(dead_code)]
fn dirs_path() -> PathBuf {
    let home = std::env::var("HOME")
        .or_else(|_| std::env::var("USERPROFILE"))
        .unwrap_or_else(|_| ".".to_string());
    PathBuf::from(home).join(".config").join("aether")
}

impl Default for AetherConfig {
    fn default() -> Self {
        Self {
            core: CoreConfig {
                host: "localhost".into(),
                grpc_port: 50051,
            },
            llm: LlmConfig {
                provider: "openrouter".into(),
                default_model_type: "fast".into(),
                max_retries: 3,
                timeout_seconds: 30,
            },
            robot: RobotConfig {
                r#type: "turtlebot3_waffle".into(),
                ros_version: "humble".into(),
                default_simulator: "coppeliasim".into(),
            },
            simulators: SimConfig {
                coppeliasim_host: "localhost".into(),
                coppeliasim_port: 23000,
                gazebo_world: "turtlebot3_world".into(),
            },
            hardware: HardwareConfig {
                default_port: "/dev/ttyUSB0".into(),
                default_baud: 115200,
                dry_run: false,
            },
            memory: MemoryConfig {
                persist_dir: "~/.aether/memory".into(),
                embedding_model: "all-MiniLM-L6-v2".into(),
            },
        }
    }
}

/// CLI argument parsing
#[allow(dead_code)]
pub struct CliArgs;

#[allow(dead_code)]
impl CliArgs {
    pub fn parse_args() -> clap::ArgMatches {
        clap::Command::new("aether")
            .version("1.0.0")
            .about("AI Embedded Terminal for Hardware Engineering & Robotics")
            .subcommand(clap::Command::new("launch").about("Start full AETHER system"))
            .subcommand(
                clap::Command::new("sim")
                    .about("Launch specific simulator")
                    .arg(clap::Arg::new("engine").required(true)),
            )
            .subcommand(
                clap::Command::new("flash")
                    .about("Flash firmware to hardware")
                    .arg(clap::Arg::new("platform").required(true))
                    .arg(clap::Arg::new("port").required(true)),
            )
            .subcommand(clap::Command::new("status").about("Show agent + hardware status"))
            .subcommand(clap::Command::new("history").about("Show past task executions"))
            .subcommand(clap::Command::new("config").about("Open config editor"))
            .subcommand(clap::Command::new("doctor").about("Check all dependencies"))
            .get_matches()
    }
}
