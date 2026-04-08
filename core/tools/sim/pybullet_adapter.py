# core/tools/sim/pybullet_adapter.py
"""PyBullet adapter — fastest for RL training loops."""

import asyncio
import numpy as np
from .base import SimulatorAdapter, SensorData


class PyBulletAdapter(SimulatorAdapter):
    """PyBullet physics simulator — direct Python API."""

    def __init__(self, gui: bool = True):
        self.gui = gui
        self.physics_client = None
        self.robot_id = None

    async def connect(self):
        import pybullet as p
        import pybullet_data
        mode = p.GUI if self.gui else p.DIRECT
        self.physics_client = p.connect(mode)
        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(0, 0, -9.81)
        p.loadURDF("plane.urdf")

    async def load_scene(self, scene: str):
        import pybullet as p
        self.robot_id = p.loadURDF(scene, basePosition=[0, 0, 0.1], useFixedBase=False)

    async def step(self, dt: float = 1 / 240):
        import pybullet as p
        p.stepSimulation()
        await asyncio.sleep(dt)

    async def get_sensor(self, name: str) -> SensorData:
        import pybullet as p
        if self.robot_id is not None:
            states = p.getJointStates(self.robot_id, range(p.getNumJoints(self.robot_id)))
            return SensorData(values=[s[0] for s in states])
        return SensorData()

    async def set_actuator(self, name: str, value: float):
        pass  # Implemented per-joint in specific robot configs

    async def reset(self):
        import pybullet as p
        p.resetSimulation()

    async def get_camera_frame(self, name: str) -> np.ndarray:
        return np.zeros((480, 640, 3), dtype=np.uint8)

    async def disconnect(self):
        import pybullet as p
        p.disconnect()
