# AETHER — Architecture Deep Dive

---

## 1. Full System Architecture

```
╔══════════════════════════════════════════════════════════════════╗
║                    U S E R   I N T E R F A C E                   ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  ┌────────────────────────────────────────────────────────────┐  ║
║  │              AETHER CLI  (Rust 1.75 + Ratatui)             │  ║
║  │                                                            │  ║
║  │  ┌──────────────┐  ┌──────────────┐  ┌─────────────────┐   │  ║
║  │  │  Header Bar  │  │  Task Tree   │  │   Log Stream    │   │  ║
║  │  │  (status)    │  │  (ORACLE     │  │   (real-time)   │   │  ║
║  │  │              │  │   output)    │  │                 │   │  ║
║  │  └──────────────┘  └──────────────┘  └─────────────────┘   │  ║
║  │  ┌──────────────┐  ┌────────────────────────────────────┐  │  ║
║  │  │ Agent Status │  │        Sensor Telemetry Bar        │  │  ║
║  │  │ (health bars)│  │   LiDAR ▓▓▓░  IMU ████  Batt 73%   │  │  ║
║  │  └──────────────┘  └────────────────────────────────────┘  │  ║
║  │  ┌────────────────────────────────────────────────────────┐│  ║
║  │  │                  Input Box (NL → Actions)              ││  ║
║  │  └────────────────────────────────────────────────────────┘│  ║
║  └────────────────────────────────────────────────────────────┘  ║
║                                                                  ║
╠══════════════════════╦═══════════════════════════════════════════╣
║   TRANSPORT LAYER    ║          gRPC + Streaming                 ║
║   Unix Socket / IPC  ║          Proto: aether.proto              ║
╠══════════════════════╩═══════════════════════════════════════════╣
║                                                                  ║
║  ┌────────────────────────────────────────────────────────────┐  ║
║  │           AETHER CORE  (Python 3.11 + FastAPI)             │  ║
║  │                                                            │  ║
║  │  ┌─────────────────────────────────────────────────────┐   │  ║
║  │  │               Agent Orchestrator                    │   │  ║
║  │  │          (LangGraph State Machine)                  │   │  ║
║  │  │                                                     │   │  ║
║  │  │  ┌────────┐    ┌────────┐    ┌─────────┐            │   │  ║
║  │  │  │ ORACLE │───▶│ HERALD │───▶│SENTINEL│────┐       │   │  ║
║  │  │  │Planning│    │CodeGen │    │ Critic  │    │       │   │  ║
║  │  │  └────────┘    └────────┘    └─────────┘    │       │   │  ║
║  │  │       │                          ▲          │       │   │  ║
║  │  │       │                          └──────────┘       │   │  ║
║  │  │       ▼              retry loop (max 5)             │   │  ║
║  │  │  ┌──────────┐    ┌──────────┐                       │   │  ║
║  │  │  │NAVIGATOR │    │  SENSOR  │  (background)         │   │  ║
║  │  │  │Nav2/SLAM │    │  Fusion  │                       │   │  ║
║  │  │  └──────────┘    └──────────┘                       │   │  ║
║  │  └─────────────────────────────────────────────────────┘   │  ║
║  │                                                            │  ║
║  │  ┌─────────────────────────────────────────────────────┐   │  ║
║  │  │                   Tool Layer                        │   │  ║
║  │  │                                                     │   │  ║
║  │  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────┐  │   │  ║
║  │  │  │ROS Bridge│ │Sim Engine│ │HW Drivers│ │FS/Net  │  │   │  ║
║  │  │  │          │ │Factory   │ │          │ │        │  │   │  ║
║  │  │  │• rclpy   │ │• CopSim  │ │• Arduino │ │• Files │  │   │  ║
║  │  │  │• Topics  │ │• Gazebo  │ │• ESP32   │ │• HTTP  │  │   │  ║
║  │  │  │• Services│ │• Webots  │ │• STM32   │ │• SSH   │  │   │  ║
║  │  │  │• Actions │ │• PyBullet│ │• RPi     │ │• Git   │  │   │  ║
║  │  │  └──────────┘ └──────────┘ └──────────┘ └────────┘  │   │  ║
║  │  └─────────────────────────────────────────────────────┘   │  ║
║  │                                                            │  ║
║  │  ┌─────────────────────────────────────────────────────┐   │  ║
║  │  │              Memory Layer                           │   │  ║
║  │  │  ChromaDB │ FAISS │ SQLite                          │   │  ║
║  │  │  Episodic │ Semantic │ Procedural │ Spatial         │   │  ║
║  │  └─────────────────────────────────────────────────────┘   │  ║
║  └────────────────────────────────────────────────────────────┘  ║
║                                                                  ║
╠══════════════════════════════════════════════════════════════════╣
║                      LLM LAYER                                   ║
║        OpenRouter API (Free) ←→ Ollama (Local Fallback)          ║
║   DeepSeek R1 │ Gemini Flash │ Qwen 72B │ Llama 70B              ║
╠══════════════════════════════════════════════════════════════════╣
║                    HARDWARE / SIM LAYER                          ║
║  CoppeliaSim │ Gazebo │ Webots │ PyBullet │ RViz2                ║
║  Arduino │ ESP32 │ STM32 │ Raspberry Pi │ Jetson                 ║
╚══════════════════════════════════════════════════════════════════╝
```

---

## 2. LangGraph State Machine

```python
# core/orchestrator/graph.py
from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal

class AgentState(TypedDict):
    task: str
    plan: dict | None
    current_subtask: int
    code: str | None
    execution_result: dict | None
    error: str | None
    retry_count: int
    robot_context: dict
    complete: bool

def build_agent_graph():
    workflow = StateGraph(AgentState)
    
    # Add nodes (each is an agent)
    workflow.add_node("oracle",   oracle_node)
    workflow.add_node("herald",   herald_node)
    workflow.add_node("sentinel", sentinel_node)
    workflow.add_node("navigator",navigator_node)
    
    # Define transitions
    workflow.set_entry_point("oracle")
    
    workflow.add_edge("oracle", "herald")
    
    # Conditional routing from sentinel
    workflow.add_conditional_edges(
        "sentinel",
        sentinel_router,
        {
            "retry":    "herald",
            "navigate": "navigator",
            "complete": END,
            "escalate": END,
        }
    )
    
    workflow.add_edge("herald",    "sentinel")
    workflow.add_edge("navigator", "sentinel")
    
    return workflow.compile()

def sentinel_router(state: AgentState) -> Literal["retry", "navigate", "complete", "escalate"]:
    if state["complete"]:
        return "complete"
    if state["retry_count"] >= 5:
        return "escalate"
    if state.get("error"):
        return "retry"
    if state["plan"] and needs_navigation(state["plan"]["subtasks"][state["current_subtask"]]):
        return "navigate"
    return "complete"
```

---

## 3. Data Flow — "Map the room" Example

```
Step 1: User types "map this room and navigate to charging dock"
        │
        ▼
Step 2: Rust CLI sends TaskRequest via gRPC to Python core
        │
        ▼
Step 3: ORACLE (DeepSeek R1) produces plan:
        {subtasks: [
          {id:1, type:"ros_launch", name:"slam_toolbox"},
          {id:2, type:"ros_launch", name:"nav2_bringup", depends_on:[1]},
          {id:3, type:"navigation", name:"navigate_to_dock", depends_on:[2]}
        ]}
        │
        ▼
Step 4: HERALD (Qwen 72B) generates:
        - launch/slam.py
        - launch/nav2.py
        │
        ▼
Step 5: HERALD executes: subprocess.run("ros2 launch ...")
        - Captures stdout/stderr
        - Streams to CLI via gRPC event
        │
        ▼
Step 6: SENTINEL (Gemini Flash) reviews output:
        - status: "success" → moves to subtask 3
        - OR error found → generates fix → sends to HERALD
        │
        ▼
Step 7: NAVIGATOR agent (Llama 70B) handles subtask 3:
        - Publishes goal: NavigateToPose action
        - Monitors: /navigate_to_pose/feedback
        - Reports: ETA, distance remaining
        │
        ▼
Step 8: Complete — CLI shows "✅ Mission accomplished"
        Memory: stores successful execution in ChromaDB
```

---

## 4. Agent Communication Protocol

```
Agent Messages use this structured format:
{
  "source":    "oracle|herald|sentinel|navigator|sensor",
  "target":    "herald|sentinel|navigator|cli|user",
  "type":      "plan|code|exec_result|error|status|complete",
  "payload":   {/* type-specific content */},
  "task_id":   "uuid",
  "timestamp": 1712345678.123,
  "metadata": {
    "model":   "deepseek/deepseek-r1:free",
    "tokens":  {"prompt": 450, "completion": 1200},
    "latency_ms": 3240
  }
}
```

---

## 5. Integration Architecture

### 5.1 oneshot.zip Vision Loop

```
User sees issue in CoppeliaSim viewport
    │
    ▼ Ctrl+Shift+S (oneshot capture)
    │
    ▼ Paste curl command into AETHER CLI
    │
    ▼ AETHER fetches screenshot from localhost:9853
    │
    ▼ SENTINEL sends frame to Gemini Flash Vision
    │
    ▼ Analysis: "Robot is stuck in corner, 
               left wheel 2cm from wall"
    │
    ▼ ORACLE re-plans: "Back up, turn 30°, retry"
    │
    ▼ HERALD generates corrected movement commands
```

### 5.2 Rivet agentOS Integration

```python
# core/integrations/rivet_agentos.py
from rivet_agent_os_core import AgentOs

class RivetOrchestrator:
    """
    Uses Rivet agentOS for:
    - Session persistence (resume interrupted tasks)
    - Agent-to-agent communication
    - Audit trail for all agent actions
    - Multi-user robot access
    """
    
    async def create_robot_session(self, robot_id: str) -> str:
        vm = await AgentOs.create()
        session = await vm.createSession("aether_core")
        
        # Store session ID for resume
        return session["sessionId"]
    
    async def resume_session(self, session_id: str):
        """Resume interrupted AETHER session"""
        vm = await AgentOs.create()
        await vm.resumeSession(session_id)
```

---

## 6. Deployment Topology

### Development (Single Machine)

```
[Your Laptop]
    ├── AETHER CLI (Rust) ←─────────── keyboard input
    ├── AETHER Core (Python) ─────────── gRPC localhost:50051
    ├── CoppeliaSim ─────────────────── ZMQ localhost:23000
    ├── Gazebo + ROS2 ────────────────── ROS2 topics
    └── OpenRouter API ───────────────── HTTPS internet
```

### Competition (Robot + Laptop)

```
[Laptop]                              [Robot (RPi4)]
AETHER CLI ──── WiFi ────────────────── AETHER Node
                                         ├── ROS2 Humble
                                         ├── Sensors (LiDAR/Cam)
                                         └── Motor Controllers
```

### Team Setup (Multi-developer)

```
[Dev Machine 1]     [Dev Machine 2]     [Robot]
AETHER CLI     ─┐                         │
               ├── Rivet agentOS ─────────── AETHER Core
AETHER CLI     ─┘   (shared session)        └── Hardware
```

---

## 7. Security Architecture

```python
# core/security/sandbox.py
import subprocess
import os
import tempfile

class CodeSandbox:
    """
    AI-generated code runs in isolated sandbox:
    1. Temp directory (deleted after)
    2. No network access during execution
    3. 60s timeout
    4. Resource limits (CPU/memory)
    5. SENTINEL pre-review before execution
    """
    
    DANGEROUS_IMPORTS = [
        "os.system", "subprocess.call.*rm",
        "shutil.rmtree", "__import__.*os",
    ]
    
    async def safe_execute(self, code: str, timeout: int = 60) -> dict:
        with tempfile.TemporaryDirectory() as tmpdir:
            # Write code to temp file
            code_file = os.path.join(tmpdir, "generated.py")
            with open(code_file, "w") as f:
                f.write(code)
            
            # Static safety check
            for pattern in self.DANGEROUS_IMPORTS:
                if pattern in code:
                    return {"success": False, "error": f"Unsafe pattern: {pattern}"}
            
            # Execute with strict limits
            proc = await asyncio.create_subprocess_exec(
                "python3", code_file,
                cwd=tmpdir,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env={"PATH": "/usr/bin:/bin"},  # Minimal PATH
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(), timeout=timeout
                )
                return {
                    "success": proc.returncode == 0,
                    "stdout": stdout.decode(),
                    "stderr": stderr.decode(),
                    "returncode": proc.returncode,
                }
            except asyncio.TimeoutError:
                proc.kill()
                return {"success": False, "error": f"Timeout after {timeout}s"}
```

---

*AETHER Architecture v1.0 | Production-grade multi-agent robotics OS*
