# core/tools/sim/factory.py
"""Simulation factory — unified interface for all sim engines."""

from enum import Enum


class SimEngine(Enum):
    COPPELIASIM = "coppeliasim"
    GAZEBO = "gazebo"
    WEBOTS = "webots"
    PYBULLET = "pybullet"


def get_simulator(engine: SimEngine, config: dict):
    """Factory — returns the right adapter based on config."""
    if engine == SimEngine.COPPELIASIM:
        from .coppeliasim import CoppeliaSimAdapter
        return CoppeliaSimAdapter(
            host=config.get("host", "localhost"),
            port=config.get("port", 23000),
        )
    elif engine == SimEngine.GAZEBO:
        from .gazebo_adapter import GazeboAdapter
        return GazeboAdapter()
    elif engine == SimEngine.WEBOTS:
        from .webots_adapter import WebotsAdapter
        return WebotsAdapter(time_step=config.get("time_step", 64))
    elif engine == SimEngine.PYBULLET:
        from .pybullet_adapter import PyBulletAdapter
        return PyBulletAdapter(gui=config.get("gui", True))
    else:
        raise ValueError(f"Unknown simulator: {engine}")


class SimAdapterFactory:
    """Alternative factory interface using string engine names."""

    @staticmethod
    def create(engine_name: str, config: dict = None):
        """Create a simulator adapter by engine name string."""
        config = config or {}
        try:
            engine = SimEngine(engine_name.lower())
        except ValueError:
            raise ValueError(f"Unknown simulator: {engine_name}")
        return get_simulator(engine, config)
