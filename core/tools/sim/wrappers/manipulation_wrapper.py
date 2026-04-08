"""Manipulation wrapper — pick/place operations over sim adapters."""

from core.tools.sim.wrappers.base_wrapper import BaseSimWrapper


class ManipulationWrapper(BaseSimWrapper):
    """Task wrapper for robotic arm manipulation."""

    async def get_state(self) -> dict:
        if self.adapter and hasattr(self.adapter, "get_sensor"):
            joint_positions = await self.adapter.get_sensor("joint_positions")
            gripper_state = await self.adapter.get_sensor("gripper")
            return {"joints": joint_positions, "gripper": gripper_state}
        return {"joints": [0] * 6, "gripper": "open"}

    async def execute_action(self, action: str, params: dict) -> dict:
        actions = {
            "pick": self.pick,
            "place": self.place,
            "home_arm": self.home_arm,
        }
        handler = actions.get(action)
        if handler:
            return await handler(**params)
        return {"error": f"Unknown manipulation action: {action}"}

    async def pick(self, object_name: str = "", x: float = 0, y: float = 0, z: float = 0) -> dict:
        """Pick up an object at (x, y, z) or by name."""
        # In a real impl: move to pre-grasp -> approach -> close gripper -> lift
        return {"status": "picked", "object": object_name, "position": [x, y, z]}

    async def place(self, x: float = 0, y: float = 0, z: float = 0) -> dict:
        """Place the held object at (x, y, z)."""
        return {"status": "placed", "position": [x, y, z]}

    async def home_arm(self) -> dict:
        """Move the arm to its home/rest position."""
        return {"status": "homed"}
