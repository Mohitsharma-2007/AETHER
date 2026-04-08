"""AETHER Learning System — Exercise Runner.

Executes lesson exercises in a sandboxed environment and validates
output against expected results. Works cross-platform (Windows/Linux).
"""

import asyncio
import os
import platform
import re
import tempfile
import time
from dataclasses import dataclass
from typing import Optional

import structlog

from core.learning.curriculum import Exercise, Lesson, get_lesson

logger = structlog.get_logger()

# Platform-aware Python executable
PYTHON_CMD = "python" if platform.system() == "Windows" else "python3"

# Patterns blocked in learning exercises (subset of sandbox — no eval/exec
# because many lessons legitimately teach those concepts)
BLOCKED_PATTERNS = [
    r"os\.system\(\s*['\"]rm\s",
    r"shutil\.rmtree\(",
    r"subprocess\.call.*rm\s",
    r"os\.remove\(",
    r"os\.unlink\(",
    r"import\s+socket",        # no network in exercises
    r"import\s+http",
    r"from\s+http\s+import",
]


@dataclass
class ExerciseResult:
    """Result of running a learning exercise."""
    success: bool
    stdout: str = ""
    stderr: str = ""
    passed_checks: list[str] = None
    failed_checks: list[str] = None
    hints: list[str] = None
    execution_time_ms: float = 0.0
    error: Optional[str] = None

    def __post_init__(self):
        if self.passed_checks is None:
            self.passed_checks = []
        if self.failed_checks is None:
            self.failed_checks = []
        if self.hints is None:
            self.hints = []

    def to_dict(self) -> dict:
        return {
            "success": self.success,
            "stdout": self.stdout,
            "stderr": self.stderr,
            "passed_checks": self.passed_checks,
            "failed_checks": self.failed_checks,
            "hints": self.hints,
            "execution_time_ms": self.execution_time_ms,
            "error": self.error,
        }


class ExerciseRunner:
    """Runs learning exercises in an isolated environment.

    Unlike the security sandbox (which blocks eval/exec), the exercise
    runner is more permissive for educational code but still prevents
    destructive filesystem operations and network access.
    """

    def __init__(self, timeout_default: int = 30):
        self.timeout_default = timeout_default

    def _check_safety(self, code: str) -> Optional[str]:
        """Check code for blocked patterns. Returns error message or None."""
        for pattern in BLOCKED_PATTERNS:
            if re.search(pattern, code):
                return (
                    f"Your code contains a blocked pattern ({pattern}). "
                    "Learning exercises cannot perform destructive filesystem "
                    "operations or access the network."
                )
        return None

    async def run_exercise(
        self,
        exercise: Exercise,
        user_code: str,
    ) -> ExerciseResult:
        """Execute user code for an exercise and validate output.

        Args:
            exercise: The Exercise definition with expected output checks.
            user_code: The code the user submitted.

        Returns:
            ExerciseResult with pass/fail status and feedback.
        """
        start_time = time.monotonic()

        # Safety check
        safety_error = self._check_safety(user_code)
        if safety_error:
            return ExerciseResult(
                success=False,
                error=safety_error,
                hints=["Review the exercise requirements — you shouldn't need "
                       "filesystem or network operations for this exercise."],
            )

        # Only Python exercises supported currently
        if exercise.language not in ("python", "py"):
            return ExerciseResult(
                success=False,
                error=f"Language '{exercise.language}' execution not yet supported. "
                      f"Only Python exercises can be auto-graded.",
            )

        timeout = exercise.timeout_seconds or self.timeout_default

        try:
            result = await self._execute_python(user_code, timeout)
        except Exception as e:
            logger.error("exercise_execution_error", error=str(e))
            return ExerciseResult(
                success=False,
                error=f"Execution error: {str(e)}",
                execution_time_ms=(time.monotonic() - start_time) * 1000,
            )

        elapsed_ms = (time.monotonic() - start_time) * 1000

        # Check if execution itself failed
        if result.get("error"):
            hints = list(exercise.hints) if exercise.hints else []
            stderr = result.get("stderr", "")
            # Add context-specific hints based on common errors
            if "SyntaxError" in stderr:
                hints.insert(0, "Check your code for syntax errors — missing colons, unmatched brackets, etc.")
            elif "NameError" in stderr:
                hints.insert(0, "A variable or function name wasn't found. Did you define it before using it?")
            elif "IndentationError" in stderr:
                hints.insert(0, "Python is strict about indentation. Use consistent spaces (4 per level).")

            return ExerciseResult(
                success=False,
                stdout=result.get("stdout", ""),
                stderr=stderr,
                error=result.get("error"),
                hints=hints,
                execution_time_ms=elapsed_ms,
            )

        # Validate output against expected checks
        stdout = result.get("stdout", "")
        passed = []
        failed = []

        for expected in exercise.expected_output_contains:
            if expected in stdout:
                passed.append(expected)
            else:
                failed.append(expected)

        success = len(failed) == 0 and result.get("returncode", 1) == 0

        hints = []
        if not success and exercise.hints:
            # Reveal hints progressively — first hint for first failure
            hints = exercise.hints[:max(1, len(failed))]

        return ExerciseResult(
            success=success,
            stdout=stdout,
            stderr=result.get("stderr", ""),
            passed_checks=passed,
            failed_checks=failed,
            hints=hints,
            execution_time_ms=elapsed_ms,
        )

    async def _execute_python(self, code: str, timeout: int) -> dict:
        """Execute Python code in a temporary directory."""
        with tempfile.TemporaryDirectory(prefix="aether_learn_") as tmpdir:
            code_file = os.path.join(tmpdir, "exercise.py")
            with open(code_file, "w", encoding="utf-8") as f:
                f.write(code)

            # Build environment — minimal but functional
            env = os.environ.copy()
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            # Restrict to tmpdir as working directory
            # but keep system PATH so python itself is found

            proc = await asyncio.create_subprocess_exec(
                PYTHON_CMD, code_file,
                cwd=tmpdir,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env,
            )

            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(), timeout=timeout
                )
                return {
                    "success": proc.returncode == 0,
                    "stdout": stdout.decode("utf-8", errors="replace"),
                    "stderr": stderr.decode("utf-8", errors="replace"),
                    "returncode": proc.returncode,
                }
            except asyncio.TimeoutError:
                proc.kill()
                return {
                    "success": False,
                    "error": f"Your code took longer than {timeout}s. "
                             "Check for infinite loops or very large computations.",
                    "stdout": "",
                    "stderr": "",
                }

    async def run_lesson_exercise(self, lesson_id: str, user_code: str) -> ExerciseResult:
        """Convenience: look up a lesson by ID and run its exercise."""
        lesson = get_lesson(lesson_id)
        if lesson is None:
            return ExerciseResult(success=False, error=f"Lesson '{lesson_id}' not found.")
        if lesson.exercise is None:
            return ExerciseResult(success=False, error=f"Lesson '{lesson_id}' has no exercise.")
        return await self.run_exercise(lesson.exercise, user_code)
