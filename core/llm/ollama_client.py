# core/llm/ollama_client.py
"""Local LLM fallback via Ollama — works offline on CPU."""

import httpx
import structlog

logger = structlog.get_logger()


class OllamaFallback:
    """
    Local LLM via Ollama — works on CPU (slower but free, no internet).

    Best local models for robotics:
      ollama pull codellama:7b     # Code generation
      ollama pull llama3.1:8b      # General
      ollama pull phi3:mini        # Tiny, fast (good for Pi 4)
    """

    BASE_URL = "http://localhost:11434/api"

    MODEL_MAP = {
        "oracle":    "llama3.1:8b",
        "herald":    "codellama:7b",
        "sentinel":  "llama3.1:8b",
        "navigator": "llama3.1:8b",
        "sensor":    "phi3:mini",
    }

    def __init__(self, base_url: str | None = None):
        self.base_url = base_url or self.BASE_URL

    async def complete(self, agent: str, messages: list[dict]) -> str:
        model = self.MODEL_MAP.get(agent, "llama3.1:8b")
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(
                f"{self.base_url}/chat",
                json={
                    "model": model,
                    "messages": messages,
                    "stream": False,
                },
            )
            resp.raise_for_status()
            return resp.json()["message"]["content"]

    async def is_available(self) -> bool:
        """Check if Ollama is running locally."""
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                resp = await client.get(f"{self.base_url.replace('/api', '')}")
                return resp.status_code == 200
        except Exception:
            return False
