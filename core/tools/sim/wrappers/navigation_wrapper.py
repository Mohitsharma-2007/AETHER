"""Navigation wrapper — path planning and obstacle avoidance over sim adapters."""

from core.tools.sim.wrappers.base_wrapper import BaseSimWrapper


class NavigationWrapper(BaseSimWrapper):
    """Task wrapper for mobile robot navigation."""

    async def get_state(self) -> dict:
        if self.adapter and hasattr(self.adapter, "get_sensor"):
            position = await self.adapter.get_sensor("position")
            orientation = await self.adapter.get_sensor("orientation")
            return {"position": position, "orientation": orientation}
        return {"position": [0, 0, 0], "orientation": [0, 0, 0]}

    async def execute_action(self, action: str, params: dict) -> dict:
        actions = {
            "goto": self.goto,
            "follow_path": self.follow_path,
            "avoid_obstacle": self.avoid_obstacle,
        }
        handler = actions.get(action)
        if handler:
            return await handler(**params)
        return {"error": f"Unknown navigation action: {action}"}

    async def goto(self, x: float, y: float, theta: float = 0.0) -> dict:
        """Navigate to (x, y) with optional heading."""
        if self.adapter and hasattr(self.adapter, "set_target"):
            await self.adapter.set_target([x, y, theta])
            return {"status": "navigating", "target": [x, y, theta]}
        return {"status": "simulated", "target": [x, y, theta]}

    async def follow_path(self, waypoints: list[list[float]]) -> dict:
        """Follow a sequence of waypoints."""
        results = []
        for wp in waypoints:
            result = await self.goto(wp[0], wp[1], wp[2] if len(wp) > 2 else 0.0)
            results.append(result)
        return {"status": "path_complete", "waypoints_visited": len(results)}

    async def avoid_obstacle(self, direction: str = "left") -> dict:
        """Execute obstacle avoidance maneuver."""
        return {"status": "avoidance_executed", "direction": direction}
