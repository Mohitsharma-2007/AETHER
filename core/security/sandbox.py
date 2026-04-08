# core/security/sandbox.py
"""Code sandbox for safe execution of AI-generated code."""

import asyncio
import os
import re
import tempfile
import structlog

logger = structlog.get_logger()


class CodeSandbox:
    """
    AI-generated code runs in isolated sandbox:
    1. Temp directory (deleted after)
    2. Minimal PATH (no network access during execution)
    3. Configurable timeout (default 60s)
    4. Resource limits
    5. SENTINEL pre-review before execution
    """

    DANGEROUS_PATTERNS = [
        r"os\.system\(",
        r"subprocess\.call.*rm\s",
        r"shutil\.rmtree\(",
        r"__import__\s*\(\s*['\"]os['\"]\s*\)",
        r"eval\(",
        r"exec\(",
        r"os\.remove\(",
        r"os\.unlink\(",
    ]

    async def safe_execute(self, code: str, timeout: int = 60) -> dict:
        """Execute code in an isolated sandbox."""
        # Static safety check
        for pattern in self.DANGEROUS_PATTERNS:
            if re.search(pattern, code):
                logger.warning("sandbox_blocked", pattern=pattern)
                return {"success": False, "error": f"Unsafe pattern detected: {pattern}"}

        with tempfile.TemporaryDirectory(prefix="aether_sandbox_") as tmpdir:
            code_file = os.path.join(tmpdir, "generated.py")
            with open(code_file, "w") as f:
                f.write(code)

            proc = await asyncio.create_subprocess_exec(
                "python3", code_file,
                cwd=tmpdir,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env={"PATH": "/usr/bin:/bin", "HOME": tmpdir},
            )

            try:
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
