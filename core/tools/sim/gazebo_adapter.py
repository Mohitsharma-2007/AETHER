# core/tools/sim/gazebo_adapter.py
"""Gazebo Harmonic adapter — ROS2 topic/service interface."""

import asyncio
import numpy as np
from .base import SimulatorAdapter, SensorData


class GazeboAdapter(SimulatorAdapter):
    """Gazebo control via ROS2 topics. Requires rclpy."""

    def __init__(self):
        self.node = None
        self.lidar_data = None
        self.odom_data = None

    async def connect(self):
        import rclpy
        from rclpy.node import Node
        rclpy.init()
        self.node = Node("aether_gazebo")

    async def load_scene(self, scene: str):
        import subprocess
        subprocess.Popen(["ros2", "launch", "gazebo_ros", "gazebo.launch.py",
                         f"world:={scene}"])

    async def step(self, dt: float = 0.1):
        import rclpy
        rclpy.spin_once(self.node, timeout_sec=dt)

    async def get_sensor(self, name: str) -> SensorData:
        return SensorData(distances=list(self.lidar_data or []))

    async def set_actuator(self, name: str, value: float):
        from geometry_msgs.msg import Twist
        pub = self.node.create_publisher(Twist, "/cmd_vel", 10)
        msg = Twist()
        msg.linear.x = value
        pub.publish(msg)

    async def reset(self):
        """Reset Gazebo world via ROS2 service call."""
        if self.node:
            try:
                from std_srvs.srv import Empty
                client = self.node.create_client(Empty, "/reset_world")
                if client.wait_for_service(timeout_sec=2.0):
                    await asyncio.coroutine(lambda: client.call_async(Empty.Request()))()
            except Exception:
                # Fallback: kill and relaunch Gazebo
                import subprocess
                subprocess.run(["pkill", "-f", "gzserver"], capture_output=True)

    async def get_camera_frame(self, name: str = "camera") -> np.ndarray:
        """Get camera frame from Gazebo via ROS2 image topic."""
        if self.node and hasattr(self, '_last_image') and self._last_image is not None:
            return self._last_image
        return np.zeros((480, 640, 3), dtype=np.uint8)

    async def subscribe_camera(self, topic: str = "/camera/image_raw"):
        """Subscribe to a camera topic and cache the latest frame."""
        if self.node:
            from sensor_msgs.msg import Image
            self._last_image = None
            def _cb(msg):
                self._last_image = np.frombuffer(msg.data, dtype=np.uint8).reshape(
                    msg.height, msg.width, -1
                )
            self.node.create_subscription(Image, topic, _cb, 10)

    async def subscribe_lidar(self, topic: str = "/scan"):
        """Subscribe to a LiDAR topic and cache the latest scan."""
        if self.node:
            from sensor_msgs.msg import LaserScan
            def _cb(msg):
                self.lidar_data = msg.ranges
            self.node.create_subscription(LaserScan, topic, _cb, 10)

    async def subscribe_odom(self, topic: str = "/odom"):
        """Subscribe to odometry topic."""
        if self.node:
            from nav_msgs.msg import Odometry
            def _cb(msg):
                self.odom_data = {
                    "x": msg.pose.pose.position.x,
                    "y": msg.pose.pose.position.y,
                    "z": msg.pose.pose.position.z,
                }
            self.node.create_subscription(Odometry, topic, _cb, 10)

    async def publish_velocity(self, linear: float = 0.0, angular: float = 0.0):
        """Publish a Twist command to /cmd_vel."""
        if self.node:
            from geometry_msgs.msg import Twist
            pub = self.node.create_publisher(Twist, "/cmd_vel", 10)
            msg = Twist()
            msg.linear.x = linear
            msg.angular.z = angular
            pub.publish(msg)

    async def spawn_model(self, model_name: str, model_xml: str, x: float = 0, y: float = 0, z: float = 0.5):
        """Spawn a model in Gazebo via the SpawnEntity service."""
        if self.node:
            try:
                from gazebo_msgs.srv import SpawnEntity
                client = self.node.create_client(SpawnEntity, "/spawn_entity")
                if client.wait_for_service(timeout_sec=3.0):
                    request = SpawnEntity.Request()
                    request.name = model_name
                    request.xml = model_xml
                    request.initial_pose.position.x = x
                    request.initial_pose.position.y = y
                    request.initial_pose.position.z = z
                    future = client.call_async(request)
                    import rclpy
                    rclpy.spin_until_future_complete(self.node, future, timeout_sec=5.0)
                    return future.result()
            except Exception as e:
                return {"error": str(e)}

    @property
    def world(self):
        return getattr(self, '_world_name', 'turtlebot3_world')

    @world.setter
    def world(self, name: str):
        self._world_name = name

    @property
    def world_name(self):
        return self.world

    async def disconnect(self):
        if self.node:
            self.node.destroy_node()
            try:
                import rclpy
                rclpy.shutdown()
            except Exception:
                pass
