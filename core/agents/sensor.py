# core/agents/sensor.py
"""SENSOR — Background agent for sensor data fusion and interpretation."""

import json
import structlog
from core.llm.openrouter_client import OpenRouterClient

logger = structlog.get_logger()

SENSOR_SYSTEM = """\
You are SENSOR, a background sensor fusion agent for AETHER.

You monitor robot sensor data streams and detect:
1. Anomalies (sudden spikes, dropouts, drift)
2. Environmental features (walls, obstacles, open spaces)
3. Hazards (low battery, overheating, collision risk)

When called, analyse the sensor snapshot and respond with JSON:
{
  "status": "nominal|warning|critical",
  "anomalies": [{"sensor": "...", "type": "...", "severity": "low|medium|high"}],
  "environment": {"description": "...", "features": []},
  "recommendations": ["..."]
}
"""


class SensorAgent:
    """Background sensor fusion and monitoring agent."""

    def __init__(self, llm: OpenRouterClient):
        self.llm = llm

    async def analyse_snapshot(self, sensor_data: dict) -> dict:
        """Analyse a snapshot of all sensor readings."""
        logger.info("sensor_analysing")
        messages = [
            {"role": "system", "content": SENSOR_SYSTEM},
            {"role": "user", "content": f"Sensor snapshot:\n{json.dumps(sensor_data, indent=2)}"},
        ]
        response = await self.llm.complete("sensor", messages, temperature=0.1)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"status": "nominal", "anomalies": [], "recommendations": []}
