# core/tools/sim/webots_adapter.py
"""Webots adapter — controller API for Webots R2023b+."""

import numpy as np
from .base import SimulatorAdapter, SensorData


class WebotsAdapter(SimulatorAdapter):
    """Webots control via Robot/Supervisor API.

    Webots uses a different paradigm than CoppeliaSim/Gazebo:
    scenes are loaded via CLI args, and the controller runs inside
    Webots' process. This adapter wraps the controller API.
    """

    def __init__(self, time_step: int = 64):
        self.time_step = time_step
        self.robot = None
        self.motors = {}
        self.sensors = {}
        self._camera = None
        self._lidar = None
        self._gps = None
        self._imu = None

    async def connect(self):
        """Initialize the Webots Robot instance and enable devices."""
        try:
            from controller import Robot
            self.robot = Robot()
            self._discover_devices()
            return True
        except ImportError:
            return False

    def _discover_devices(self):
        """Auto-discover motors, sensors, cameras from Webots device list."""
        if not self.robot:
            return

        num_devices = self.robot.getNumberOfDevices()
        for i in range(num_devices):
            device = self.robot.getDeviceByIndex(i)
            name = device.getName()
            node_type = device.getNodeType()

            # Motors
            from controller import Node
            if node_type == Node.ROTATIONAL_MOTOR or node_type == Node.LINEAR_MOTOR:
                self.motors[name] = device
            # Position sensors
            elif node_type == Node.POSITION_SENSOR:
                device.enable(self.time_step)
                self.sensors[name] = device
            # Distance sensors
            elif node_type == Node.DISTANCE_SENSOR:
                device.enable(self.time_step)
                self.sensors[name] = device
            # Camera
            elif node_type == Node.CAMERA:
                device.enable(self.time_step)
                self._camera = device
                self.sensors[name] = device
            # Lidar
            elif node_type == Node.LIDAR:
                device.enable(self.time_step)
                device.enablePointCloud()
                self._lidar = device
                self.sensors[name] = device
            # GPS
            elif node_type == Node.GPS:
                device.enable(self.time_step)
                self._gps = device
                self.sensors[name] = device
            # IMU / InertialUnit
            elif node_type == Node.INERTIAL_UNIT:
                device.enable(self.time_step)
                self._imu = device
                self.sensors[name] = device

    async def load_scene(self, scene: str):
        """Webots loads worlds via CLI, not at runtime.

        Usage: webots --mode=realtime path/to/world.wbt
        """
        pass

    async def step(self, dt: float = None):
        """Advance simulation by one time step."""
        if self.robot:
            self.robot.step(self.time_step)

    async def get_sensor(self, name: str) -> SensorData:
        """Get reading from a named sensor."""
        if name == "position" and self._gps:
            values = list(self._gps.getValues())
            return SensorData(values=values)

        if name == "orientation" and self._imu:
            values = list(self._imu.getRollPitchYaw())
            return SensorData(values=values)

        if name == "lidar" and self._lidar:
            ranges = list(self._lidar.getRangeImage())
            return SensorData(distances=ranges)

        if name in self.sensors:
            device = self.sensors[name]
            try:
                val = device.getValue()
                return SensorData(values=[val])
            except AttributeError:
                return SensorData()

        return SensorData()

    async def set_actuator(self, name: str, value: float):
        """Set motor velocity or position."""
        if name in self.motors:
            motor = self.motors[name]
            # Default to velocity mode
            motor.setPosition(float('inf'))
            motor.setVelocity(value)

    async def set_motor_position(self, name: str, position: float):
        """Set motor to a specific position (for arms)."""
        if name in self.motors:
            self.motors[name].setPosition(position)

    async def reset(self):
        """Reset the simulation using Supervisor API if available."""
        if self.robot:
            try:
                from controller import Supervisor
                if isinstance(self.robot, Supervisor):
                    self.robot.simulationReset()
            except (ImportError, AttributeError):
                pass

    async def get_camera_frame(self, name: str = "camera") -> np.ndarray:
        """Get the current camera frame as a numpy array."""
        if self._camera:
            width = self._camera.getWidth()
            height = self._camera.getHeight()
            image = self._camera.getImage()
            if image:
                # Webots returns BGRA format
                arr = np.frombuffer(image, dtype=np.uint8).reshape(height, width, 4)
                return arr[:, :, :3]  # Drop alpha, keep BGR
        return np.zeros((480, 640, 3), dtype=np.uint8)

    async def set_velocity(self, left: float, right: float):
        """Set differential drive motor velocities."""
        # Common motor names for Webots diff-drive robots
        left_names = ["left wheel motor", "left_motor", "motor_left"]
        right_names = ["right wheel motor", "right_motor", "motor_right"]

        for name in left_names:
            if name in self.motors:
                self.motors[name].setPosition(float('inf'))
                self.motors[name].setVelocity(left)
                break

        for name in right_names:
            if name in self.motors:
                self.motors[name].setPosition(float('inf'))
                self.motors[name].setVelocity(right)
                break

    async def disconnect(self):
        """Clean up Webots resources."""
        # Webots cleanup is handled by the process lifecycle
        self.robot = None
        self.motors.clear()
        self.sensors.clear()
