"""AETHER Learning System — Progress Tracker.

Persists user learning progress to a JSON file at ~/.aether/learning_progress.json.
Tracks completed lessons, exercise attempts, scores, and track completion.
"""

import json
import os
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional

import structlog

from core.learning.curriculum import Track, get_track_lessons, get_lesson, TRACKS

logger = structlog.get_logger()

PROGRESS_DIR = Path.home() / ".aether"
PROGRESS_FILE = PROGRESS_DIR / "learning_progress.json"


@dataclass
class ExerciseAttempt:
    """Record of a single exercise attempt."""
    timestamp: float
    success: bool
    execution_time_ms: float
    passed_checks: int
    total_checks: int
    code_snapshot: str = ""  # Optionally store submitted code


@dataclass
class LessonProgress:
    """Progress state for a single lesson."""
    lesson_id: str
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    attempts: list[dict] = field(default_factory=list)
    best_score: float = 0.0  # 0.0 to 1.0
    notes: str = ""  # User notes

    @property
    def is_completed(self) -> bool:
        return self.completed_at is not None

    @property
    def attempt_count(self) -> int:
        return len(self.attempts)


@dataclass
class TrackProgress:
    """Aggregated progress for an entire track."""
    track_id: str
    lessons_completed: int
    lessons_total: int
    average_score: float
    total_time_minutes: float
    is_completed: bool


class ProgressTracker:
    """Manages learning progress with JSON file persistence.

    Data is stored at ~/.aether/learning_progress.json and loaded
    lazily on first access. All mutations auto-save.
    """

    def __init__(self, progress_file: Optional[Path] = None):
        self.progress_file = progress_file or PROGRESS_FILE
        self._data: Optional[dict] = None

    def _ensure_loaded(self) -> dict:
        """Load progress data from disk, creating defaults if needed."""
        if self._data is not None:
            return self._data

        if self.progress_file.exists():
            try:
                with open(self.progress_file, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
                logger.info("progress_loaded", file=str(self.progress_file))
            except (json.JSONDecodeError, IOError) as e:
                logger.warning("progress_load_failed", error=str(e))
                self._data = self._default_data()
        else:
            self._data = self._default_data()

        return self._data

    def _default_data(self) -> dict:
        return {
            "version": 1,
            "created_at": time.time(),
            "lessons": {},  # lesson_id -> LessonProgress dict
            "settings": {
                "show_hints": True,
                "auto_advance": False,
            },
        }

    def _save(self) -> None:
        """Persist current state to disk."""
        data = self._ensure_loaded()
        try:
            self.progress_file.parent.mkdir(parents=True, exist_ok=True)
            # Write atomically via temp file
            tmp_file = self.progress_file.with_suffix(".tmp")
            with open(tmp_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            tmp_file.replace(self.progress_file)
        except IOError as e:
            logger.error("progress_save_failed", error=str(e))

    def _get_lesson_progress(self, lesson_id: str) -> dict:
        """Get or create progress entry for a lesson."""
        data = self._ensure_loaded()
        if lesson_id not in data["lessons"]:
            data["lessons"][lesson_id] = {
                "lesson_id": lesson_id,
                "started_at": None,
                "completed_at": None,
                "attempts": [],
                "best_score": 0.0,
                "notes": "",
            }
        return data["lessons"][lesson_id]

    # ─── Public API ───────────────────────────────────────────

    def mark_started(self, lesson_id: str) -> None:
        """Mark a lesson as started (first view)."""
        progress = self._get_lesson_progress(lesson_id)
        if progress["started_at"] is None:
            progress["started_at"] = time.time()
            self._save()
            logger.info("lesson_started", lesson_id=lesson_id)

    def record_attempt(
        self,
        lesson_id: str,
        success: bool,
        execution_time_ms: float,
        passed_checks: int,
        total_checks: int,
        code_snapshot: str = "",
    ) -> None:
        """Record an exercise attempt and auto-complete if passed."""
        progress = self._get_lesson_progress(lesson_id)

        # Ensure started
        if progress["started_at"] is None:
            progress["started_at"] = time.time()

        attempt = {
            "timestamp": time.time(),
            "success": success,
            "execution_time_ms": execution_time_ms,
            "passed_checks": passed_checks,
            "total_checks": total_checks,
        }
        if code_snapshot:
            attempt["code_snapshot"] = code_snapshot

        progress["attempts"].append(attempt)

        # Update best score
        if total_checks > 0:
            score = passed_checks / total_checks
            progress["best_score"] = max(progress["best_score"], score)

        # Auto-complete on first success
        if success and progress["completed_at"] is None:
            progress["completed_at"] = time.time()
            logger.info("lesson_completed", lesson_id=lesson_id)

        self._save()

    def mark_completed(self, lesson_id: str) -> None:
        """Manually mark a lesson as completed (for lessons without exercises)."""
        progress = self._get_lesson_progress(lesson_id)
        if progress["started_at"] is None:
            progress["started_at"] = time.time()
        if progress["completed_at"] is None:
            progress["completed_at"] = time.time()
            progress["best_score"] = 1.0
            self._save()
            logger.info("lesson_completed_manual", lesson_id=lesson_id)

    def is_completed(self, lesson_id: str) -> bool:
        """Check if a lesson is completed."""
        data = self._ensure_loaded()
        entry = data["lessons"].get(lesson_id)
        return entry is not None and entry.get("completed_at") is not None

    def get_lesson_progress(self, lesson_id: str) -> dict:
        """Get full progress data for a lesson."""
        return dict(self._get_lesson_progress(lesson_id))

    def get_track_progress(self, track: Track) -> TrackProgress:
        """Get aggregated progress for a track."""
        lessons = get_track_lessons(track)
        total = len(lessons)
        completed = 0
        scores = []
        total_time = 0.0

        for lesson in lessons:
            data = self._ensure_loaded()
            entry = data["lessons"].get(lesson.id)
            if entry and entry.get("completed_at") is not None:
                completed += 1
                scores.append(entry.get("best_score", 0.0))
                # Estimate time from attempts
                for attempt in entry.get("attempts", []):
                    total_time += attempt.get("execution_time_ms", 0) / 60000

        avg_score = sum(scores) / len(scores) if scores else 0.0

        return TrackProgress(
            track_id=track.value,
            lessons_completed=completed,
            lessons_total=total,
            average_score=avg_score,
            total_time_minutes=round(total_time, 1),
            is_completed=(completed == total and total > 0),
        )

    def get_all_tracks_progress(self) -> list[dict]:
        """Get progress summary for all tracks."""
        result = []
        for track in Track:
            tp = self.get_track_progress(track)
            meta = TRACKS.get(track.value, {})
            result.append({
                "track_id": track.value,
                "name": meta.get("name", track.value),
                "description": meta.get("description", ""),
                "total_hours": meta.get("hours", 0),
                "lessons_completed": tp.lessons_completed,
                "lessons_total": tp.lessons_total,
                "average_score": round(tp.average_score, 2),
                "is_completed": tp.is_completed,
                "percent_complete": round(
                    (tp.lessons_completed / tp.lessons_total * 100)
                    if tp.lessons_total > 0 else 0, 1
                ),
            })
        return result

    def get_next_lesson_id(self, track: Track) -> Optional[str]:
        """Get the next uncompleted lesson in a track."""
        lessons = get_track_lessons(track)
        for lesson in lessons:
            if not self.is_completed(lesson.id):
                return lesson.id
        return None  # All completed

    def get_stats(self) -> dict:
        """Get overall learning statistics."""
        data = self._ensure_loaded()
        total_attempts = 0
        total_successes = 0
        total_lessons_completed = 0
        tracks_completed = 0

        for entry in data["lessons"].values():
            if entry.get("completed_at"):
                total_lessons_completed += 1
            for attempt in entry.get("attempts", []):
                total_attempts += 1
                if attempt.get("success"):
                    total_successes += 1

        for track in Track:
            tp = self.get_track_progress(track)
            if tp.is_completed:
                tracks_completed += 1

        return {
            "total_lessons_completed": total_lessons_completed,
            "total_attempts": total_attempts,
            "total_successes": total_successes,
            "success_rate": round(
                total_successes / total_attempts if total_attempts > 0 else 0, 2
            ),
            "tracks_completed": tracks_completed,
            "tracks_total": len(Track),
        }

    def reset_lesson(self, lesson_id: str) -> None:
        """Reset progress for a specific lesson."""
        data = self._ensure_loaded()
        if lesson_id in data["lessons"]:
            del data["lessons"][lesson_id]
            self._save()
            logger.info("lesson_reset", lesson_id=lesson_id)

    def reset_track(self, track: Track) -> None:
        """Reset all progress for a track."""
        lessons = get_track_lessons(track)
        data = self._ensure_loaded()
        for lesson in lessons:
            data["lessons"].pop(lesson.id, None)
        self._save()
        logger.info("track_reset", track=track.value)

    def reset_all(self) -> None:
        """Reset all learning progress."""
        self._data = self._default_data()
        self._save()
        logger.info("all_progress_reset")
