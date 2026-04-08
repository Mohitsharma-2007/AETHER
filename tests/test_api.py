"""Tests for the FastAPI endpoints."""

import pytest
from unittest.mock import patch, AsyncMock, MagicMock


@pytest.fixture
def api_client():
    """Create a test client for the FastAPI app."""
    from fastapi.testclient import TestClient
    from core.api.server import app
    return TestClient(app)


class TestHealthEndpoint:
    def test_health_check(self, api_client):
        resp = api_client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert "agents" in data


class TestAgentStatus:
    def test_agents_status(self, api_client):
        resp = api_client.get("/agents/status")
        assert resp.status_code == 200
        data = resp.json()
        assert "agents" in data
        assert len(data["agents"]) == 10  # 10 agents


class TestLearningEndpoints:
    def test_list_tracks(self, api_client):
        resp = api_client.get("/learn/tracks")
        assert resp.status_code == 200
        data = resp.json()
        assert "tracks" in data
        assert len(data["tracks"]) >= 5

    def test_get_track(self, api_client):
        resp = api_client.get("/learn/track/ros2")
        assert resp.status_code == 200
        data = resp.json()
        assert "lessons" in data
        assert len(data["lessons"]) > 0

    def test_get_invalid_track(self, api_client):
        resp = api_client.get("/learn/track/nonexistent")
        assert resp.status_code == 404

    def test_get_lesson(self, api_client):
        resp = api_client.get("/learn/lesson/ros2_01")
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == "ros2_01"
        assert "content" in data
        assert len(data["content"]) > 0

    def test_get_invalid_lesson(self, api_client):
        resp = api_client.get("/learn/lesson/nonexistent_999")
        assert resp.status_code == 404

    def test_submit_exercise(self, api_client):
        resp = api_client.post(
            "/learn/exercise/ros2_01",
            json={"code": 'print("hello")'},
        )
        # May succeed or fail depending on exercise, but should return 200
        assert resp.status_code == 200
        data = resp.json()
        assert "success" in data

    def test_submit_exercise_no_exercise(self, api_client):
        # Find a lesson without an exercise (some are content-only)
        # If ros2_01 has an exercise, this test verifies the endpoint doesn't crash
        resp = api_client.post(
            "/learn/exercise/ros2_01",
            json={"code": 'print("test")'},
        )
        assert resp.status_code in (200, 400)

    def test_mark_complete(self, api_client):
        resp = api_client.post("/learn/complete/ros2_01")
        assert resp.status_code == 200

    def test_learning_stats(self, api_client):
        resp = api_client.get("/learn/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert "total_lessons_completed" in data


class TestSimEndpoints:
    def test_sim_list(self, api_client):
        resp = api_client.get("/sim/list")
        assert resp.status_code == 200
        data = resp.json()
        assert "scenes" in data
