"""AETHER Simulation Analyst — screenshot-to-insight via vision LLM.

Captures simulation viewport screenshots, encodes to base64,
sends to a vision-capable LLM, and returns structured analysis.
"""

import base64
import io
import json
from pathlib import Path
from typing import Optional

import structlog

logger = structlog.get_logger()


class SimAnalyst:
    """Analyzes simulation screenshots using vision LLMs."""

    def __init__(self, llm=None):
        self.llm = llm

    def _get_llm(self):
        if self.llm is None:
            from core.llm.openrouter_client import OpenRouterClient
            self.llm = OpenRouterClient()
        return self.llm

    @staticmethod
    def encode_image(image_path: str) -> str:
        """Read an image file and encode to base64."""
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    @staticmethod
    def encode_bytes(image_bytes: bytes) -> str:
        """Encode raw image bytes to base64."""
        return base64.b64encode(image_bytes).decode("utf-8")

    async def analyze_screenshot(self, image_path: str) -> dict:
        """Analyze a simulation screenshot.

        Returns structured analysis with:
        - scene_description: what's visible
        - objects: list of detected objects
        - robot_state: robot position/orientation if visible
        - issues: any problems noticed
        """
        b64 = self.encode_image(image_path)
        return await self._analyze_base64(b64)

    async def describe_scene(self, image_bytes: bytes) -> str:
        """Get a text description of a scene from raw image bytes."""
        b64 = self.encode_bytes(image_bytes)
        result = await self._analyze_base64(b64)
        return result.get("scene_description", "Unable to analyze scene")

    async def detect_objects(self, image_path: str) -> list[dict]:
        """Detect objects in a simulation screenshot.

        Returns list of {name, confidence, approximate_position}.
        """
        b64 = self.encode_image(image_path)
        result = await self._analyze_base64(b64, focus="objects")
        return result.get("objects", [])

    async def _analyze_base64(self, b64_image: str, focus: str = "full") -> dict:
        """Send base64 image to vision LLM for analysis."""
        llm = self._get_llm()

        if focus == "objects":
            prompt = (
                "Analyze this robotics simulation screenshot. "
                "List all visible objects with their approximate positions. "
                "Respond in JSON: {\"objects\": [{\"name\": str, \"position\": str, \"type\": str}]}"
            )
        else:
            prompt = (
                "Analyze this robotics simulation screenshot. Provide:\n"
                "1. scene_description: What is shown\n"
                "2. objects: List of visible objects\n"
                "3. robot_state: Robot position/orientation if visible\n"
                "4. issues: Any problems or noteworthy observations\n"
                "Respond in JSON format."
            )

        try:
            response = await llm.chat(
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/png;base64,{b64_image}"},
                            },
                        ],
                    }
                ],
                model="google/gemini-2.0-flash-exp:free",
            )

            # Try to parse as JSON
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                return {"scene_description": response, "objects": [], "robot_state": None, "issues": []}

        except Exception as e:
            logger.error("sim_analyst_error", error=str(e))
            return {
                "scene_description": f"Analysis failed: {str(e)}",
                "objects": [],
                "robot_state": None,
                "issues": [str(e)],
            }

    async def capture_and_analyze(self) -> dict:
        """Capture a screenshot of the active window and analyze it."""
        try:
            import mss
            with mss.mss() as sct:
                monitor = sct.monitors[1]  # Primary monitor
                screenshot = sct.grab(monitor)
                # Convert to PNG bytes
                png_bytes = mss.tools.to_png(screenshot.rgb, screenshot.size)
                return await self.describe_scene(png_bytes)
        except ImportError:
            return {"error": "mss not installed — pip install mss"}
        except Exception as e:
            return {"error": str(e)}
