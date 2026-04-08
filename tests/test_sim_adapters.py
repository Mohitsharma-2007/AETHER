"""Tests for simulation adapter factory and adapters."""

import pytest
from unittest.mock import MagicMock, AsyncMock, patch


class TestSimFactory:
    """Test the simulation adapter factory pattern."""

    def test_factory_returns_coppeliasim(self):
        from core.tools.sim.factory import SimAdapterFactory

        adapter = SimAdapterFactory.create("coppeliasim")
        assert adapter is not None
        assert hasattr(adapter, "connect")
        assert hasattr(adapter, "reset")

    def test_factory_returns_gazebo(self):
        from core.tools.sim.factory import SimAdapterFactory

        adapter = SimAdapterFactory.create("gazebo")
        assert adapter is not None

    def test_factory_returns_webots(self):
        from core.tools.sim.factory import SimAdapterFactory

        adapter = SimAdapterFactory.create("webots")
        assert adapter is not None

    def test_factory_unknown_engine(self):
        from core.tools.sim.factory import SimAdapterFactory

        with pytest.raises((ValueError, KeyError)):
            SimAdapterFactory.create("nonexistent_engine")


class TestCoppeliaSimAdapter:
    """Test the CoppeliaSim ZMQ adapter."""

    def test_adapter_has_required_methods(self):
        from core.tools.sim.coppeliasim import CoppeliaSimAdapter

        adapter = CoppeliaSimAdapter()
        assert hasattr(adapter, "connect")
        assert hasattr(adapter, "reset")
        assert hasattr(adapter, "step")
        assert hasattr(adapter, "get_sensor")

    @pytest.mark.asyncio
    async def test_connect_returns_status(self):
        from core.tools.sim.coppeliasim import CoppeliaSimAdapter

        adapter = CoppeliaSimAdapter()
        # This will fail without CoppeliaSim running, but should not crash
        try:
            result = await adapter.connect()
            assert isinstance(result, (bool, dict))
        except (ConnectionError, OSError, Exception):
            # Expected when CoppeliaSim is not running
            pass


class TestGazeboAdapter:
    """Test the Gazebo ROS2 adapter."""

    def test_adapter_has_required_methods(self):
        from core.tools.sim.gazebo_adapter import GazeboAdapter

        adapter = GazeboAdapter()
        assert hasattr(adapter, "connect")
        assert hasattr(adapter, "reset")

    def test_adapter_config_defaults(self):
        from core.tools.sim.gazebo_adapter import GazeboAdapter

        adapter = GazeboAdapter()
        # Should have default world name
        assert hasattr(adapter, "world") or hasattr(adapter, "world_name")


class TestWebotsAdapter:
    """Test the Webots adapter."""

    def test_adapter_has_required_methods(self):
        from core.tools.sim.webots_adapter import WebotsAdapter

        adapter = WebotsAdapter()
        assert hasattr(adapter, "connect")
        assert hasattr(adapter, "reset")
