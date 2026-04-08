# core/orchestrator/graph.py
"""LangGraph state machine — the brain of AETHER's multi-agent pipeline."""

from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal
import structlog

logger = structlog.get_logger()


class AgentState(TypedDict):
    """State passed between agents in the graph."""
    task: str
    plan: dict | None
    current_subtask: int
    code: str | None
    code_path: str | None
    execution_result: dict | None
    error: str | None
    retry_count: int
    robot_context: dict
    complete: bool
    user_message: str | None


# ─────────── Node Functions ───────────

async def oracle_node(state: AgentState) -> AgentState:
    """ORACLE decomposes the task into a plan."""
    from core.agents.oracle import OracleAgent
    from core.llm.openrouter_client import OpenRouterClient

    llm = OpenRouterClient()
    oracle = OracleAgent(llm)
    plan = await oracle.plan(state["task"], state["robot_context"])

    return {
        **state,
        "plan": plan,
        "current_subtask": 0,
        "user_message": f"Plan created: {len(plan.get('subtasks', []))} subtasks",
    }


async def herald_node(state: AgentState) -> AgentState:
    """HERALD generates and executes code for the current subtask."""
    from core.agents.herald import HeraldAgent
    from core.llm.openrouter_client import OpenRouterClient

    llm = OpenRouterClient()
    herald = HeraldAgent(llm)

    plan = state["plan"]
    if not plan or not plan.get("subtasks"):
        return {**state, "complete": True}

    subtask = plan["subtasks"][state["current_subtask"]]

    # Generate code based on subtask type
    if subtask["type"] in ("ros_node", "ros_launch"):
        code_path = await herald.generate_ros2_node(subtask)
    elif subtask["type"] == "firmware":
        code_path = await herald.generate_firmware(subtask)
    elif subtask["type"] == "simulation":
        code_path = await herald.generate_sim_script(subtask)
    else:
        code_path = await herald.generate_ros2_node(subtask)

    # Execute
    result = await herald.execute(code_path)

    return {
        **state,
        "code": code_path.read_text() if code_path.exists() else "",
        "code_path": str(code_path),
        "execution_result": result,
        "error": result.get("stderr") if not result.get("success") else None,
    }


async def sentinel_node(state: AgentState) -> AgentState:
    """SENTINEL reviews execution, decides next step."""
    from core.agents.sentinel import SentinelAgent
    from core.llm.openrouter_client import OpenRouterClient

    llm = OpenRouterClient()
    sentinel = SentinelAgent(llm)

    result = state.get("execution_result", {})
    verdict = await sentinel.review_execution(
        task_description=state["task"],
        command_run=state.get("code_path", ""),
        exit_code=result.get("returncode", -1),
        stdout=result.get("stdout", ""),
        stderr=result.get("stderr", ""),
    )

    if verdict.get("status") == "success":
        next_subtask = state["current_subtask"] + 1
        plan = state.get("plan", {})
        total = len(plan.get("subtasks", []))
        is_complete = next_subtask >= total
        return {
            **state,
            "current_subtask": next_subtask,
            "error": None,
            "retry_count": 0,
            "complete": is_complete,
            "user_message": verdict.get("user_message", "Subtask completed"),
        }
    else:
        return {
            **state,
            "error": verdict.get("fix_instructions", "Unknown error"),
            "retry_count": state["retry_count"] + 1,
            "user_message": verdict.get("user_message", "Error detected"),
        }


async def navigator_node(state: AgentState) -> AgentState:
    """NAVIGATOR handles navigation subtasks."""
    from core.agents.navigator import NavigatorAgent
    from core.llm.openrouter_client import OpenRouterClient

    llm = OpenRouterClient()
    nav = NavigatorAgent(llm)

    plan = state.get("plan", {})
    subtask = plan.get("subtasks", [{}])[state.get("current_subtask", 0)]
    result = await nav.plan_navigation(subtask.get("description", ""), state["robot_context"])

    return {
        **state,
        "execution_result": {"success": True, "stdout": str(result)},
        "user_message": f"Navigation: {result.get('explanation', 'planned')}",
    }


# ─────────── Router ───────────

def sentinel_router(state: AgentState) -> Literal["retry", "navigate", "complete", "escalate"]:
    """Decide what to do after SENTINEL review."""
    if state.get("complete"):
        return "complete"
    if state["retry_count"] >= 5:
        return "escalate"
    if state.get("error"):
        return "retry"
    # Check if next subtask is navigation
    plan = state.get("plan", {})
    subtasks = plan.get("subtasks", [])
    idx = state.get("current_subtask", 0)
    if idx < len(subtasks) and subtasks[idx].get("type") == "navigation":
        return "navigate"
    return "complete"


def needs_navigation(subtask: dict) -> bool:
    return subtask.get("type") == "navigation"


# ─────────── Graph Builder ───────────

def build_agent_graph():
    """Build the LangGraph state machine for AETHER's multi-agent pipeline."""
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("oracle",    oracle_node)
    workflow.add_node("herald",    herald_node)
    workflow.add_node("sentinel",  sentinel_node)
    workflow.add_node("navigator", navigator_node)

    # Entry point
    workflow.set_entry_point("oracle")

    # Edges
    workflow.add_edge("oracle",    "herald")
    workflow.add_edge("herald",    "sentinel")
    workflow.add_edge("navigator", "sentinel")

    # Conditional routing from sentinel
    workflow.add_conditional_edges(
        "sentinel",
        sentinel_router,
        {
            "retry":    "herald",
            "navigate": "navigator",
            "complete": END,
            "escalate": END,
        },
    )

    return workflow.compile()
