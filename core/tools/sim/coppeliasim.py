# core/tools/sim/coppeliasim.py
"""CoppeliaSim adapter — ZMQ Remote API."""

import asyncio
import numpy as np
from .base import SimulatorAdapter, SensorData


class CoppeliaSimAdapter(SimulatorAdapter):
    """AI-driven CoppeliaSim control via ZMQ Remote API (v4.4+)."""

    def __init__(self, host: str = "localhost", port: int = 23000):
        self.host = host
        self.port = port
        self.client = None
        self.sim = None

    async def connect(self):
        from coppeliasim_zmqremoteapi_client import RemoteAPIClient
        loop = asyncio.get_event_loop()
        self.client = await loop.run_in_executor(
            None, lambda: RemoteAPIClient(self.host, self.port)
        )
        self.sim = self.client.require("sim")
        self.sim.startSimulation()

    async def load_scene(self, scene: str):
        self.sim.loadScene(scene)

    async def step(self, dt: float = 0.05):
        self.sim.step()

    async def get_sensor(self, name: str) -> SensorData:
        handle = self.sim.getObject(name)
        result = self.sim.readProximitySensor(handle)
        return SensorData(
            distances=[result[1]] if result[0] else [],
            values=[result[0]],
            raw=result,
        )

    async def set_actuator(self, name: str, value: float):
        handle = self.sim.getObject(name)
        self.sim.setJointTargetVelocity(handle, value)

    async def reset(self):
        self.sim.stopSimulation()
        await asyncio.sleep(0.5)
        self.sim.startSimulation()

    async def get_camera_frame(self, name: str) -> np.ndarray:
        handle = self.sim.getObject(name)
        img, res = self.sim.getVisionSensorImg(handle)
        return np.frombuffer(img, dtype=np.uint8).reshape(res[1], res[0], 3)

    async def disconnect(self):
        if self.sim:
            self.sim.stopSimulation()
