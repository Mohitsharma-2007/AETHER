# core/tools/hw/arduino_driver.py
"""AETHER Arduino driver with arduino-cli integration."""

import asyncio
from pathlib import Path
import serial.tools.list_ports
import structlog

logger = structlog.get_logger()


class ArduinoDriver:
    """Arduino compile + flash driver using arduino-cli."""

    BOARD_FQBN = {
        "uno":      "arduino:avr:uno",
        "mega":     "arduino:avr:mega:cpu=atmega2560",
        "nano":     "arduino:avr:nano:cpu=atmega328old",
        "nano_new": "arduino:avr:nano:cpu=atmega328",
    }

    def auto_detect_port(self) -> str | None:
        """Auto-detect connected Arduino port."""
        for port in serial.tools.list_ports.comports():
            desc = (port.description or "").lower()
            if "arduino" in desc or "ch340" in desc or "usb" in desc:
                return port.device
        return None

    async def compile(self, sketch_path: Path, board: str = "uno") -> Path:
        """Compile .ino sketch using arduino-cli."""
        fqbn = self.BOARD_FQBN.get(board, "arduino:avr:uno")
        output_dir = sketch_path.parent / "build"

        cmd = [
            "arduino-cli", "compile",
            "--fqbn", fqbn,
            "--output-dir", str(output_dir),
            str(sketch_path),
        ]
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()

        if proc.returncode != 0:
            raise RuntimeError(f"Arduino compile failed:\n{stderr.decode()}")

        return output_dir / f"{sketch_path.stem}.hex"

    async def flash(self, hex_path: Path, port: str, board: str = "uno") -> bool:
        """Flash compiled .hex to Arduino."""
        fqbn = self.BOARD_FQBN.get(board, "arduino:avr:uno")
        cmd = [
            "arduino-cli", "upload",
            "--fqbn", fqbn,
            "--port", port,
            "--input-dir", str(hex_path.parent),
        ]
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        _, stderr = await proc.communicate()
        return proc.returncode == 0
