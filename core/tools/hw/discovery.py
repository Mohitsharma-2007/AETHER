# core/tools/hw/discovery.py
"""Hardware auto-discovery — serial ports + mDNS network scan."""

import subprocess
import serial.tools.list_ports
import structlog

logger = structlog.get_logger()


class HardwareDiscovery:
    """Automatically discovers connected hardware."""

    KNOWN_DEVICES = {
        "Arduino LLC":           {"type": "arduino", "boards": ["uno", "mega", "nano"]},
        "Silicon Laboratories":  {"type": "esp",     "boards": ["esp32", "esp8266"]},
        "STMicroelectronics":    {"type": "stm32",   "boards": ["f4", "f1", "f7"]},
        "Raspberry Pi":          {"type": "rpi",     "boards": ["pi4", "pi5"]},
        "CH340":                 {"type": "generic",  "boards": ["nano_clone", "esp_clone"]},
    }

    async def scan(self) -> list[dict]:
        """Scan serial ports and network for connected hardware."""
        devices = []

        for port in serial.tools.list_ports.comports():
            device_info = {
                "port": port.device,
                "description": port.description,
                "hwid": port.hwid,
                "manufacturer": port.manufacturer or "Unknown",
                "type": "unknown",
            }
            for vendor, info in self.KNOWN_DEVICES.items():
                if vendor.lower() in (port.description or "").lower():
                    device_info["type"] = info["type"]
                    break
            devices.append(device_info)

        # Network discovery
        rpis = await self._find_rpi_on_network()
        devices.extend(rpis)

        logger.info("hardware_scan_complete", count=len(devices))
        return devices

    async def _find_rpi_on_network(self) -> list[dict]:
        """mDNS discovery for Raspberry Pi."""
        try:
            result = subprocess.run(
                ["avahi-browse", "-t", "_ssh._tcp", "-r"],
                capture_output=True, text=True, timeout=3,
            )
            rpis = []
            for line in result.stdout.split("\n"):
                if "raspberrypi" in line.lower():
                    rpis.append({"type": "rpi", "host": "raspberrypi.local", "port": "ssh"})
            return rpis
        except Exception:
            return []
