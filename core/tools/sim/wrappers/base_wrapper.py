"""Base simulation wrapper — abstract interface for task-specific sim control."""

from abc import ABC, abstractmethod
from typing import Any, Optional


class BaseSimWrapper(ABC):
    """Abstract base for simulation task wrappers.

    Wraps a sim adapter (CoppeliaSim, Gazebo, Webots) and provides
    a task-oriented interface (navigate, pick, fly) instead of
    low-level sensor/actuator commands.
    """

    def __init__(self, adapter=None):
        self.adapter = adapter
        self.connected = False

    async def connect(self, **kwargs) -> bool:
        """Connect to the simulation engine."""
        if self.adapter:
            result = await self.adapter.connect(**kwargs)
            self.connected = bool(result)
            return self.connected
        return False

    @abstractmethod
    async def get_state(self) -> dict:
        """Get the current state of the robot/environment."""
        ...

    @abstractmethod
    async def execute_action(self, action: str, params: dict) -> dict:
        """Execute a named action with parameters."""
        ...

    async def get_vision(self) -> Optional[bytes]:
        """Capture camera frame from simulation."""
        if self.adapter and hasattr(self.adapter, "get_camera_frame"):
            return await self.adapter.get_camera_frame()
        return None

    async def reset(self) -> bool:
        """Reset the simulation to initial state."""
        if self.adapter and hasattr(self.adapter, "reset"):
            return await self.adapter.reset()
        return False

    async def step(self) -> dict:
        """Advance simulation by one step."""
        if self.adapter and hasattr(self.adapter, "step"):
            return await self.adapter.step()
        return {}
