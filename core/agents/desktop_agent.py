# core/agents/desktop_agent.py
"""DesktopAgent — OS-level agentic control: launch apps, manage processes, screen capture."""

import asyncio
import platform
import subprocess
import sys
from pathlib import Path
from typing import Optional

import structlog

logger = structlog.get_logger()


class DesktopAgent:
    """
    AETHER's eyes, hands, and voice on the host OS.
    Can open apps, click, type, take screenshots, and manage processes.
    Cross-platform: Windows / Linux / macOS.
    """

    OS = platform.system()  # "Windows" | "Linux" | "Darwin"

    # ── App Launcher Map ───────────────────────────────────────────
    # Each entry: {app_key: {"linux": cmd, "win": cmd, "mac": cmd}}
    APP_MAP: dict[str, dict[str, Optional[str]]] = {
        # Editors
        "notepad":        {"linux": "gedit",              "win": "notepad.exe",          "mac": "TextEdit"},
        "vscode":         {"linux": "code",               "win": "code.exe",             "mac": "code"},
        "arduino_ide":    {"linux": "arduino-ide",        "win": "arduino-ide.exe",      "mac": "Arduino IDE"},
        # Terminals
        "terminal":       {"linux": "gnome-terminal",     "win": "wt.exe",               "mac": "Terminal"},
        "bash":           {"linux": "bash",               "win": "bash.exe",             "mac": "bash"},
        "powershell":     {"linux": None,                 "win": "powershell.exe",       "mac": None},
        "cmd":            {"linux": None,                 "win": "cmd.exe",              "mac": None},
        # Simulation software
        "coppeliasim":    {"linux": "coppeliaSim.sh",     "win": "coppeliaSim.exe",      "mac": "coppeliaSim.app"},
        "gazebo":         {"linux": "gz sim",             "win": None,                   "mac": None},
        "webots":         {"linux": "webots",             "win": "webots.exe",           "mac": "webots"},
        "rviz2":          {"linux": "rviz2",              "win": None,                   "mac": None},
        # Browsers
        "chrome":         {"linux": "google-chrome",      "win": "chrome.exe",           "mac": "Google Chrome"},
        "firefox":        {"linux": "firefox",            "win": "firefox.exe",          "mac": "Firefox"},
        "edge":           {"linux": None,                 "win": "msedge.exe",           "mac": None},
        # Serial monitors
        "minicom":        {"linux": "minicom",            "win": None,                   "mac": None},
        "putty":          {"linux": None,                 "win": "putty.exe",            "mac": None},
        # File managers
        "explorer":       {"linux": "nautilus",           "win": "explorer.exe",         "mac": "Finder"},
    }

    # Windows-specific executable search paths (common install locations)
    WIN_SEARCH_PATHS: list[str] = [
        r"C:\Program Files",
        r"C:\Program Files (x86)",
        str(Path.home() / "AppData" / "Local" / "Programs"),
        str(Path.home() / "AppData" / "Local"),
    ]

    def _get_os_key(self) -> str:
        """Return normalized OS key for APP_MAP lookup."""
        mapping = {"Windows": "win", "Linux": "linux", "Darwin": "mac"}
        return mapping.get(self.OS, "linux")

    # ── App Launch ──────────────────────────────────────────────────

    async def open_app(self, name: str, args: Optional[list[str]] = None) -> dict:
        """
        Open any application by natural name.
        Example: await desktop.open_app("coppeliasim", ["my_scene.ttt"])
        """
        key = name.lower().replace(" ", "_").replace("-", "_")
        os_key = self._get_os_key()
        entry = self.APP_MAP.get(key)

        if entry:
            cmd = entry.get(os_key)
        else:
            # Unknown app -- try the raw name as a command
            cmd = name

        if not cmd:
            return {"success": False, "error": f"'{name}' is not supported on {self.OS}"}

        full_cmd = [cmd] + (args or [])
        logger.info("desktop_open_app", app=name, cmd=full_cmd)

        try:
            # On Windows, use CREATE_NEW_PROCESS_GROUP to detach
            kwargs: dict = {
                "stdout": subprocess.DEVNULL,
                "stderr": subprocess.DEVNULL,
            }
            if self.OS == "Windows":
                kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP

            proc = subprocess.Popen(full_cmd, **kwargs)
            return {"success": True, "pid": proc.pid, "cmd": full_cmd}
        except FileNotFoundError:
            return {"success": False, "error": f"Command not found: {cmd}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def open_simulation(self, engine: str, scene: str) -> dict:
        """
        Open a specific simulation scene file in the matching engine.
        Handles drag-and-drop paths, relative paths, and scene name shortcuts.
        """
        import glob
        import os

        scene_path = os.path.expanduser(scene)
        if not os.path.isabs(scene_path):
            # Search the AETHER scene library
            aether_root = Path(__file__).resolve().parents[2]
            patterns = [
                str(aether_root / "sim" / "**" / scene_path),
                str(aether_root / "sim" / "**" / f"{scene_path}.*"),
            ]
            for pattern in patterns:
                matches = glob.glob(pattern, recursive=True)
                if matches:
                    scene_path = matches[0]
                    break

        engine_map: dict[str, tuple[str, list[str]]] = {
            "coppeliasim": ("coppeliasim", [scene_path]),
            "gazebo":      ("gazebo",      [scene_path]),
            "webots":      ("webots",      [scene_path]),
        }
        app_key, launch_args = engine_map.get(engine.lower(), (engine, [scene_path]))
        return await self.open_app(app_key, launch_args)

    # ── Screen Capture ──────────────────────────────────────────────

    async def screenshot(self, region: Optional[dict] = None) -> bytes:
        """
        Capture the screen (or a region) and return PNG bytes.
        region: {"top": y, "left": x, "width": w, "height": h}
        Uses `mss` for cross-platform capture.
        """
        try:
            import mss
            with mss.mss() as sct:
                monitor = region or sct.monitors[0]
                img = sct.grab(monitor)
                return mss.tools.to_png(img.rgb, img.size)
        except ImportError:
            logger.warning("mss_not_installed", hint="pip install mss")
            return b""
        except Exception as e:
            logger.error("screenshot_failed", error=str(e))
            return b""

    # ── Window / Process Management ────────────────────────────────

    async def find_window(self, title: str) -> Optional[dict]:
        """Find a running process whose name contains `title`."""
        try:
            import psutil
            for proc in psutil.process_iter(["pid", "name", "status"]):
                if title.lower() in (proc.info["name"] or "").lower():
                    return proc.info
        except ImportError:
            logger.warning("psutil_not_installed")
        return None

    async def list_processes(self) -> list[dict]:
        """Return all running processes with basic resource info."""
        try:
            import psutil
            procs: list[dict] = []
            for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_info"]):
                try:
                    procs.append({
                        "pid": p.info["pid"],
                        "name": p.info["name"],
                        "cpu": p.info["cpu_percent"] or 0.0,
                        "ram_mb": (p.info["memory_info"].rss // 1_000_000)
                                  if p.info["memory_info"] else 0,
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            return procs
        except ImportError:
            logger.warning("psutil_not_installed")
            return []

    async def kill_process(self, pid: int) -> bool:
        """Kill a process by PID."""
        try:
            import psutil
            proc = psutil.Process(pid)
            proc.kill()
            logger.info("process_killed", pid=pid, name=proc.name())
            return True
        except Exception as e:
            logger.error("kill_failed", pid=pid, error=str(e))
            return False

    # ── Clipboard ──────────────────────────────────────────────────

    def get_clipboard(self) -> str:
        """Read the system clipboard contents."""
        try:
            import pyperclip
            return pyperclip.paste()
        except ImportError:
            logger.warning("pyperclip_not_installed")
            return ""

    def set_clipboard(self, text: str) -> None:
        """Write text to the system clipboard."""
        try:
            import pyperclip
            pyperclip.copy(text)
        except ImportError:
            logger.warning("pyperclip_not_installed")

    # ── File System Helpers ────────────────────────────────────────

    async def open_folder(self, path: str) -> dict:
        """Open a folder in the native file manager."""
        cmds = {"Linux": "xdg-open", "Windows": "explorer", "Darwin": "open"}
        cmd = cmds.get(self.OS, "xdg-open")
        try:
            subprocess.Popen([cmd, path])
            return {"success": True, "path": path}
        except Exception as e:
            return {"success": False, "error": str(e)}
