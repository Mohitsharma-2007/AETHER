"""AETHER Scene Manager — load, list, and query simulation scenes.

Works with scene definitions in sim/library/*.json.
"""

import json
from pathlib import Path
from typing import Optional

import structlog

logger = structlog.get_logger()

PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
SIM_LIBRARY = PROJECT_ROOT / "sim" / "library"


class SceneManager:
    """Manages simulation scene loading and metadata."""

    def __init__(self, library_path: Optional[Path] = None):
        self.library = library_path or SIM_LIBRARY

    def list_scenes(self) -> list[dict]:
        """List all available simulation scenes."""
        scenes = []
        if not self.library.exists():
            logger.warning("scene_library_missing", path=str(self.library))
            return scenes

        for f in sorted(self.library.glob("*.json")):
            try:
                with open(f, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                scenes.append({
                    "name": data.get("name", f.stem),
                    "file": f.name,
                    "simulator": data.get("simulator", "unknown"),
                    "robot": data.get("robot", "unknown"),
                    "description": data.get("description", ""),
                    "sensors": data.get("sensors", []),
                })
            except (json.JSONDecodeError, IOError) as e:
                logger.warning("scene_parse_error", file=str(f), error=str(e))

        return scenes

    def get_scene_info(self, name: str) -> Optional[dict]:
        """Get detailed info about a specific scene."""
        if not self.library.exists():
            return None

        # Search by filename or name field
        for f in self.library.glob("*.json"):
            if f.stem.lower() == name.lower():
                return self._load_full(f)

            try:
                with open(f, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                if data.get("name", "").lower() == name.lower():
                    return data
            except (json.JSONDecodeError, IOError):
                continue

        return None

    def load_scene(self, name: str) -> dict:
        """Load a scene — returns scene config for adapter connection.

        This doesn't actually start the simulator; it resolves the scene
        config that the appropriate adapter needs.
        """
        info = self.get_scene_info(name)
        if info is None:
            return {"success": False, "error": f"Scene '{name}' not found"}

        return {
            "success": True,
            "scene": info,
            "adapter": info.get("simulator", "coppeliasim"),
            "scene_file": info.get("file", ""),
            "robot_type": info.get("robot", ""),
        }

    def _load_full(self, path: Path) -> Optional[dict]:
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return None

    def get_scenes_by_engine(self, engine: str) -> list[dict]:
        """Filter scenes by simulation engine."""
        return [s for s in self.list_scenes() if s["simulator"].lower() == engine.lower()]

    def get_scenes_by_robot(self, robot: str) -> list[dict]:
        """Filter scenes by robot type."""
        return [s for s in self.list_scenes() if robot.lower() in s["robot"].lower()]
