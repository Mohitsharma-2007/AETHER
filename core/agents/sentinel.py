# core/agents/sentinel.py
"""SENTINEL — Critic Agent. Validates execution, classifies errors, triggers self-correction."""

import json
import structlog
from core.llm.openrouter_client import OpenRouterClient

logger = structlog.get_logger()

SENTINEL_REVIEW_PROMPT = """\
You are SENTINEL, critic agent for AETHER robotics OS.

Analyze this execution result and determine next action.

EXECUTION INFO:
Task: {task_description}
Command: {command_run}
Exit Code: {exit_code}
Stdout: {stdout}
Stderr: {stderr}

CLASSIFY error type:
- compile_error: syntax/import issue
- runtime_error: exception during execution
- ros_error: ROS2 topic/service/action failure
- hardware_timeout: device not responding
- logic_error: code ran but produced wrong behavior
- success: everything worked

Respond with JSON ONLY:
{{
  "status": "success|error",
  "error_type": "...",
  "root_cause": "one sentence explanation",
  "fix_instructions": "specific instructions for HERALD to fix",
  "confidence": 0.0-1.0,
  "should_retry": true/false,
  "user_message": "human-readable summary"
}}
"""

SENTINEL_FIRMWARE_REVIEW = """\
Review this embedded firmware for safety issues.

Check for:
1. Missing motor stop conditions (watchdog, timeout)
2. PWM values exceeding hardware limits
3. Unprotected interrupts
4. Stack overflow risks (large arrays, deep recursion)
5. Missing input validation on serial commands
6. Pin conflicts
7. Missing pull-up/pull-down configuration

Code to review:
{code}

Return JSON:
{{
  "safe": true/false,
  "risk_level": "low|medium|high|critical",
  "issues": [{{"line": N, "description": "...", "fix": "..."}}],
  "approved": true/false
}}
"""


class SentinelAgent:
    """Validation and self-correction agent."""

    # Error taxonomy
    ERROR_TYPES = [
        "compile_error",
        "runtime_error",
        "ros_error",
        "hardware_timeout",
        "logic_error",
        "simulation_crash",
    ]

    def __init__(self, llm: OpenRouterClient):
        self.llm = llm

    async def review_execution(
        self,
        task_description: str,
        command_run: str,
        exit_code: int,
        stdout: str,
        stderr: str,
    ) -> dict:
        """Analyze execution result and produce a verdict."""
        logger.info("sentinel_reviewing", task=task_description[:50])

        prompt = SENTINEL_REVIEW_PROMPT.format(
            task_description=task_description,
            command_run=command_run,
            exit_code=exit_code,
            stdout=stdout[:2000],
            stderr=stderr[:2000],
        )

        messages = [
            {"role": "system", "content": "You are SENTINEL. Respond with JSON only."},
            {"role": "user", "content": prompt},
        ]

        response = await self.llm.complete("sentinel", messages, temperature=0.0)
        try:
            verdict = json.loads(response)
        except json.JSONDecodeError:
            verdict = {
                "status": "error",
                "error_type": "unknown",
                "root_cause": "SENTINEL could not parse execution output",
                "fix_instructions": "Manual review required",
                "confidence": 0.3,
                "should_retry": False,
                "user_message": "Execution analysis failed — manual review needed.",
            }

        logger.info("sentinel_verdict", status=verdict.get("status"), error_type=verdict.get("error_type"))
        return verdict

    async def review_firmware(self, code: str) -> dict:
        """Safety review of generated firmware before flashing."""
        logger.info("sentinel_firmware_review")

        prompt = SENTINEL_FIRMWARE_REVIEW.format(code=code[:4000])
        messages = [
            {"role": "system", "content": "You are SENTINEL firmware safety reviewer. Respond with JSON only."},
            {"role": "user", "content": prompt},
        ]

        response = await self.llm.complete("sentinel", messages, temperature=0.0)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"safe": False, "risk_level": "high", "issues": [], "approved": False}

    async def should_escalate(self, retry_count: int, max_retries: int = 5) -> bool:
        """Determine if the error should be escalated to the user."""
        return retry_count >= max_retries
