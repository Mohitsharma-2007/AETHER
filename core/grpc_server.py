# core/grpc_server.py
"""AETHER gRPC server — implements the AetherCore service defined in aether.proto."""

import asyncio
import json
import time
import traceback
from typing import AsyncIterator, Dict, Set

import grpc
from grpc import aio as grpc_aio
import structlog

from core.grpc_gen import aether_pb2
from core.grpc_gen import aether_pb2_grpc

logger = structlog.get_logger()

# ──────────── Agent Registry ────────────
# Matches the 10-agent roster from core/api/server.py
AGENT_NAMES = [
    "ORACLE",
    "HERALD",
    "SENTINEL",
    "NAVIGATOR",
    "SENSOR",
    "COMPILER",
    "DEBUGGER",
    "VISION",
    "DEPLOYER",
    "MEMORY",
]

AGENT_ROLES = {
    "ORACLE":    "Task Planner & Decomposer",
    "HERALD":    "Code Generator (ROS2/Firmware)",
    "SENTINEL":  "Safety Critic & Validator",
    "NAVIGATOR": "Nav2 Path Planning",
    "SENSOR":    "Sensor Fusion & Anomaly",
    "COMPILER":  "Build & Compile Pipeline",
    "DEBUGGER":  "Error Trace & Fix",
    "VISION":    "Camera/CV/YOLO Pipeline",
    "DEPLOYER":  "Flash/Upload/OTA Deploy",
    "MEMORY":    "ChromaDB Long-term Memory",
}


def _now_ms() -> int:
    """Current time in milliseconds."""
    return int(time.time() * 1000)


def _make_event(
    task_id: str,
    agent: str,
    event_type: str,
    payload: str | dict,
    log_level: str = "info",
) -> aether_pb2.TaskEvent:
    """Build a TaskEvent protobuf message."""
    if isinstance(payload, dict):
        payload = json.dumps(payload)
    return aether_pb2.TaskEvent(
        task_id=task_id,
        agent=agent,
        event_type=event_type,
        payload=payload,
        timestamp_ms=_now_ms(),
        log_level=log_level,
    )


class AetherCoreServicer(aether_pb2_grpc.AetherCoreServicer):
    """Full implementation of the AetherCore gRPC service.

    Wraps the LangGraph orchestrator pipeline and exposes it as a
    streaming gRPC endpoint, alongside status, sensor, and cancel RPCs.
    """

    def __init__(self):
        # Track running tasks so CancelTask can interrupt them
        self._cancelled: Set[str] = set()
        # Agent status map: agent_name -> {status, progress, current_task}
        self._agent_status: Dict[str, dict] = {
            name: {"status": "idle", "progress": 0.0, "current_task": ""}
            for name in AGENT_NAMES
        }

    # ────────── helpers ──────────

    def _set_agent(self, name: str, status: str, progress: float, task: str):
        name_upper = name.upper()
        if name_upper in self._agent_status:
            self._agent_status[name_upper] = {
                "status": status,
                "progress": progress,
                "current_task": task,
            }

    def _reset_agents(self):
        for name in AGENT_NAMES:
            self._agent_status[name] = {
                "status": "idle",
                "progress": 0.0,
                "current_task": "",
            }

    # ────────── SubmitTask (server-streaming) ──────────

    async def SubmitTask(
        self,
        request: aether_pb2.TaskRequest,
        context: grpc.aio.ServicerContext,
    ) -> AsyncIterator[aether_pb2.TaskEvent]:
        """Run the multi-agent pipeline, yielding events for each step."""
        task_id = request.task_id or "unknown"
        description = request.description
        robot_type = request.robot_type or "generic"
        simulator = request.simulator or "none"
        sensors = list(request.sensors) if request.sensors else []

        logger.info(
            "grpc.submit_task",
            task_id=task_id,
            description=description[:120],
            robot_type=robot_type,
        )

        # Yield an acknowledgement event
        yield _make_event(task_id, "system", "ack", {
            "message": "Task accepted",
            "robot_type": robot_type,
            "simulator": simulator,
            "sensors": sensors,
        })

        # Build initial state for the LangGraph pipeline
        robot_context = {
            "robot_type": robot_type,
            "simulator": simulator,
            "sensors": sensors,
        }

        try:
            from core.orchestrator.graph import build_agent_graph, AgentState

            graph = build_agent_graph()

            initial_state: AgentState = {
                "task": description,
                "plan": None,
                "current_subtask": 0,
                "code": None,
                "code_path": None,
                "execution_result": None,
                "error": None,
                "retry_count": 0,
                "robot_context": robot_context,
                "complete": False,
                "user_message": None,
            }

            # Stream through each node in the graph
            async for event in graph.astream(initial_state):
                # Check for cancellation
                if task_id in self._cancelled:
                    self._cancelled.discard(task_id)
                    self._reset_agents()
                    yield _make_event(
                        task_id, "system", "cancelled",
                        {"message": "Task cancelled by user"},
                        log_level="warn",
                    )
                    return

                # event is a dict keyed by node name -> state snapshot
                for node_name, state_snapshot in event.items():
                    agent_name = node_name.upper()
                    self._set_agent(agent_name, "executing", 0.5, task_id)

                    # Determine event_type from state
                    event_type = "exec"
                    if node_name == "oracle":
                        event_type = "plan"
                    elif state_snapshot.get("error"):
                        event_type = "error"
                    elif state_snapshot.get("code"):
                        event_type = "code"

                    payload = {
                        "user_message": state_snapshot.get("user_message", ""),
                        "subtask_index": state_snapshot.get("current_subtask", 0),
                        "has_error": bool(state_snapshot.get("error")),
                        "retry_count": state_snapshot.get("retry_count", 0),
                        "complete": state_snapshot.get("complete", False),
                    }

                    # Include plan summary for oracle
                    if node_name == "oracle" and state_snapshot.get("plan"):
                        plan = state_snapshot["plan"]
                        payload["plan_summary"] = {
                            "total_subtasks": len(plan.get("subtasks", [])),
                            "subtask_types": [
                                s.get("type", "unknown")
                                for s in plan.get("subtasks", [])
                            ],
                        }

                    # Include code snippet for herald
                    if node_name == "herald" and state_snapshot.get("code"):
                        code = state_snapshot["code"]
                        payload["code_preview"] = code[:500] if len(code) > 500 else code

                    # Include error details
                    if state_snapshot.get("error"):
                        payload["error_detail"] = state_snapshot["error"]

                    log_level = "error" if state_snapshot.get("error") else "info"

                    yield _make_event(
                        task_id, agent_name, event_type,
                        payload, log_level=log_level,
                    )

                    # Mark agent idle after its turn
                    self._set_agent(agent_name, "idle", 1.0 if not state_snapshot.get("error") else 0.0, "")

            # Pipeline complete
            self._reset_agents()
            yield _make_event(task_id, "system", "complete", {
                "message": "Pipeline finished",
            })

        except Exception as exc:
            logger.error("grpc.submit_task.error", task_id=task_id, error=str(exc))
            self._reset_agents()
            yield _make_event(
                task_id, "system", "error",
                {
                    "message": f"Pipeline error: {exc}",
                    "traceback": traceback.format_exc(),
                },
                log_level="error",
            )

    # ────────── GetAgentStatus (unary) ──────────

    async def GetAgentStatus(
        self,
        request: aether_pb2.Empty,
        context: grpc.aio.ServicerContext,
    ) -> aether_pb2.AgentStatusResponse:
        """Return current status of all 10 agents."""
        agents = []
        for name in AGENT_NAMES:
            info = self._agent_status.get(name, {})
            agents.append(
                aether_pb2.AgentStatusResponse.AgentInfo(
                    name=name,
                    status=info.get("status", "idle"),
                    progress=info.get("progress", 0.0),
                    current_task=info.get("current_task", ""),
                )
            )
        return aether_pb2.AgentStatusResponse(agents=agents)

    # ────────── GetSensorData (unary) ──────────

    async def GetSensorData(
        self,
        request: aether_pb2.SensorRequest,
        context: grpc.aio.ServicerContext,
    ) -> aether_pb2.SensorData:
        """Return mock sensor data.

        In production this would bridge to ROS2 topics or CoppeliaSim
        remote API. For now, return synthetic data so the Rust CLI can
        exercise the RPC without a live simulator.
        """
        sensor_name = request.sensor_name or "unknown"
        logger.info("grpc.get_sensor_data", sensor=sensor_name)

        # Generate mock data based on sensor type
        mock_payloads = {
            "lidar": {
                "type": "lidar",
                "ranges": [1.5, 2.0, 3.1, 0.8, 1.2],
                "angle_min": -3.14,
                "angle_max": 3.14,
                "range_max": 10.0,
            },
            "camera": {
                "type": "camera",
                "width": 640,
                "height": 480,
                "encoding": "rgb8",
                "frame_id": "camera_link",
            },
            "imu": {
                "type": "imu",
                "orientation": {"x": 0.0, "y": 0.0, "z": 0.0, "w": 1.0},
                "angular_velocity": {"x": 0.01, "y": 0.0, "z": 0.02},
                "linear_acceleration": {"x": 0.0, "y": 0.0, "z": 9.81},
            },
            "encoder": {
                "type": "encoder",
                "left_ticks": 1024,
                "right_ticks": 1030,
                "ticks_per_rev": 4096,
            },
        }

        payload = mock_payloads.get(
            sensor_name.lower(),
            {"type": sensor_name, "status": "no_data", "note": "Sensor not connected"},
        )
        data_bytes = json.dumps(payload).encode("utf-8")

        return aether_pb2.SensorData(
            sensor_type=sensor_name,
            data=data_bytes,
            timestamp_ms=_now_ms(),
        )

    # ────────── CancelTask (unary) ──────────

    async def CancelTask(
        self,
        request: aether_pb2.CancelRequest,
        context: grpc.aio.ServicerContext,
    ) -> aether_pb2.AckResponse:
        """Set a cancellation flag so SubmitTask can break out."""
        task_id = request.task_id
        logger.info("grpc.cancel_task", task_id=task_id)

        self._cancelled.add(task_id)
        return aether_pb2.AckResponse(
            success=True,
            message=f"Cancellation requested for task {task_id}",
        )


# ──────────── Server Bootstrap ────────────

async def serve(port: int = 50051) -> grpc_aio.Server:
    """Create, configure, and start the async gRPC server.

    Returns the server instance so callers (e.g. launch.py) can
    await server.wait_for_termination() or stop it gracefully.
    """
    server = grpc_aio.server()
    servicer = AetherCoreServicer()
    aether_pb2_grpc.add_AetherCoreServicer_to_server(servicer, server)

    listen_addr = f"0.0.0.0:{port}"
    server.add_insecure_port(listen_addr)

    await server.start()
    logger.info("grpc.server.started", address=listen_addr)
    return server


async def serve_standalone(port: int = 50051):
    """Run the gRPC server as a standalone process (blocking)."""
    server = await serve(port)
    try:
        await server.wait_for_termination()
    except KeyboardInterrupt:
        logger.info("grpc.server.stopping")
        await server.stop(grace=5)


if __name__ == "__main__":
    asyncio.run(serve_standalone())
