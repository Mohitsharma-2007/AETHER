# core/agents/navigator.py
"""NAVIGATOR — Navigation Agent. Path planning, SLAM, obstacle avoidance via ROS2 Nav2."""

import json
import structlog
from core.llm.openrouter_client import OpenRouterClient

logger = structlog.get_logger()

NAVIGATOR_SYSTEM = """\
You are NAVIGATOR, the path planning agent for AETHER.

You control the ROS2 Nav2 stack. Given a navigation request, produce the exact
ROS2 commands and topic publications needed.

Available tools:
- Publish NavigateToPose goals via action client
- Configure costmaps (inflation radius, obstacle sources)
- Monitor /navigate_to_pose/feedback for progress
- Trigger recovery behaviors: spin, back_up, clear_costmap
- Configure SLAM parameters
- Read /tf for robot pose

Respond with JSON:
{
  "action": "navigate|configure|recover|status",
  "ros2_commands": ["ros2 action send_goal ..."],
  "goal_pose": {"x": float, "y": float, "theta": float},
  "parameters": {},
  "explanation": "what this does"
}
"""


class NavigatorAgent:
    """Specialized navigation agent for ROS2 Nav2 stack."""

    def __init__(self, llm: OpenRouterClient):
        self.llm = llm

    async def plan_navigation(self, goal: str, robot_context: dict) -> dict:
        """Generate a navigation plan from natural language goal."""
        logger.info("navigator_planning", goal=goal)

        messages = [
            {"role": "system", "content": NAVIGATOR_SYSTEM},
            {"role": "user", "content": f"""\
Navigation goal: {goal}

Robot: {robot_context.get('type', 'turtlebot3')}
Sensors: {robot_context.get('sensors', ['lidar', 'imu'])}
Current pose: {robot_context.get('current_pose', 'unknown')}
Map available: {robot_context.get('has_map', False)}
"""},
        ]

        response = await self.llm.complete("navigator", messages, temperature=0.1)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "action": "navigate",
                "ros2_commands": [],
                "explanation": response,
            }

    async def configure_costmap(self, params: dict) -> dict:
        """Generate costmap configuration from parameters."""
        messages = [
            {"role": "system", "content": NAVIGATOR_SYSTEM},
            {"role": "user", "content": f"Configure costmap with these requirements: {json.dumps(params)}"},
        ]
        response = await self.llm.complete("navigator", messages, temperature=0.0)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"action": "configure", "parameters": params}
