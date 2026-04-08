"""AETHER test fixtures and configuration."""

import asyncio
import os
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

# Ensure project root is on sys.path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


@pytest.fixture
def mock_llm():
    """Mock LLM client that returns predictable responses."""
    llm = AsyncMock()
    llm.chat = AsyncMock(return_value="Test response from mock LLM")
    llm.complete = AsyncMock(return_value="def hello():\n    print('hello')")
    return llm


@pytest.fixture
def mock_llm_with_plan():
    """Mock LLM that returns a structured plan response."""
    llm = AsyncMock()
    llm.chat = AsyncMock(return_value='{"subtasks": [{"name": "test_task", "type": "ros_node", "description": "A test subtask", "agent": "HERALD"}]}')
    return llm


@pytest.fixture
def test_config():
    """Minimal AETHER configuration for tests."""
    return {
        "core": {"host": "localhost", "grpc_port": 50051},
        "llm": {
            "provider": "openrouter",
            "default_model_type": "fast",
            "max_retries": 1,
            "timeout_seconds": 5,
        },
        "robot": {
            "type": "turtlebot3_waffle",
            "ros_version": "humble",
            "default_simulator": "coppeliasim",
        },
        "simulators": {
            "coppeliasim_host": "localhost",
            "coppeliasim_port": 23000,
            "gazebo_world": "turtlebot3_world",
        },
        "hardware": {
            "default_port": "COM3",
            "default_baud": 115200,
            "dry_run": True,
        },
        "memory": {
            "persist_dir": "/tmp/aether_test_memory",
            "embedding_model": "all-MiniLM-L6-v2",
        },
    }


@pytest.fixture
def robot_context():
    """Standard robot context for task planning."""
    return {
        "robot_type": "turtlebot3_waffle",
        "sensors": ["lidar", "camera", "imu"],
        "actuators": ["left_motor", "right_motor"],
        "ros_distro": "humble",
        "simulator": "coppeliasim",
    }


@pytest.fixture
def tmp_workspace(tmp_path):
    """Create a temporary workspace directory with common structure."""
    ws = tmp_path / "aether_workspace"
    ws.mkdir()
    (ws / "src").mkdir()
    (ws / "build").mkdir()
    (ws / "log").mkdir()
    return ws
