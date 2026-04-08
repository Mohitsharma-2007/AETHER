"""Tests for the AETHER learning system."""

import json
import pytest
from pathlib import Path
from unittest.mock import AsyncMock


class TestCurriculum:
    """Test curriculum data integrity."""

    def test_all_tracks_have_lessons(self):
        from core.learning.curriculum import Track, get_track_lessons

        for track in Track:
            lessons = get_track_lessons(track)
            assert len(lessons) > 0, f"Track {track.value} has no lessons"

    def test_lesson_ids_unique(self):
        from core.learning.curriculum import Track, get_track_lessons

        all_ids = set()
        for track in Track:
            for lesson in get_track_lessons(track):
                assert lesson.id not in all_ids, f"Duplicate lesson ID: {lesson.id}"
                all_ids.add(lesson.id)

    def test_lesson_ordering(self):
        from core.learning.curriculum import Track, get_track_lessons

        for track in Track:
            lessons = get_track_lessons(track)
            orders = [l.order for l in lessons]
            assert orders == sorted(orders), f"Track {track.value} lessons are not in order"

    def test_get_lesson_by_id(self):
        from core.learning.curriculum import get_lesson

        lesson = get_lesson("ros2_01")
        assert lesson is not None
        assert lesson.title == "What is ROS2?"
        assert lesson.track.value == "ros2"

    def test_get_lesson_nonexistent(self):
        from core.learning.curriculum import get_lesson

        lesson = get_lesson("nonexistent_999")
        assert lesson is None

    def test_tracks_metadata(self):
        from core.learning.curriculum import TRACKS

        assert len(TRACKS) >= 5
        for track_id, meta in TRACKS.items():
            assert "name" in meta
            assert "lessons" in meta
            assert "hours" in meta


class TestExerciseRunner:
    """Test exercise execution and validation."""

    @pytest.mark.asyncio
    async def test_run_safe_exercise(self):
        from core.learning.runner import ExerciseRunner
        from core.learning.curriculum import Exercise

        runner = ExerciseRunner()
        exercise = Exercise(
            code="# starter code",
            language="python",
            expected_output_contains=["hello"],
            timeout_seconds=10,
        )
        result = await runner.run_exercise(exercise, 'print("hello world")')
        assert result.success is True
        assert "hello" in result.passed_checks

    @pytest.mark.asyncio
    async def test_run_failing_exercise(self):
        from core.learning.runner import ExerciseRunner
        from core.learning.curriculum import Exercise

        runner = ExerciseRunner()
        exercise = Exercise(
            code="",
            language="python",
            expected_output_contains=["expected_output_xyz"],
            timeout_seconds=10,
        )
        result = await runner.run_exercise(exercise, 'print("wrong output")')
        assert result.success is False
        assert "expected_output_xyz" in result.failed_checks

    @pytest.mark.asyncio
    async def test_blocks_dangerous_code(self):
        from core.learning.runner import ExerciseRunner
        from core.learning.curriculum import Exercise

        runner = ExerciseRunner()
        exercise = Exercise(code="", language="python", expected_output_contains=[])
        result = await runner.run_exercise(exercise, 'import socket\ns = socket.socket()')
        assert result.success is False
        assert result.error is not None

    @pytest.mark.asyncio
    async def test_unsupported_language(self):
        from core.learning.runner import ExerciseRunner
        from core.learning.curriculum import Exercise

        runner = ExerciseRunner()
        exercise = Exercise(code="", language="cpp", expected_output_contains=[])
        result = await runner.run_exercise(exercise, 'int main() {}')
        assert result.success is False
        assert "not yet supported" in result.error

    @pytest.mark.asyncio
    async def test_syntax_error_hints(self):
        from core.learning.runner import ExerciseRunner
        from core.learning.curriculum import Exercise

        runner = ExerciseRunner()
        exercise = Exercise(
            code="",
            language="python",
            expected_output_contains=[],
            hints=["Check your syntax"],
        )
        result = await runner.run_exercise(exercise, 'print("unclosed')
        assert result.success is False
        assert len(result.hints) > 0


class TestProgressTracker:
    """Test learning progress persistence."""

    def test_mark_started(self, tmp_path):
        from core.learning.progress import ProgressTracker

        tracker = ProgressTracker(progress_file=tmp_path / "progress.json")
        tracker.mark_started("ros2_01")

        progress = tracker.get_lesson_progress("ros2_01")
        assert progress["started_at"] is not None
        assert progress["completed_at"] is None

    def test_mark_completed(self, tmp_path):
        from core.learning.progress import ProgressTracker

        tracker = ProgressTracker(progress_file=tmp_path / "progress.json")
        tracker.mark_completed("ros2_01")

        assert tracker.is_completed("ros2_01")

    def test_record_attempt(self, tmp_path):
        from core.learning.progress import ProgressTracker

        tracker = ProgressTracker(progress_file=tmp_path / "progress.json")
        tracker.record_attempt(
            lesson_id="ros2_01",
            success=True,
            execution_time_ms=150.0,
            passed_checks=3,
            total_checks=3,
        )

        progress = tracker.get_lesson_progress("ros2_01")
        assert len(progress["attempts"]) == 1
        assert progress["best_score"] == 1.0
        assert progress["completed_at"] is not None  # Auto-completed on success

    def test_persistence(self, tmp_path):
        from core.learning.progress import ProgressTracker

        file = tmp_path / "progress.json"

        # Write with one tracker
        tracker1 = ProgressTracker(progress_file=file)
        tracker1.mark_completed("ros2_01")

        # Read with another
        tracker2 = ProgressTracker(progress_file=file)
        assert tracker2.is_completed("ros2_01")

    def test_track_progress(self, tmp_path):
        from core.learning.progress import ProgressTracker
        from core.learning.curriculum import Track

        tracker = ProgressTracker(progress_file=tmp_path / "progress.json")
        tp = tracker.get_track_progress(Track.ROS2)

        assert tp.lessons_total > 0
        assert tp.lessons_completed == 0
        assert tp.is_completed is False

    def test_reset_lesson(self, tmp_path):
        from core.learning.progress import ProgressTracker

        tracker = ProgressTracker(progress_file=tmp_path / "progress.json")
        tracker.mark_completed("ros2_01")
        assert tracker.is_completed("ros2_01")

        tracker.reset_lesson("ros2_01")
        assert not tracker.is_completed("ros2_01")

    def test_stats(self, tmp_path):
        from core.learning.progress import ProgressTracker

        tracker = ProgressTracker(progress_file=tmp_path / "progress.json")
        stats = tracker.get_stats()

        assert "total_lessons_completed" in stats
        assert "total_attempts" in stats
        assert "success_rate" in stats
