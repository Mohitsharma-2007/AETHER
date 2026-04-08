# AETHER — OpenRouter Free LLM Integration Guide

> All LLMs used in AETHER are **FREE** via OpenRouter. No paid API needed.

---

## 1. Free Models Available

| Model | ID | Best For | Context | Speed |
|-------|-----|----------|---------|-------|
| **DeepSeek R1** | `deepseek/deepseek-r1:free` | Reasoning, planning | 64K | Medium |
| **Gemini 2.0 Flash Exp** | `google/gemini-2.0-flash-exp:free` | Fast analysis, vision | 1M | Fast |
| **Llama 3.3 70B** | `meta-llama/llama-3.3-70b-instruct:free` | General, navigation | 128K | Medium |
| **Qwen 2.5 72B** | `qwen/qwen-2.5-72b-instruct:free` | Code generation | 128K | Medium |
| **Llama 3.1 8B** | `meta-llama/llama-3.1-8b-instruct:free` | Fast, lightweight | 128K | Fast |
| **Mistral 7B** | `mistralai/mistral-7b-instruct:free` | Short tasks | 32K | Fast |

---

## 2. Setup

```bash
# 1. Create account at openrouter.ai (free)
# 2. Get free API key from dashboard
# 3. Add to .env:
echo "OPENROUTER_API_KEY=sk-or-v1-YOUR_KEY_HERE" > .env
```

---

## 3. Python Client

```python
# core/llm/openrouter_client.py
from openai import AsyncOpenAI
import os

class OpenRouterClient:
    BASE_URL = "https://openrouter.ai/api/v1"
    
    # EYRC-optimized model routing
    AGENT_MODELS = {
        "oracle":    "deepseek/deepseek-r1:free",        # Best reasoning
        "herald":    "qwen/qwen-2.5-72b-instruct:free",  # Best code gen
        "sentinel":  "google/gemini-2.0-flash-exp:free", # Fast + vision
        "navigator": "meta-llama/llama-3.3-70b-instruct:free",
        "sensor":    "google/gemini-2.0-flash-exp:free",
    }
    
    def __init__(self):
        self.client = AsyncOpenAI(
            base_url=self.BASE_URL,
            api_key=os.environ["OPENROUTER_API_KEY"],
            default_headers={
                "HTTP-Referer": "https://github.com/Mohit-Singh2003/aether",
                "X-Title": "AETHER Robotics OS",
            }
        )
    
    async def complete(self, agent: str, messages: list, **kwargs) -> str:
        model = self.AGENT_MODELS.get(agent, self.AGENT_MODELS["sensor"])
        resp = await self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=kwargs.get("temperature", 0.1),
            max_tokens=kwargs.get("max_tokens", 4096),
        )
        return resp.choices[0].message.content
    
    async def stream_complete(self, agent: str, messages: list):
        model = self.AGENT_MODELS.get(agent, self.AGENT_MODELS["sensor"])
        async with self.client.chat.completions.stream(
            model=model,
            messages=messages,
        ) as s:
            async for chunk in s.text_stream:
                yield chunk
```

---

## 4. Rate Limit Handling

```python
# core/llm/rate_limiter.py
import asyncio
from collections import deque
import time

class RateLimiter:
    """
    OpenRouter free tier: ~20 requests/min per model
    Strategy: queue requests, retry with exponential backoff
    """
    
    def __init__(self, requests_per_minute: int = 15):
        self.rpm = requests_per_minute
        self.timestamps = deque()
    
    async def wait_if_needed(self):
        now = time.time()
        
        # Remove timestamps older than 60s
        while self.timestamps and now - self.timestamps[0] > 60:
            self.timestamps.popleft()
        
        if len(self.timestamps) >= self.rpm:
            wait_time = 60 - (now - self.timestamps[0]) + 0.5
            print(f"⏳ Rate limit: waiting {wait_time:.1f}s")
            await asyncio.sleep(wait_time)
        
        self.timestamps.append(time.time())

async def call_with_retry(llm_func, *args, max_retries=3, **kwargs):
    for attempt in range(max_retries):
        try:
            return await llm_func(*args, **kwargs)
        except Exception as e:
            if "429" in str(e) or "rate" in str(e).lower():
                wait = 2 ** attempt * 5  # 5, 10, 20 seconds
                print(f"🔄 Rate limited, retry in {wait}s (attempt {attempt+1}/{max_retries})")
                await asyncio.sleep(wait)
            else:
                raise
    raise Exception(f"Max retries exceeded for LLM call")
```

---

## 5. Prompt Engineering for Robotics

### 5.1 ORACLE Planning Prompt

```python
ORACLE_PROMPT = """
You are ORACLE, planning agent for AETHER robotic OS.

STRICT RULES:
1. Output ONLY valid JSON. No markdown. No explanation.
2. Every subtask must have a "type" from: [ros_node, ros_launch, firmware, simulation, navigation, sensor, utility]
3. Hardware must be from the provided robot context
4. Mark any subtask with risk "dangerous" if it involves: max motor speed without encoder, 
   uncontrolled torque, flying without safety checks

ROBOT CONTEXT:
Type: {robot_type}
Sensors: {sensors}  
Actuators: {actuators}
Simulator: {simulator}
ROS Version: {ros_version}

TASK: {task}
"""
```

### 5.2 HERALD Code Generation Prompt

```python
HERALD_ROS2_PROMPT = """
You are HERALD, code generation agent for AETHER.

Generate a complete, working ROS2 Humble Python node.

MANDATORY:
- Import: rclpy, rclpy.node, appropriate message types
- Class extends rclpy.node.Node
- def __init__(self) with super().__init__('{node_name}')
- def main(args=None) with rclpy.init/spin/shutdown
- if __name__ == '__main__': main()
- Type hints on all methods
- self.get_logger().info() for status messages

FORBIDDEN:
- Blocking sleep() in callbacks (use Timer instead)
- Global variables
- Bare except clauses
- print() (use self.get_logger() instead)

TASK: Generate a node that {description}
SUBSCRIBERS: {subscribers}
PUBLISHERS: {publishers}
"""
```

### 5.3 SENTINEL Review Prompt  

```python
SENTINEL_REVIEW_PROMPT = """
You are SENTINEL, critic agent for AETHER robotics OS.

Analyze this execution result and determine next action.

EXECUTION INFO:
Task: {task_description}
Command: {command_run}
Exit Code: {exit_code}
Stdout: {stdout}
Stderr: {stderr}

CLASSIFY error type:
- compile_error: syntax/import issue
- runtime_error: exception during execution
- ros_error: ROS2 topic/service/action failure
- hardware_timeout: device not responding
- logic_error: code ran but produced wrong behavior
- success: everything worked

Respond with JSON:
{
  "status": "success|error",
  "error_type": "...",
  "root_cause": "one sentence explanation",
  "fix_instructions": "specific instructions for HERALD to fix",
  "confidence": 0.0-1.0,
  "should_retry": true/false,
  "user_message": "human-readable summary"
}
"""
```

---

## 6. Local LLM Fallback (Ollama)

```python
# When OpenRouter is unavailable or rate-limited
# core/llm/ollama_client.py

class OllamaFallback:
    """
    Local LLM via Ollama — works on CPU (slower but free, no internet)
    Best local models for robotics:
    - ollama pull codellama:7b     # Code generation
    - ollama pull llama3.1:8b      # General
    - ollama pull phi3:mini        # Tiny, fast (good for Pi 4)
    """
    
    BASE_URL = "http://localhost:11434/api"
    
    MODEL_MAP = {
        "oracle":    "llama3.1:8b",
        "herald":    "codellama:7b",
        "sentinel":  "llama3.1:8b",
        "navigator": "llama3.1:8b",
    }
    
    async def complete(self, agent: str, messages: list) -> str:
        import httpx
        model = self.MODEL_MAP.get(agent, "llama3.1:8b")
        
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(
                f"{self.BASE_URL}/chat",
                json={
                    "model": model,
                    "messages": messages,
                    "stream": False,
                }
            )
            return resp.json()["message"]["content"]
```

---

## 7. Cost Analysis

| Scenario | OpenRouter Free | Ollama Local |
|----------|----------------|--------------|
| Planning 10 tasks/day | $0 | $0 |
| Generating 20 ROS nodes/day | $0 | $0 |
| 24/7 sensor monitoring | ❌ Rate limited | ✅ Unlimited |
| Vision analysis | $0 (Gemini Flash) | Requires GPU |
| Internet required | ✅ Yes | ❌ No |

**AETHER Strategy**: OpenRouter for interactive tasks, Ollama for continuous background agents.

---

*OpenRouter Guide v1.0 | All models free | No credit card required*
