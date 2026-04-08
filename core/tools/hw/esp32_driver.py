# core/tools/hw/esp32_driver.py
"""ESP32 flash driver using esptool."""

import asyncio
import structlog

logger = structlog.get_logger()


class ESP32Driver:
    """ESP32/ESP8266 flash driver."""

    async def flash(self, bin_path: str, port: str, chip: str = "esp32") -> bool:
        cmd = [
            "esptool.py",
            "--chip", chip,
            "--port", port,
            "--baud", "921600",
            "--before", "default_reset",
            "--after", "hard_reset",
            "write_flash", "-z",
            "--flash_mode", "dio",
            "--flash_freq", "80m",
            "--flash_size", "detect",
            "0x10000", bin_path,
        ]
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()
        success = proc.returncode == 0
        if success:
            logger.info("esp32_flash_success", chip=chip)
        else:
            logger.error("esp32_flash_failed", stderr=stderr.decode())
        return success
