# core/tools/hw/safety_guard.py
"""Firmware safety guard — pattern matching + LLM review."""

import re
import structlog

logger = structlog.get_logger()

UNSAFE_PATTERNS = [
    (r"while\s*\(\s*1\s*\)\s*\{(?!.*break)", "Infinite loop without break condition"),
    (r"delay\s*\(\s*0\s*\)",                  "Busy-wait with delay(0)"),
    (r"analogWrite\s*\(.+,\s*255\s*\)",        "Max PWM without ramp-up"),
]

SENTINEL_FIRMWARE_REVIEW_PROMPT = """\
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


def static_safety_check(code: str) -> list[dict]:
    """Quick static pattern check for known unsafe patterns."""
    issues = []
    for pattern, description in UNSAFE_PATTERNS:
        matches = list(re.finditer(pattern, code))
        for m in matches:
            line_num = code[:m.start()].count("\n") + 1
            issues.append({"line": line_num, "description": description, "pattern": pattern})
    return issues
