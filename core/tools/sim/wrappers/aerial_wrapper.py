"""Aerial wrapper — drone flight operations over sim adapters."""

from core.tools.sim.wrappers.base_wrapper import BaseSimWrapper


class AerialWrapper(BaseSimWrapper):
    """Task wrapper for aerial robot (drone) operations."""

    def __init__(self, adapter=None):
        super().__init__(adapter)
        self.airborne = False
        self.altitude = 0.0

    async def get_state(self) -> dict:
        if self.adapter and hasattr(self.adapter, "get_sensor"):
            position = await self.adapter.get_sensor("position")
            imu = await self.adapter.get_sensor("imu")
            battery = await self.adapter.get_sensor("battery")
            return {
                "position": position,
                "imu": imu,
                "battery": battery,
                "airborne": self.airborne,
                "altitude": self.altitude,
            }
        return {"position": [0, 0, self.altitude], "airborne": self.airborne}

    async def execute_action(self, action: str, params: dict) -> dict:
        actions = {
            "takeoff": self.takeoff,
            "land": self.land,
            "hover": self.hover,
            "fly_to": self.fly_to,
        }
        handler = actions.get(action)
        if handler:
            return await handler(**params)
        return {"error": f"Unknown aerial action: {action}"}

    async def takeoff(self, altitude: float = 1.5) -> dict:
        """Take off to specified altitude."""
        self.airborne = True
        self.altitude = altitude
        return {"status": "airborne", "altitude": altitude}

    async def land(self) -> dict:
        """Land the drone."""
        self.airborne = False
        self.altitude = 0.0
        return {"status": "landed"}

    async def hover(self, duration_seconds: float = 5.0) -> dict:
        """Hover in place for a duration."""
        return {"status": "hovering", "duration": duration_seconds, "altitude": self.altitude}

    async def fly_to(self, x: float = 0, y: float = 0, z: float = 1.5) -> dict:
        """Fly to coordinates (x, y, z)."""
        if not self.airborne:
            await self.takeoff(z)
        self.altitude = z
        return {"status": "flying_to", "target": [x, y, z]}
