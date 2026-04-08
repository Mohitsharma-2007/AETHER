"""Tests for the code sandbox — ensures dangerous patterns are blocked."""

import pytest


class TestCodeSandbox:
    """Test the security sandbox for code execution."""

    @pytest.mark.asyncio
    async def test_blocks_os_system(self):
        from core.security.sandbox import CodeSandbox

        sandbox = CodeSandbox()
        result = await sandbox.safe_execute('import os\nos.system("whoami")')
        assert result["success"] is False
        assert "Unsafe pattern" in result.get("error", "")

    @pytest.mark.asyncio
    async def test_blocks_eval(self):
        from core.security.sandbox import CodeSandbox

        sandbox = CodeSandbox()
        result = await sandbox.safe_execute('eval("1+1")')
        assert result["success"] is False

    @pytest.mark.asyncio
    async def test_blocks_shutil_rmtree(self):
        from core.security.sandbox import CodeSandbox

        sandbox = CodeSandbox()
        result = await sandbox.safe_execute('import shutil\nshutil.rmtree("/tmp")')
        assert result["success"] is False

    @pytest.mark.asyncio
    async def test_allows_safe_code(self):
        from core.security.sandbox import CodeSandbox

        sandbox = CodeSandbox()
        result = await sandbox.safe_execute('print("Hello, AETHER!")')
        # This may fail on systems without python3 in PATH,
        # but the safety check should pass
        assert "Unsafe pattern" not in result.get("error", "")

    @pytest.mark.asyncio
    async def test_blocks_os_remove(self):
        from core.security.sandbox import CodeSandbox

        sandbox = CodeSandbox()
        result = await sandbox.safe_execute('import os\nos.remove("/etc/passwd")')
        assert result["success"] is False

    @pytest.mark.asyncio
    async def test_blocks_subprocess_rm(self):
        from core.security.sandbox import CodeSandbox

        sandbox = CodeSandbox()
        result = await sandbox.safe_execute('import subprocess\nsubprocess.call("rm -rf /", shell=True)')
        assert result["success"] is False
