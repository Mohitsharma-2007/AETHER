# core/tools/sim/base.py
"""Abstract base class for all simulation adapters."""

from abc import ABC, abstractmethod
import numpy as np


class SensorData:
    """Structured sensor reading."""
    def __init__(self, distances=None, values=None, raw=None):
        self.distances = distances or []
        self.values = values or []
        self.raw = raw


class SimulatorAdapter(ABC):
    """All simulators expose this unified interface."""

    @abstractmethod
    async def connect(self) -> None: ...

    @abstractmethod
    async def load_scene(self, scene: str) -> None: ...

    @abstractmethod
    async def step(self, dt: float) -> None: ...

    @abstractmethod
    async def get_sensor(self, name: str) -> SensorData: ...

    @abstractmethod
    async def set_actuator(self, name: str, value: float) -> None: ...

    @abstractmethod
    async def reset(self) -> None: ...

    @abstractmethod
    async def get_camera_frame(self, name: str) -> np.ndarray: ...

    @abstractmethod
    async def disconnect(self) -> None: ...
