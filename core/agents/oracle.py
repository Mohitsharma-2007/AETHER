# core/agents/oracle.py
"""ORACLE — Planning Agent. Decomposes natural language into structured subtask graphs."""

import json
import uuid
import structlog
from core.llm.openrouter_client import OpenRouterClient

logger = structlog.get_logger()

ORACLE_SYSTEM = """\
You are ORACLE, a robotics task planning agent for the AETHER system.

Given a natural language task description and robot context, decompose the task into
ordered, atomic subtasks. Each subtask must specify:
- What hardware/software is needed
- Dependencies on other subtasks
- Estimated duration
- Risk level (safe/caution/dangerous)

STRICT RULES:
1. Output ONLY valid JSON. No markdown. No explanation.
2. Every subtask must have a "type" from: [ros_node, ros_launch, firmware, simulation, navigation, sensor, utility]
3. Hardware must be from the provided robot context
4. Mark any subtask with risk "dangerous" if it involves: max motor speed without encoder,
   uncontrolled torque, flying without safety checks

Output format:
{
  "task_id": "uuid",
  "goal": "natural language goal",
  "risk_assessment": "low|medium|high",
  "subtasks": [
    {
      "id": int,
      "name": "snake_case_name",
      "description": "human readable",
      "type": "ros_node|ros_launch|firmware|simulation|navigation|sensor|utility",
      "depends_on": [int],
      "estimated_duration": "Xs",
      "hardware_required": ["lidar", "motor", ...],
      "ros_packages": ["nav2", "slam_toolbox", ...],
      "risk": "safe|caution|dangerous",
      "can_simulate": true
    }
  ]
}
"""


class OracleAgent:
    """Task decomposition and planning agent."""

    def __init__(self, llm: OpenRouterClient):
        self.llm = llm

    async def plan(self, task: str, robot_context: dict) -> dict:
        """Decompose a natural language task into a structured plan."""
        logger.info("oracle_planning", task=task)

        messages = [
            {"role": "system", "content": ORACLE_SYSTEM},
            {"role": "user", "content": f"""\
Task: {task}

Robot Context:
- Type: {robot_context.get('type', 'differential_drive')}
- Sensors: {robot_context.get('sensors', [])}
- Actuators: {robot_context.get('actuators', [])}
- Environment: {robot_context.get('environment', 'indoor')}
- Simulation: {robot_context.get('simulator', 'coppeliasim')}
- ROS Version: {robot_context.get('ros_version', 'humble')}
"""},
        ]

        response = await self.llm.complete("oracle", messages, temperature=0.0)

        try:
            plan = json.loads(response)
        except json.JSONDecodeError:
            # Retry with correction prompt
            logger.warning("oracle_json_parse_failed", response_preview=response[:200])
            messages.append({"role": "assistant", "content": response})
            messages.append({
                "role": "user",
                "content": "Your output was not valid JSON. Please output ONLY valid JSON, nothing else.",
            })
            response = await self.llm.complete("oracle", messages, temperature=0.0)
            plan = json.loads(response)

        # Ensure task_id
        if "task_id" not in plan:
            plan["task_id"] = str(uuid.uuid4())

        logger.info("oracle_plan_complete", subtask_count=len(plan.get("subtasks", [])))
        return plan
