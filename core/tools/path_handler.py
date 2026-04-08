"""AETHER Path Handler — resolves paths, scene names, and drag-drop inputs.

Handles Windows paths, relative paths, tilde expansion, and scene
name shortcuts that map to files in sim/library/.
"""

import json
import os
from pathlib import Path
from typing import Optional

import structlog

logger = structlog.get_logger()

# Project root (D:/AETHER)
PROJECT_ROOT = Path(__file__).parent.parent.parent
SIM_LIBRARY = PROJECT_ROOT / "sim" / "library"


class PathHandler:
    """Resolves various path formats to absolute paths."""

    def __init__(self, project_root: Optional[Path] = None):
        self.root = project_root or PROJECT_ROOT
        self.sim_library = self.root / "sim" / "library"

    def resolve_file(self, path: str) -> Path:
        """Resolve a file path from various formats.

        Handles:
        - Absolute paths (C:\\Users\\... or /home/...)
        - Relative paths (./src/main.py)
        - Tilde expansion (~/.config)
        - Drag-drop paths (may have quotes or trailing whitespace)
        """
        # Clean drag-drop artifacts
        cleaned = path.strip().strip('"').strip("'")

        # Tilde expansion
        if cleaned.startswith("~"):
            return Path(os.path.expanduser(cleaned)).resolve()

        p = Path(cleaned)

        # Already absolute
        if p.is_absolute():
            return p.resolve()

        # Relative to project root
        return (self.root / p).resolve()

    def resolve_scene(self, name_or_path: str) -> Optional[dict]:
        """Resolve a scene name or path to scene metadata.

        Searches sim/library/*.json for matching scenes.
        Accepts: full path, filename, or scene display name.
        """
        # Direct file path
        p = Path(name_or_path)
        if p.exists() and p.suffix == ".json":
            return self._load_scene_file(p)

        # Search by filename
        if self.sim_library.exists():
            for f in self.sim_library.glob("*.json"):
                if f.stem.lower() == name_or_path.lower():
                    return self._load_scene_file(f)

            # Search by scene name field inside JSON
            for f in self.sim_library.glob("*.json"):
                scene = self._load_scene_file(f)
                if scene and scene.get("name", "").lower() == name_or_path.lower():
                    return scene

        logger.warning("scene_not_found", query=name_or_path)
        return None

    def list_available_scenes(self) -> list[dict]:
        """Return all scenes from sim/library/."""
        scenes = []
        if self.sim_library.exists():
            for f in sorted(self.sim_library.glob("*.json")):
                scene = self._load_scene_file(f)
                if scene:
                    scenes.append(scene)
        return scenes

    def _load_scene_file(self, path: Path) -> Optional[dict]:
        """Load and validate a scene JSON file."""
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            data["_file"] = str(path)
            return data
        except (json.JSONDecodeError, IOError) as e:
            logger.warning("scene_load_error", path=str(path), error=str(e))
            return None

    def find_robot_config(self, robot_type: str) -> Optional[dict]:
        """Find a robot config file in robots/<type>/config.json."""
        config_path = self.root / "robots" / robot_type / "config.json"
        if config_path.exists():
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return None
