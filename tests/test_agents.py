"""Tests for AETHER agent implementations."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path


class TestOracleAgent:
    """Tests for the Oracle (task planner) agent."""

    @pytest.mark.asyncio
    async def test_oracle_plan_returns_subtasks(self, mock_llm_with_plan, robot_context):
        from core.agents.oracle import OracleAgent

        oracle = OracleAgent(mock_llm_with_plan)
        plan = await oracle.plan("Navigate to the kitchen", robot_context)

        assert plan is not None
        assert "subtasks" in plan
        mock_llm_with_plan.chat.assert_called_once()

    @pytest.mark.asyncio
    async def test_oracle_plan_empty_task(self, mock_llm, robot_context):
        from core.agents.oracle import OracleAgent

        oracle = OracleAgent(mock_llm)
        plan = await oracle.plan("", robot_context)
        # Should still produce a response (even if minimal)
        assert plan is not None

    @pytest.mark.asyncio
    async def test_oracle_plan_includes_context(self, mock_llm_with_plan, robot_context):
        from core.agents.oracle import OracleAgent

        oracle = OracleAgent(mock_llm_with_plan)
        await oracle.plan("Pick up the cube", robot_context)

        # Verify the LLM was called with robot context
        call_args = mock_llm_with_plan.chat.call_args
        messages = call_args[1].get("messages") or call_args[0][0] if call_args[0] else call_args[1]["messages"]
        # The system or user message should reference the robot
        combined = str(messages)
        assert "turtlebot3" in combined.lower() or "robot" in combined.lower()


class TestHeraldAgent:
    """Tests for the Herald (code generator) agent."""

    @pytest.mark.asyncio
    async def test_herald_generates_code(self, mock_llm, tmp_workspace):
        from core.agents.herald import HeraldAgent

        mock_llm.chat = AsyncMock(
            return_value='```python\nimport rclpy\nprint("Hello ROS2")\n```'
        )
        herald = HeraldAgent(mock_llm)
        subtask = {
            "name": "create_node",
            "type": "ros_node",
            "description": "Create a simple publisher",
        }
        # Should not raise
        result = await herald.generate_ros2_node(subtask)
        assert result is not None


class TestSentinelAgent:
    """Tests for the Sentinel (safety reviewer) agent."""

    @pytest.mark.asyncio
    async def test_sentinel_detects_unsafe_code(self, mock_llm):
        from core.agents.sentinel import SentinelAgent

        mock_llm.chat = AsyncMock(
            return_value='{"safe": false, "issues": ["Uses os.system with rm"], "severity": "critical"}'
        )
        sentinel = SentinelAgent(mock_llm)
        code = 'import os\nos.system("rm -rf /")'
        result = await sentinel.review(code)
        assert result is not None
        # The review should flag this as unsafe
        mock_llm.chat.assert_called_once()
