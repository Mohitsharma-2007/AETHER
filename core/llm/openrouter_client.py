# core/llm/openrouter_client.py
"""OpenRouter API client — compatible with OpenAI SDK, with retry and model cycling."""

from openai import AsyncOpenAI
from typing import AsyncGenerator
import asyncio
import os
import structlog

logger = structlog.get_logger()


class OpenRouterClient:
    """
    OpenRouter API client for AETHER.
    Routes each agent to its optimal free model.
    Retries with backoff and cycles through models on 429.
    """

    BASE_URL = "https://openrouter.ai/api/v1"

    # Working free-tier models (verified April 2026 via /api/v1/models)
    AGENT_MODELS = {
        "oracle":    "nvidia/nemotron-nano-9b-v2:free",
        "herald":    "nvidia/nemotron-nano-9b-v2:free",
        "sentinel":  "nvidia/nemotron-nano-9b-v2:free",
        "navigator": "nvidia/nemotron-nano-9b-v2:free",
        "sensor":    "nvidia/nemotron-nano-9b-v2:free",
        "compiler":  "nvidia/nemotron-nano-9b-v2:free",
        "debugger":  "nvidia/nemotron-nano-9b-v2:free",
        "vision":    "nvidia/nemotron-nano-12b-v2-vl:free",
        "deployer":  "nvidia/nemotron-nano-9b-v2:free",
        "memory":    "nvidia/nemotron-nano-9b-v2:free",
        "reasoning": "nvidia/nemotron-nano-9b-v2:free",
        "codegen":   "nvidia/nemotron-nano-9b-v2:free",
        "analysis":  "nvidia/nemotron-nano-9b-v2:free",
        "fast":      "nvidia/nemotron-nano-9b-v2:free",
    }

    # Fallback chain — try these in order when primary model is rate-limited
    FALLBACK_CHAIN = [
        "nvidia/nemotron-nano-9b-v2:free",
        "nvidia/nemotron-nano-12b-v2-vl:free",
        "meta-llama/llama-3.3-70b-instruct:free",
        "nousresearch/hermes-3-llama-3.1-405b:free",
        "qwen/qwen3-coder:free",
        "meta-llama/llama-3.2-3b-instruct:free",
    ]

    def __init__(self, api_key: str | None = None):
        key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
        if not key:
            logger.warning("openrouter_no_key", msg="OPENROUTER_API_KEY not set")
        self.client = AsyncOpenAI(
            base_url=self.BASE_URL,
            api_key=key,
            default_headers={
                "HTTP-Referer": "https://github.com/Mohit-Singh2003/aether",
                "X-Title": "AETHER Robotics Agent OS",
            },
        )

    async def _try_model(self, model: str, messages: list[dict],
                         temperature: float, max_tokens: int) -> str | None:
        """Try a single model, return content or None on failure."""
        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            content = response.choices[0].message.content
            if content:
                logger.info("llm_ok", model=model, length=len(content))
                return content
        except Exception as e:
            error_str = str(e)
            if "429" in error_str:
                logger.warning("llm_rate_limited", model=model)
            elif "404" in error_str:
                logger.warning("llm_not_found", model=model)
            else:
                logger.error("llm_error", model=model, error=error_str[:100])
        return None

    async def complete(
        self,
        agent: str,
        messages: list[dict],
        temperature: float = 0.1,
        max_tokens: int = 4096,
    ) -> str:
        """Send a chat completion — auto-retries with model cycling on 429/404."""
        primary = self.AGENT_MODELS.get(agent, self.AGENT_MODELS["fast"])
        logger.info("llm_request", agent=agent, model=primary)

        # Try primary model
        result = await self._try_model(primary, messages, temperature, max_tokens)
        if result:
            return result

        # Cycle through fallback chain
        for model in self.FALLBACK_CHAIN:
            if model == primary:
                continue
            logger.info("llm_trying_fallback", model=model)
            await asyncio.sleep(1)  # Brief backoff between retries
            result = await self._try_model(model, messages, temperature, max_tokens)
            if result:
                return result

        # All models failed — return a helpful error message
        return ("I'm currently rate-limited on all free LLM models. "
                "Please wait a moment and try again, or check your API key at "
                "https://openrouter.ai/settings/integrations")

    async def stream(
        self,
        agent: str,
        messages: list[dict],
    ) -> AsyncGenerator[str, None]:
        """Stream a chat completion token-by-token."""
        model = self.AGENT_MODELS.get(agent, self.AGENT_MODELS["fast"])
        stream = await self.client.chat.completions.create(
            model=model,
            messages=messages,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta
            if delta.content:
                yield delta.content
