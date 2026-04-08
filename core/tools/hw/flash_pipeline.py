# core/tools/hw/flash_pipeline.py
"""Universal hardware flash pipeline."""

import asyncio
from pathlib import Path
import structlog

logger = structlog.get_logger()


class HardwareFlashPipeline:
    """
    Universal hardware flash pipeline.
    Supports: Arduino, ESP32, STM32, Raspberry Pi, RP2040.
    """

    FLASH_COMMANDS = {
        "arduino_uno":  'avrdude -p m328p -c arduino -P {port} -b 115200 -U flash:w:{hex}:i',
        "arduino_mega": 'avrdude -p m2560 -c wiring -P {port} -b 115200 -U flash:w:{hex}:i',
        "arduino_nano": 'avrdude -p m328p -c arduino -P {port} -b 57600 -U flash:w:{hex}:i',
        "esp32":        'esptool.py --chip esp32 --port {port} --baud 921600 write_flash -z 0x1000 {bin}',
        "esp8266":      'esptool.py --chip esp8266 --port {port} --baud 460800 write_flash 0x00000 {bin}',
        "stm32":        'st-flash write {bin} 0x8000000',
        "rp2040":       'picotool load -f {uf2}',
    }

    async def flash(self, platform: str, port: str, firmware_path: Path) -> bool:
        """Flash firmware to target hardware."""
        cmd_template = self.FLASH_COMMANDS.get(platform)
        if not cmd_template:
            raise ValueError(f"Unsupported platform: {platform}")

        cmd = cmd_template.format(
            port=port, hex=firmware_path, bin=firmware_path, uf2=firmware_path
        )
        logger.info("flash_start", platform=platform, port=port)

        proc = await asyncio.create_subprocess_shell(
            cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()

        if proc.returncode == 0:
            logger.info("flash_success", platform=platform)
            return True
        else:
            logger.error("flash_failed", stderr=stderr.decode())
            return False

    async def monitor_serial(self, port: str, baud: int = 115200):
        """Stream serial output to AETHER log panel."""
        import serial
        ser = serial.Serial(port, baud, timeout=1)
        try:
            while True:
                if ser.in_waiting:
                    line = ser.readline().decode("utf-8", errors="replace").strip()
                    yield f"[SERIAL] {line}"
                await asyncio.sleep(0.01)
        finally:
            ser.close()
