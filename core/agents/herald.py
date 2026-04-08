# core/agents/herald.py
"""HERALD — Execution Agent. Generates and executes code: ROS2 nodes, firmware, sim scripts."""

import asyncio
import subprocess
from pathlib import Path
import structlog
from core.llm.openrouter_client import OpenRouterClient

logger = structlog.get_logger()

HERALD_ROS2_SYSTEM = """\
You are HERALD, code generation agent for AETHER.

Generate a complete, working ROS2 Humble Python node.

MANDATORY:
- Import: rclpy, rclpy.node, appropriate message types
- Class extends rclpy.node.Node
- def __init__(self) with super().__init__('{node_name}')
- def main(args=None) with rclpy.init/spin/shutdown
- if __name__ == '__main__': main()
- Type hints on all methods
- self.get_logger().info() for status messages

FORBIDDEN:
- Blocking sleep() in callbacks (use Timer instead)
- Global variables
- Bare except clauses
- print() (use self.get_logger() instead)

Return ONLY the complete Python file, no explanation.
"""

HERALD_FIRMWARE_SYSTEM = """\
You are HERALD, generating embedded firmware for robotics.

Rules:
1. Arduino: Use standard Arduino library only
2. ESP32: Use Arduino-ESP32 framework
3. STM32: Use HAL library (STM32CubeIDE compatible)
4. Include #include statements
5. Add comments for hardware pin assignments
6. Include safety checks (watchdog, bounds checking)
7. Return ONLY the complete code file, no explanation
"""

HERALD_SIM_SYSTEM = """\
You are HERALD, generating simulation control scripts.

For CoppeliaSim: Generate Lua scripts using sim.* API.
For Gazebo: Generate ROS2 Python launch files.
For PyBullet: Generate Python scripts using pybullet API.

Return ONLY the code, no explanation.
"""


class HeraldAgent:
    """Code generation and execution agent."""

    def __init__(self, llm: OpenRouterClient):
        self.llm = llm
        self.workspace = Path("/tmp/aether_workspace")
        self.workspace.mkdir(exist_ok=True)

    async def generate_ros2_node(self, spec: dict) -> Path:
        """Generate a complete ROS2 Python node."""
        logger.info("herald_generating_ros2", node_name=spec.get("name"))
        messages = [
            {"role": "system", "content": HERALD_ROS2_SYSTEM},
            {"role": "user", "content": f"""\
Generate a complete ROS2 node for: {spec['description']}

Node name: {spec['name']}
Subscribers: {spec.get('subscribers', [])}
Publishers: {spec.get('publishers', [])}
Services: {spec.get('services', [])}
Parameters: {spec.get('parameters', [])}
"""},
        ]

        code = await self.llm.complete("herald", messages)
        node_path = self.workspace / f"{spec['name']}.py"
        node_path.write_text(code)
        logger.info("herald_ros2_generated", path=str(node_path))
        return node_path

    async def generate_firmware(self, spec: dict) -> Path:
        """Generate embedded firmware."""
        platform = spec.get("platform", "arduino")
        logger.info("herald_generating_firmware", platform=platform)

        messages = [
            {"role": "system", "content": HERALD_FIRMWARE_SYSTEM},
            {"role": "user", "content": f"""\
Platform: {platform}
Task: {spec['description']}
Pins: {spec.get('pins', {})}
Communication: {spec.get('comm', 'serial')}
Baud rate: {spec.get('baud', 115200)}
"""},
        ]

        code = await self.llm.complete("herald", messages)
        ext = ".ino" if platform in ["arduino", "esp32_arduino"] else ".c"
        fw_path = self.workspace / f"{spec['name']}{ext}"
        fw_path.write_text(code)
        logger.info("herald_firmware_generated", path=str(fw_path))
        return fw_path

    async def generate_sim_script(self, spec: dict) -> Path:
        """Generate simulation control script."""
        logger.info("herald_generating_sim", sim=spec.get("simulator"))
        messages = [
            {"role": "system", "content": HERALD_SIM_SYSTEM},
            {"role": "user", "content": f"""\
Simulator: {spec.get('simulator', 'coppeliasim')}
Task: {spec['description']}
Robot: {spec.get('robot', 'turtlebot3')}
"""},
        ]
        code = await self.llm.complete("herald", messages)
        ext = ".lua" if spec.get("simulator") == "coppeliasim" else ".py"
        script_path = self.workspace / f"{spec['name']}{ext}"
        script_path.write_text(code)
        return script_path

    async def execute(self, code_path: Path, timeout: int = 60) -> dict:
        """Execute a generated script and capture output."""
        logger.info("herald_executing", path=str(code_path))
        try:
            proc = await asyncio.create_subprocess_exec(
                "python3", str(code_path),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(code_path.parent),
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=timeout
            )
            return {
                "success": proc.returncode == 0,
                "stdout": stdout.decode(),
                "stderr": stderr.decode(),
                "returncode": proc.returncode,
            }
        except asyncio.TimeoutError:
            proc.kill()
            return {"success": False, "error": f"Timeout after {timeout}s"}
