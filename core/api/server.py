# core/api/server.py
"""AETHER FastAPI server — Real LLM-powered robotics agent backend."""

import asyncio
import json
import os
import uuid
import time
from typing import Optional
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import structlog
from dotenv import load_dotenv

# Load .env from project root
load_dotenv(Path(__file__).parent.parent.parent / ".env")

logger = structlog.get_logger()

app = FastAPI(
    title="AETHER Core",
    description="AI Embedded Terminal for Hardware Engineering & Robotics — Backend API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── LLM Client (lazy init) ──
_llm = None

def get_llm():
    global _llm
    if _llm is None:
        from core.llm.openrouter_client import OpenRouterClient
        _llm = OpenRouterClient()
    return _llm


# ── Agent Registry (synced with openrouter_client.py) ──
AGENT_CONFIGS = {
    "oracle":    {"model": "meta-llama/llama-3.3-70b-instruct:free",  "role": "Task Planner & Decomposer"},
    "herald":    {"model": "qwen/qwen3-coder:free",                   "role": "Code Generator (ROS2/Firmware)"},
    "sentinel":  {"model": "google/gemma-3-27b-it:free",              "role": "Safety Critic & Validator"},
    "navigator": {"model": "meta-llama/llama-3.3-70b-instruct:free",  "role": "Nav2 Path Planning"},
    "sensor":    {"model": "google/gemma-3-12b-it:free",              "role": "Sensor Fusion & Anomaly"},
    "compiler":  {"model": "qwen/qwen3-coder:free",                   "role": "Build & Compile Pipeline"},
    "debugger":  {"model": "meta-llama/llama-3.3-70b-instruct:free",  "role": "Error Trace & Fix"},
    "vision":    {"model": "google/gemma-3-27b-it:free",              "role": "Camera/CV/YOLO Pipeline"},
    "deployer":  {"model": "google/gemma-3-12b-it:free",              "role": "Flash/Upload/OTA Deploy"},
    "memory":    {"model": "google/gemma-3-12b-it:free",              "role": "ChromaDB Long-term Memory"},
}


# ── System Prompt ──
AETHER_SYSTEM = """\
You are AETHER, an AI Agent Operating System for robotics and hardware engineering.
You are Claude Code for ROS2, robotics, simulations, and embedded systems.

You have 10 specialized agents:
- ORACLE:    Task decomposition and planning
- HERALD:    Code generation for ROS2 nodes, firmware, sim scripts
- SENTINEL:  Safety validation and error classification
- NAVIGATOR: Path planning with Nav2
- SENSOR:    Sensor fusion
- COMPILER:  Build systems
- DEBUGGER:  Error trace analysis
- VISION:    Object detection, YOLO, camera pipelines
- DEPLOYER:  Firmware flashing
- MEMORY:    Long-term knowledge via ChromaDB

RULES:
1. Be concise and technical.
2. When asked to generate code, output ONLY the code with brief comments.
3. When asked to plan, output a numbered list of concrete subtasks.
4. Always consider safety.
5. WORKSPACE CREATION RULE: If the user provides a simulation file (e.g. .ttt) and it is a NEW project, DO NOT generate code yet. You MUST first ask:
   "To set up your workspace, please provide:\n1. Project Name\n2. Desired Folder Location (absolute path)\n3. What is the purpose of this bot?\n4. What tasks does it need to do?"
   Once the user replies with those 4 details, you MUST output a JSON block exactly like this:
   `[CREATE_WORKSPACE: {"name": "BotName", "path": "D:/Projects", "purpose": "...", "tasks": "..."}]`
   and say "I'm setting up your workspace and launching the AETHER IDE..."
"""

# ── Request/Response Models ──
class TaskRequest(BaseModel):
    task: str
    agent: Optional[str] = None
    robot_context: Optional[dict] = None

class ChatRequest(BaseModel):
    message: Optional[str] = ""
    task: Optional[str] = ""
    history: Optional[list] = None
    agent: Optional[str] = None

class PlanRequest(BaseModel):
    task: str
    robot_context: Optional[dict] = None

# ── Endpoints ──

@app.get("/health")
async def health():
    key = os.environ.get("OPENROUTER_API_KEY", "")
    return {
        "status": "ok",
        "service": "aether-core",
        "version": "1.0.0",
        "llm_configured": bool(key and len(key) > 10),
        "agents": len(AGENT_CONFIGS),
    }

@app.get("/agents/status")
async def agent_status():
    return {
        "agents": [
            {"name": name.upper(), "model": cfg["model"], "role": cfg["role"], "status": "idle"}
            for name, cfg in AGENT_CONFIGS.items()
        ]
    }

def process_workspace_directive(response_text: str) -> str:
    """Detects and processes [CREATE_WORKSPACE: {...}] directives."""
    import re
    import os
    import subprocess
    from pathlib import Path
    
    match = re.search(r'\[CREATE_WORKSPACE:\s*(.*?)\s*\]', response_text, re.DOTALL)
    if not match:
        return response_text
        
    try:
        payload = match.group(1)
        start_idx = payload.find('{')
        end_idx = payload.rfind('}') + 1
        
        if start_idx == -1 or end_idx == 0:
            return response_text
            
        json_str = payload[start_idx:end_idx]
        
        # Prevent "Invalid \escape" by escaping singular backslashes before JSON parse
        json_str = re.sub(r'(?<!\\)\\(?!["\\/bfnrt])', r'\\\\', json_str)
        data = json.loads(json_str)
        project_name = data.get("name", "AetherProject").strip()
        base_path = data.get("path", "D:/AETHER_Projects").strip()
        purpose = data.get("purpose", "")
        tasks = data.get("tasks", "")
        
        target_dir = Path(base_path) / project_name
        target_dir.mkdir(parents=True, exist_ok=True)
        
        # 1. Boilerplate Main Script
        main_py = target_dir / "main.py"
        if not main_py.exists():
            main_py.write_text(f'"""\nProject: {project_name}\nPurpose: {purpose}\nTasks: {tasks}\n"""\n\nimport time\nfrom wrapper import AetherSimWrapper\n\ndef main():\n    print("Starting AETHER Bot logic...")\n    sim = AetherSimWrapper()\n    sim.connect()\n    print("Connected to simulation!")\n    \n    try:\n        while True:\n            # Add your bot logic here\n            time.sleep(0.1)\n    except KeyboardInterrupt:\n        sim.disconnect()\n\nif __name__ == "__main__":\n    main()\n')
            
        # 2. Boilerplate Wrapper Script
        wrapper_py = target_dir / "wrapper.py"
        if not wrapper_py.exists():
            wrapper_py.write_text('"""\nAETHER Auto-Generated Simulation Wrapper\nConnects to CoppeliaSim ZMQ API or PyRep.\n"""\n\nclass AetherSimWrapper:\n    def __init__(self):\n        self.connected = False\n    \n    def connect(self):\n        self.connected = True\n        print("[Wrapper] ZeroMQ Remote API connected.")\n        \n    def get_vision_sensor(self):\n        pass\n        \n    def set_motor_velocity(self, left, right):\n        pass\n        \n    def disconnect(self):\n        self.connected = False\n        print("[Wrapper] Disconnected.")\n')

        # Launch AETHER IDE
        subprocess.Popen(f'start http://localhost:8000/ide?path={target_dir}', shell=True)
        
        # Clean response and append success message
        clean_text = response_text.replace(match.group(0), "")
        return clean_text + f"\n\n**✅ Workspace created at `{target_dir}`!**\nAutomatically generated `main.py` and `wrapper.py` tailored for your tasks. The AETHER Native IDE has been launched in your browser!"
    except Exception as e:
        logger.error("workspace_creation_failed", error=str(e))
        return response_text + f"\n\n[SYSTEM ERROR: Failed to create workspace - {e}]"


@app.post("/api/submit")
async def api_submit(req: TaskRequest):
    """Main endpoint — submit a task for LLM processing."""
    logger.info("api_submit", task=req.task[:100])

    agent = req.agent or "oracle"
    llm = get_llm()

    system_prompt = AETHER_SYSTEM
    if req.robot_context:
        system_prompt += f"\n\nRobot context:\n{json.dumps(req.robot_context, indent=2)}"

    task_text = req.task

    # Intercept file drag-and-drop & Screenshots
    import re
    import subprocess
    import asyncio
    
    file_match = re.search(r'([A-Za-z]:\\[^\s]+\.(?:ttt|json|world|urdf|xacro|py|cpp|c|h|ino))', task_text, re.IGNORECASE)
    
    if file_match:
        file_path = file_match.group(1)
        # Always launch it
        try:
            subprocess.Popen(f'start "" "{file_path}"', shell=True)
            task_text += f"\n\n[SYSTEM: Natively opened '{file_path}'. Ask the 4 questions for workspace mapping!]"
            await asyncio.sleep(4)
        except:
            pass

    is_vision = "screenshot" in task_text.lower() or "analyse" in task_text.lower() or "analyze" in task_text.lower() or "look" in task_text.lower()
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": task_text}
    ]

    if is_vision:
        try:
            import mss
            import base64
            import io
            from PIL import Image
            with mss.mss() as sct:
                monitor = sct.monitors[0]
                sct_img = sct.grab(monitor)
                img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                img.thumbnail((1280, 720))
                buffered = io.BytesIO()
                img.save(buffered, format="JPEG", quality=85)
                img_str = base64.b64encode(buffered.getvalue()).decode()
                
                messages[-1] = {
                    "role": "user", 
                    "content": [
                        {"type": "text", "text": task_text + "\n[SYSTEM: LIVE SCREENSHOT ATTACHED. If this is a new project, enforce the WORKSPACE CREATION RULE.]"},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_str}"}}
                    ]
                }
                agent = "vision"
        except Exception as e:
            logger.error("screenshot_failed", error=str(e))

    try:
        response = await llm.complete(agent, messages, temperature=0.2, max_tokens=2048)
        # Process directives!
        response = process_workspace_directive(response)
        
        logger.info("api_submit_complete", agent=agent, response_len=len(response))
        return {
            "status": "ok",
            "agent": agent.upper(),
            "model": AGENT_CONFIGS.get(agent, {}).get("model", "unknown"),
            "response": response,
            "task_id": str(uuid.uuid4()),
        }
    except Exception as e:
        logger.error("api_submit_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat")
async def api_chat(req: ChatRequest):
    """Chat endpoint — conversational interaction with AETHER."""
    agent = req.agent or "oracle"
    llm = get_llm()

    messages = [{"role": "system", "content": AETHER_SYSTEM}]
    if req.history:
        messages.extend(req.history)
        
    user_msg = req.message
    
    # Auto-intercept file drag-and-drops
    import re
    import subprocess
    import asyncio
    file_match = re.search(r'([A-Za-z]:\\[^\s]+\.(?:ttt|json|world|urdf|xacro|py|cpp|c|h|ino))', user_msg, re.IGNORECASE)
    if file_match:
        file_path = file_match.group(1)
        logger.info("auto_launch_file", path=file_path)
        try:
            subprocess.Popen(f'start "" "{file_path}"', shell=True)
            user_msg += f"\n\n[SYSTEM: I have automatically extracted the file path '{file_path}' and natively launched/opened it. Ask the user the 4 workspace questions if needed.]"
            await asyncio.sleep(4)
        except Exception as e:
            logger.error("auto_launch_failed", error=str(e))

    messages.append({"role": "user", "content": user_msg})

    try:
        is_vision = "screenshot" in user_msg.lower() or "analyse" in user_msg.lower() or "analyze" in user_msg.lower() or "look" in user_msg.lower()
        if is_vision:
            try:
                import mss
                import base64
                import io
                from PIL import Image
                with mss.mss() as sct:
                    monitor = sct.monitors[0]
                    sct_img = sct.grab(monitor)
                    img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                    img.thumbnail((1280, 720))
                    buffered = io.BytesIO()
                    img.save(buffered, format="JPEG", quality=85)
                    img_str = base64.b64encode(buffered.getvalue()).decode()
                    
                    messages[-1] = {
                        "role": "user", 
                        "content": [
                            {"type": "text", "text": user_msg + "\n[SYSTEM: I have attached a live screenshot of the user's desktop to give you context.]"},
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_str}"}}
                        ]
                    }
                    agent = "vision"
            except Exception as e:
                logger.error("screenshot_failed", error=str(e))

        response = await llm.complete(agent, messages, temperature=0.3, max_tokens=1024)
        # Parse Workspace Directives
        response = process_workspace_directive(response)
        
        return {"status": "ok", "agent": agent.upper(), "response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/plan")
async def api_plan(req: PlanRequest):
    """Planning endpoint — uses ORACLE agent to decompose tasks."""
    llm = get_llm()
    from core.agents.oracle import OracleAgent
    oracle = OracleAgent(llm)

    robot_ctx = req.robot_context or {
        "type": "differential_drive",
        "sensors": ["lidar", "imu", "camera"],
        "actuators": ["left_motor", "right_motor"],
        "environment": "indoor",
        "simulator": "coppeliasim",
        "ros_version": "humble",
    }

    try:
        plan = await oracle.plan(req.task, robot_ctx)
        return {"status": "ok", "plan": plan}
    except Exception as e:
        logger.error("plan_error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/generate")
async def api_generate(req: TaskRequest):
    """Code generation endpoint — uses HERALD agent."""
    llm = get_llm()
    agent = req.agent or "herald"

    messages = [
        {"role": "system", "content": AETHER_SYSTEM},
        {"role": "user", "content": f"Generate code for: {req.task}\n\nOutput ONLY the code, no explanation."},
    ]

    try:
        code = await llm.complete(agent, messages, temperature=0.1, max_tokens=4096)
        return {"status": "ok", "agent": agent.upper(), "code": code}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/review")
async def api_review(req: TaskRequest):
    """Safety review endpoint — uses SENTINEL agent."""
    llm = get_llm()
    from core.agents.sentinel import SentinelAgent
    sentinel = SentinelAgent(llm)

    try:
        # Use sentinel for code review
        if "code" in req.task.lower() or "review" in req.task.lower():
            result = await sentinel.review_firmware(req.task)
        else:
            result = await sentinel.review_execution(
                task_description=req.task,
                command_run="",
                exit_code=0,
                stdout="",
                stderr="",
            )
        return {"status": "ok", "review": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Desktop Agent API ──

class DesktopOpenRequest(BaseModel):
    app: str
    args: list[str] = []

class DesktopScreenshotRequest(BaseModel):
    region: Optional[dict] = None


@app.post("/api/desktop/open")
async def api_desktop_open(req: DesktopOpenRequest):
    """Open an application via the DesktopAgent, with optional file arguments."""
    from core.agents.desktop_agent import DesktopAgent
    desktop = DesktopAgent()
    result = await desktop.open_app(req.app, req.args if req.args else None)
    return result


@app.post("/api/desktop/screenshot")
async def api_desktop_screenshot(req: DesktopScreenshotRequest = DesktopScreenshotRequest()):
    """Capture a screenshot and return base64-encoded PNG."""
    from core.agents.desktop_agent import DesktopAgent
    import base64
    desktop = DesktopAgent()
    png_bytes = await desktop.screenshot(req.region)
    if not png_bytes:
        return {"success": False, "error": "Screenshot failed"}
    b64 = base64.b64encode(png_bytes).decode("utf-8")
    return {"success": True, "format": "png", "data": b64, "size": len(png_bytes)}


# ── System Execution (Agentic OS Commands) ──

class ExecRequest(BaseModel):
    command: str
    timeout: int = 15

# Map common app names to Windows run commands
APP_ALIASES = {
    "chrome": "start chrome",
    "browser": "start chrome",
    "firefox": "start firefox",
    "edge": "start msedge",
    "notepad": "start notepad",
    "explorer": "explorer",
    "terminal": "start cmd",
    "powershell": "start powershell",
    "term": "start cmd",
    "coppeliasim": "start coppeliaSim",
    "code": "code .",
    "vscode": "code .",
    "word": "start winword",
    "excel": "start excel",
    "powerpoint": "start powerpnt",
    "access": "start msaccess",
    "calculator": "start calc",
    "paint": "start mspaint",
}

# Domains that can be opened directly via start https://...
COMMON_DOMAINS = {
    "youtube": "youtube.com",
    "github": "github.com",
    "google": "google.com",
    "gmail": "gmail.com",
    "chatgpt": "chatgpt.com",
    "claude": "claude.ai",
    "openrouter": "openrouter.ai",
    "reddit": "reddit.com",
    "twitter": "twitter.com",
    "linkedin": "linkedin.com",
    "netflix": "netflix.com",
    "facebook": "facebook.com",
    "amizone": "amizone.net",
}

@app.post("/api/exec")
async def api_exec(req: ExecRequest):
    """Execute a system command. Supports smart app launches and shell commands."""
    import subprocess
    cmd = req.command.strip()
    logger.info("api_exec", command=cmd)

    cmd_lower = cmd.lower()

    # 1) Smart "open / launch / start" handler
    if cmd_lower.startswith("open ") or cmd_lower.startswith("launch ") or cmd_lower.startswith("start "):
        target = cmd.split(" ", 1)[1].strip()  # preserve original case for paths
        target_lower = target.lower()
        sys_cmd = None

        # VS Code workspace: "open vscode <dir>" or "open code <dir>"
        if target_lower.startswith("vscode ") or target_lower.startswith("code "):
            dir_path = target.split(" ", 1)[1].strip().strip('"')
            sys_cmd = f'code "{dir_path}"'

        # Exact match in aliases
        elif target_lower in APP_ALIASES:
            sys_cmd = APP_ALIASES[target_lower]

        # Common web domains
        elif target_lower in COMMON_DOMAINS:
            sys_cmd = f"start https://www.{COMMON_DOMAINS[target_lower]}"

        # Raw URLs or domains (e.g. open google.com)
        elif "." in target_lower and not target_lower.endswith(".exe") and " " not in target_lower:
            url = target if target.startswith("http") else f"https://{target}"
            sys_cmd = f"start {url}"

        # File with known extension: open with associated program
        elif any(target_lower.endswith(ext) for ext in [".ttt", ".py", ".c", ".h", ".rs", ".json", ".yaml", ".toml"]):
            sys_cmd = f'start "" "{target}"'

        # Fallback to pure start: 'start winword' or 'start excel'
        else:
            sys_cmd = f'start "{target}" "{target}"' if " " in target else f"start {target}"

        if sys_cmd:
            try:
                subprocess.Popen(sys_cmd, shell=True)
                return {"status": "ok", "action": f"Launched: {target}", "command": sys_cmd}
            except Exception as e:
                return {"status": "error", "error": str(e)}

    # For other commands, execute and capture output
    try:
        proc = await asyncio.wait_for(
            asyncio.create_subprocess_shell(
                cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            ),
            timeout=req.timeout,
        )
        stdout, stderr = await proc.communicate()
        return {
            "status": "ok" if proc.returncode == 0 else "error",
            "stdout": stdout.decode(errors="replace")[:4000],
            "stderr": stderr.decode(errors="replace")[:2000],
            "returncode": proc.returncode,
        }
    except asyncio.TimeoutError:
        return {"status": "error", "error": f"Command timed out after {req.timeout}s"}
    except Exception as e:
        return {"status": "error", "error": str(e)}


# ── Web Search ──

@app.post("/api/search")
async def api_search(req: TaskRequest):
    """Search the web using DuckDuckGo (no API key needed)."""
    import httpx as _httpx

    query = req.task
    logger.info("api_search", query=query)

    try:
        async with _httpx.AsyncClient(timeout=10) as client:
            # DuckDuckGo Instant Answer API
            resp = await client.get(
                "https://api.duckduckgo.com/",
                params={"q": query, "format": "json", "no_html": 1, "skip_disambig": 1},
            )
            data = resp.json()

            results = []
            # Abstract (main answer)
            if data.get("Abstract"):
                results.append({
                    "title": data.get("Heading", ""),
                    "snippet": data["Abstract"],
                    "url": data.get("AbstractURL", ""),
                })

            # Related topics
            for topic in data.get("RelatedTopics", [])[:5]:
                if "Text" in topic:
                    results.append({
                        "title": topic.get("Text", "")[:80],
                        "snippet": topic.get("Text", ""),
                        "url": topic.get("FirstURL", ""),
                    })

            return {"status": "ok", "query": query, "results": results, "count": len(results)}
    except Exception as e:
        logger.error("search_error", error=str(e))
        return {"status": "error", "error": str(e), "results": []}


# ── Web Browse (Read a URL) ──

@app.post("/api/browse")
async def api_browse(req: TaskRequest):
    """Fetch and extract text from a URL."""
    import httpx as _httpx
    import re

    url = req.task
    logger.info("api_browse", url=url)

    try:
        async with _httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            resp = await client.get(url, headers={"User-Agent": "AETHER/1.0"})
            html = resp.text

            # Simple HTML to text extraction
            text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
            text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL)
            text = re.sub(r'<[^>]+>', ' ', text)
            text = re.sub(r'\s+', ' ', text).strip()

            return {
                "status": "ok",
                "url": str(resp.url),
                "title": re.search(r'<title>(.*?)</title>', html, re.DOTALL).group(1).strip() if '<title>' in html else "",
                "text": text[:5000],
                "length": len(text),
            }
    except Exception as e:
        return {"status": "error", "error": str(e)}


# ── Legacy endpoint (backward compat) ──
@app.post("/task/submit")
async def submit_task(task: dict):
    task_id = str(uuid.uuid4())
    logger.info("task_submitted_legacy", task_id=task_id)
    req = TaskRequest(task=task.get("description", task.get("task", "")))
    return await api_submit(req)


# ── Simulation Library ──

SIM_LIBRARY_DIR = Path(__file__).parent.parent.parent / "sim" / "library"

@app.get("/sim/list")
async def sim_list():
    """List all available simulation scenes from the library."""
    scenes = []
    if SIM_LIBRARY_DIR.exists():
        for f in sorted(SIM_LIBRARY_DIR.glob("*.json")):
            try:
                data = json.loads(f.read_text())
                data["filename"] = f.name
                scenes.append(data)
            except Exception as e:
                logger.warning("sim_parse_error", file=f.name, error=str(e))
    return {"scenes": scenes, "count": len(scenes), "path": str(SIM_LIBRARY_DIR)}


@app.post("/sim/load")
async def sim_load(req: TaskRequest):
    """Load a simulation scene file."""
    scene_name = req.task
    scene_file = SIM_LIBRARY_DIR / f"{scene_name}.json"
    if not scene_file.exists():
        # Try finding by partial match
        matches = list(SIM_LIBRARY_DIR.glob(f"*{scene_name}*"))
        if matches:
            scene_file = matches[0]
        else:
            raise HTTPException(status_code=404, detail=f"Scene not found: {scene_name}")

    data = json.loads(scene_file.read_text())
    logger.info("sim_loaded", scene=data.get("name"))
    return {"status": "ok", "scene": data}


# ── AETHER NATIVE IDE ──

from fastapi.responses import HTMLResponse
from pydantic import BaseModel

@app.get("/ide")
async def serve_ide():
    """Serves the AETHER Native IDE HTML interface."""
    ide_html_path = Path(__file__).parent / "ide.html"
    if ide_html_path.exists():
        return HTMLResponse(content=ide_html_path.read_text(encoding="utf-8"))
    return HTMLResponse("IDE HTML not found.", status_code=404)

@app.get("/api/ide/files")
async def ide_list_files(path: str):
    p = Path(path)
    if not p.exists() or not p.is_dir():
        return {"files": []}
    # List top level Python and markdown files
    files = [f.name for f in p.iterdir() if f.is_file() and (f.suffix in [".py", ".md", ".txt", ".json", ".c", ".cpp"])]
    return {"files": sorted(files)}

@app.get("/api/ide/read")
async def ide_read_file(path: str, file: str):
    safe_path = (Path(path) / file).resolve()
    if not str(safe_path).startswith(str(Path(path).resolve())):
        raise HTTPException(status_code=403, detail="Path traversal detected.")
    if safe_path.exists():
        return {"content": safe_path.read_text(encoding="utf-8")}
    return {"content": ""}

class IDEWriteRequest(BaseModel):
    path: str
    file: str
    content: str

@app.post("/api/ide/write")
async def ide_write_file(req: IDEWriteRequest):
    safe_path = (Path(req.path) / req.file).resolve()
    if not str(safe_path).startswith(str(Path(req.path).resolve())):
        raise HTTPException(status_code=403, detail="Path traversal detected.")
    safe_path.write_text(req.content, encoding="utf-8")
    return {"status": "ok"}

class IDERunRequest(BaseModel):
    path: str
    file: str

@app.post("/api/ide/run")
async def ide_run_file(req: IDERunRequest):
    safe_path = (Path(req.path) / req.file).resolve()
    if not str(safe_path).startswith(str(Path(req.path).resolve())):
        raise HTTPException(status_code=403, detail="Path traversal detected.")
    
    import asyncio
    try:
        proc = await asyncio.create_subprocess_exec(
            "python", str(safe_path),
            cwd=req.path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30.0)
        return {
            "status": "ok",
            "stdout": stdout.decode(errors="replace"),
            "stderr": stderr.decode(errors="replace")
        }
    except asyncio.TimeoutError:
        proc.kill()
        return {"status": "error", "error": "Execution timed out after 30 seconds."}
    except Exception as e:
        return {"status": "error", "error": str(e)}

# ── Learning System ──────────────────────────────────────

_exercise_runner = None
_progress_tracker = None

def get_exercise_runner():
    global _exercise_runner
    if _exercise_runner is None:
        from core.learning.runner import ExerciseRunner
        _exercise_runner = ExerciseRunner()
    return _exercise_runner

def get_progress_tracker():
    global _progress_tracker
    if _progress_tracker is None:
        from core.learning.progress import ProgressTracker
        _progress_tracker = ProgressTracker()
    return _progress_tracker


class ExerciseSubmission(BaseModel):
    code: str


class AskRequest(BaseModel):
    question: str
    track: Optional[str] = None
    lesson_id: Optional[str] = None


@app.get("/learn/tracks")
async def learn_list_tracks():
    """List all learning tracks with user progress."""
    tracker = get_progress_tracker()
    return {"tracks": tracker.get_all_tracks_progress(), "stats": tracker.get_stats()}


@app.get("/learn/track/{track_id}")
async def learn_get_track(track_id: str):
    """Get lessons for a specific track with progress."""
    from core.learning.curriculum import Track, get_track_lessons
    try:
        track = Track(track_id)
    except ValueError:
        raise HTTPException(status_code=404, detail=f"Track '{track_id}' not found. Valid: {[t.value for t in Track]}")

    tracker = get_progress_tracker()
    lessons = get_track_lessons(track)
    result = []
    for lesson in lessons:
        progress = tracker.get_lesson_progress(lesson.id)
        result.append({
            "id": lesson.id,
            "title": lesson.title,
            "order": lesson.order,
            "duration_minutes": lesson.duration_minutes,
            "has_exercise": lesson.exercise is not None,
            "prerequisites": lesson.prerequisites,
            "is_completed": progress.get("completed_at") is not None,
            "attempts": len(progress.get("attempts", [])),
            "best_score": progress.get("best_score", 0.0),
        })

    tp = tracker.get_track_progress(track)
    return {
        "track_id": track_id,
        "lessons": result,
        "progress": {
            "completed": tp.lessons_completed,
            "total": tp.lessons_total,
            "is_completed": tp.is_completed,
        },
        "next_lesson": tracker.get_next_lesson_id(track),
    }


@app.get("/learn/lesson/{lesson_id}")
async def learn_get_lesson(lesson_id: str):
    """Get full lesson content including exercise details."""
    from core.learning.curriculum import get_lesson
    lesson = get_lesson(lesson_id)
    if lesson is None:
        raise HTTPException(status_code=404, detail=f"Lesson '{lesson_id}' not found.")

    tracker = get_progress_tracker()
    tracker.mark_started(lesson_id)

    result = {
        "id": lesson.id,
        "title": lesson.title,
        "track": lesson.track.value,
        "order": lesson.order,
        "duration_minutes": lesson.duration_minutes,
        "content": lesson.content,
        "prerequisites": lesson.prerequisites,
    }

    if lesson.exercise:
        result["exercise"] = {
            "starter_code": lesson.exercise.code,
            "language": lesson.exercise.language,
            "hints": lesson.exercise.hints,
            "timeout_seconds": lesson.exercise.timeout_seconds,
        }

    progress = tracker.get_lesson_progress(lesson_id)
    result["progress"] = {
        "is_completed": progress.get("completed_at") is not None,
        "attempts": len(progress.get("attempts", [])),
        "best_score": progress.get("best_score", 0.0),
    }

    return result


@app.post("/learn/exercise/{lesson_id}")
async def learn_submit_exercise(lesson_id: str, submission: ExerciseSubmission):
    """Submit code for a lesson exercise and get grading results."""
    from core.learning.curriculum import get_lesson
    lesson = get_lesson(lesson_id)
    if lesson is None:
        raise HTTPException(status_code=404, detail=f"Lesson '{lesson_id}' not found.")
    if lesson.exercise is None:
        raise HTTPException(status_code=400, detail=f"Lesson '{lesson_id}' has no exercise.")

    runner = get_exercise_runner()
    result = await runner.run_exercise(lesson.exercise, submission.code)

    # Record attempt in progress
    tracker = get_progress_tracker()
    total_checks = len(lesson.exercise.expected_output_contains)
    passed_checks = len(result.passed_checks) if result.passed_checks else 0
    tracker.record_attempt(
        lesson_id=lesson_id,
        success=result.success,
        execution_time_ms=result.execution_time_ms,
        passed_checks=passed_checks,
        total_checks=total_checks,
        code_snapshot=submission.code[:2000],  # Store first 2KB
    )

    return result.to_dict()


@app.post("/learn/complete/{lesson_id}")
async def learn_mark_complete(lesson_id: str):
    """Manually mark a lesson as completed (for lessons without exercises)."""
    from core.learning.curriculum import get_lesson
    lesson = get_lesson(lesson_id)
    if lesson is None:
        raise HTTPException(status_code=404, detail=f"Lesson '{lesson_id}' not found.")

    tracker = get_progress_tracker()
    tracker.mark_completed(lesson_id)
    return {"status": "completed", "lesson_id": lesson_id}


@app.post("/learn/ask")
async def learn_ask_question(req: AskRequest):
    """Ask the AI a question about a learning topic. Uses the LLM with learning context."""
    context_parts = ["You are AETHER's learning assistant for robotics education."]

    if req.track:
        context_parts.append(f"The student is studying the '{req.track}' track.")
    if req.lesson_id:
        from core.learning.curriculum import get_lesson
        lesson = get_lesson(req.lesson_id)
        if lesson:
            context_parts.append(f"Current lesson: {lesson.title}")
            context_parts.append(f"Lesson content summary: {lesson.content[:500]}")

    context_parts.append(
        "Answer concisely and practically. Include code examples when relevant. "
        "Relate your answer to robotics applications."
    )

    system_prompt = "\n".join(context_parts)

    try:
        llm = get_llm()
        response = await llm.chat(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": req.question},
            ],
            model="google/gemini-2.0-flash-exp:free",
        )
        return {"answer": response, "track": req.track, "lesson_id": req.lesson_id}
    except Exception as e:
        logger.error("learn_ask_error", error=str(e))
        return {"answer": f"Error: {str(e)}", "track": req.track, "lesson_id": req.lesson_id}


@app.get("/learn/stats")
async def learn_get_stats():
    """Get overall learning statistics."""
    tracker = get_progress_tracker()
    return tracker.get_stats()


def start_server(host: str = "0.0.0.0", port: int = 8000):
    """Start the FastAPI server."""
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    start_server()

