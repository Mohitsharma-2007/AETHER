# core/hardware/mcu_hub.py
"""MCUHub — Unified serial / WiFi / MQTT communication hub for microcontrollers."""

import asyncio
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import AsyncGenerator, Callable, Optional

import structlog

logger = structlog.get_logger()


class ConnectionType(Enum):
    SERIAL = "serial"
    WIFI = "wifi"
    MQTT = "mqtt"


@dataclass
class MCUConnection:
    """Represents one active MCU connection."""
    port: str
    baud: int
    conn_type: ConnectionType
    serial_obj: object = None  # serial.Serial instance
    connected: bool = False
    last_seen: float = field(default_factory=time.time)
    device_type: str = "unknown"
    label: str = ""


class MCUHub:
    """
    Unified microcontroller communication hub.
    Manages serial, WiFi, and MQTT connections to boards
    (Arduino, ESP32, STM32, Raspberry Pi Pico, etc.).
    """

    # Known USB-serial chip vendors (for auto-identification)
    KNOWN_VENDORS: dict[str, str] = {
        "arduino":          "arduino",
        "silicon lab":      "esp32",
        "cp210":            "esp32",
        "ch340":            "generic_clone",
        "ftdi":             "ftdi_board",
        "stmicroelectronics": "stm32",
        "raspberry pi":     "rpi_pico",
    }

    def __init__(self):
        self._connections: dict[str, MCUConnection] = {}
        self._monitor_tasks: dict[str, asyncio.Task] = {}

    # ── Discovery ──────────────────────────────────────────────────

    async def scan_all(self) -> list[dict]:
        """
        Scan for all connected MCUs across serial ports.
        Returns list of discovered devices with metadata.
        """
        devices: list[dict] = []

        # Serial port scan
        try:
            import serial.tools.list_ports
            for port_info in serial.tools.list_ports.comports():
                device = {
                    "port": port_info.device,
                    "description": port_info.description or "",
                    "hwid": port_info.hwid or "",
                    "manufacturer": port_info.manufacturer or "Unknown",
                    "vid": port_info.vid,
                    "pid": port_info.pid,
                    "type": self._identify_device(port_info),
                    "conn_type": "serial",
                    "connected": port_info.device in self._connections,
                }
                devices.append(device)
        except ImportError:
            logger.warning("pyserial_not_installed", hint="pip install pyserial")

        logger.info("mcu_scan_complete", count=len(devices))
        return devices

    def _identify_device(self, port_info) -> str:
        """Identify device type from port metadata."""
        desc = (port_info.description or "").lower()
        mfr = (port_info.manufacturer or "").lower()
        combined = f"{desc} {mfr}"

        for keyword, device_type in self.KNOWN_VENDORS.items():
            if keyword in combined:
                return device_type
        return "unknown"

    # ── Connection Management ──────────────────────────────────────

    async def connect(
        self,
        port: str,
        baud: int = 115200,
        timeout: float = 2.0,
        label: str = "",
    ) -> dict:
        """
        Open a serial connection to a specific port.
        Handles Windows COM ports (COM3, COM4, ...).
        """
        if port in self._connections and self._connections[port].connected:
            return {"success": True, "msg": f"Already connected to {port}"}

        try:
            import serial as pyserial

            ser = pyserial.Serial(
                port=port,
                baudrate=baud,
                timeout=timeout,
                write_timeout=timeout,
            )

            conn = MCUConnection(
                port=port,
                baud=baud,
                conn_type=ConnectionType.SERIAL,
                serial_obj=ser,
                connected=True,
                label=label or port,
            )
            self._connections[port] = conn
            logger.info("mcu_connected", port=port, baud=baud)
            return {"success": True, "port": port, "baud": baud}

        except ImportError:
            return {"success": False, "error": "pyserial not installed"}
        except Exception as e:
            logger.error("mcu_connect_failed", port=port, error=str(e))
            return {"success": False, "error": str(e)}

    async def disconnect(self, port: str) -> dict:
        """Close connection to a specific port."""
        conn = self._connections.get(port)
        if not conn:
            return {"success": False, "error": f"No connection on {port}"}

        # Cancel any active monitor task
        task = self._monitor_tasks.pop(port, None)
        if task and not task.done():
            task.cancel()

        try:
            if conn.serial_obj and hasattr(conn.serial_obj, "close"):
                conn.serial_obj.close()
            conn.connected = False
            del self._connections[port]
            logger.info("mcu_disconnected", port=port)
            return {"success": True, "port": port}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def disconnect_all(self) -> int:
        """Disconnect from all ports. Returns count of closed connections."""
        ports = list(self._connections.keys())
        for port in ports:
            await self.disconnect(port)
        return len(ports)

    # ── Data I/O ───────────────────────────────────────────────────

    async def send(self, port: str, data: str | bytes) -> dict:
        """
        Send data to a connected MCU.
        Strings are encoded to UTF-8 with a newline appended.
        """
        conn = self._connections.get(port)
        if not conn or not conn.connected:
            return {"success": False, "error": f"Not connected to {port}"}

        try:
            if isinstance(data, str):
                payload = (data + "\n").encode("utf-8")
            else:
                payload = data

            conn.serial_obj.write(payload)
            conn.serial_obj.flush()
            conn.last_seen = time.time()
            logger.debug("mcu_send", port=port, bytes=len(payload))
            return {"success": True, "bytes_sent": len(payload)}
        except Exception as e:
            logger.error("mcu_send_failed", port=port, error=str(e))
            return {"success": False, "error": str(e)}

    async def receive(self, port: str, timeout: float = 1.0) -> Optional[str]:
        """Read a line from the MCU (blocking up to timeout)."""
        conn = self._connections.get(port)
        if not conn or not conn.connected:
            return None

        try:
            conn.serial_obj.timeout = timeout
            line = conn.serial_obj.readline().decode("utf-8", errors="replace").strip()
            if line:
                conn.last_seen = time.time()
            return line or None
        except Exception as e:
            logger.error("mcu_receive_failed", port=port, error=str(e))
            return None

    async def broadcast(self, data: str | bytes) -> dict:
        """Send the same data to ALL connected MCUs."""
        results: dict[str, dict] = {}
        for port in list(self._connections.keys()):
            results[port] = await self.send(port, data)
        sent_count = sum(1 for r in results.values() if r.get("success"))
        return {"total": len(results), "sent": sent_count, "results": results}

    # ── Monitor (continuous read) ──────────────────────────────────

    async def monitor(
        self,
        port: str,
        callback: Optional[Callable[[str, str], None]] = None,
    ) -> AsyncGenerator[str, None]:
        """
        Continuously read from a port. Yields each line.
        Optionally calls callback(port, line) for each line.
        """
        conn = self._connections.get(port)
        if not conn or not conn.connected:
            return

        logger.info("mcu_monitor_start", port=port)
        try:
            while conn.connected:
                line = await self.receive(port, timeout=0.1)
                if line:
                    if callback:
                        callback(port, line)
                    yield line
                else:
                    await asyncio.sleep(0.05)
        except asyncio.CancelledError:
            logger.info("mcu_monitor_stopped", port=port)
        except Exception as e:
            logger.error("mcu_monitor_error", port=port, error=str(e))

    def start_monitor(
        self,
        port: str,
        callback: Callable[[str, str], None],
    ) -> Optional[asyncio.Task]:
        """Start a background monitor task for a port."""
        if port in self._monitor_tasks:
            return self._monitor_tasks[port]

        async def _run():
            async for line in self.monitor(port, callback):
                pass  # callback handles each line

        task = asyncio.create_task(_run())
        self._monitor_tasks[port] = task
        return task

    # ── Status ─────────────────────────────────────────────────────

    def list_connections(self) -> list[dict]:
        """Return info about all active connections."""
        return [
            {
                "port": c.port,
                "baud": c.baud,
                "type": c.conn_type.value,
                "device": c.device_type,
                "label": c.label,
                "connected": c.connected,
                "last_seen": c.last_seen,
            }
            for c in self._connections.values()
        ]
