# core/tools/oneshot_vision.py
"""oneshot.zip integration — captures sim viewport for AI vision analysis."""

import subprocess
import base64
import httpx
import structlog

logger = structlog.get_logger()


class OneShotVisionTool:
    """
    Integrates oneshot.zip — captures sim viewport,
    feeds to vision LLM for environment analysis.
    """

    async def capture_and_analyze(self, llm, context: str) -> str:
        """
        Triggered when SENTINEL needs visual analysis.
        Fetches screenshot from oneshot local server.
        """
        screenshot_path = await self._fetch_from_oneshot()

        with open(screenshot_path, "rb") as f:
            img_b64 = base64.b64encode(f.read()).decode()

        response = await llm.vision_complete(
            prompt=(
                f"Analyze this robot simulation screenshot. Context: {context}. "
                "Identify: obstacles, robot position, navigation issues."
            ),
            image_b64=img_b64,
        )
        return response

    async def _fetch_from_oneshot(self) -> str:
        """Fetch screenshot from oneshot.zip local server."""
        try:
            async with httpx.AsyncClient() as client:
                r = await client.get("http://localhost:9853/latest")
                # Save the image locally
                with open("/tmp/aether_shot.png", "wb") as f:
                    f.write(r.content)
                return "/tmp/aether_shot.png"
        except Exception as e:
            logger.error("oneshot_fetch_failed", error=str(e))
            return "/tmp/aether_shot.png"
