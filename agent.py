"""
agent.py
--------
Core agent logic:
  1. plan()   — asks Claude to decompose a goal into ordered subtasks
  2. execute() — runs each subtask in a loop, calling tools as needed,
                 yielding StepEvent dicts for the SSE stream
"""

import json
import os
from anthropic import Anthropic
from models import SubTask, StepEvent
from tools import TOOL_SCHEMAS, TOOL_REGISTRY

client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
MODEL  = "claude-3-5-haiku-20241022"   # fast + cheap — good for agents


# ── Planning ──────────────────────────────────────────────────────────────────

PLAN_SYSTEM = """You are a task planning assistant. 
When given a goal, break it down into 3–5 clear, ordered subtasks that together accomplish the goal.
Respond ONLY with a valid JSON array. No prose, no markdown fences.
Each item must have exactly these keys:
  "id"          : integer starting at 1
  "name"        : short title (5 words max)
  "description" : one sentence describing what this step does

Example response format:
[
  {"id": 1, "name": "Research the topic", "description": "Gather key facts about the subject."},
  {"id": 2, "name": "Analyze findings",   "description": "Identify patterns and key insights."},
  {"id": 3, "name": "Format the output",  "description": "Present results in a clear structure."}
]"""


def plan(goal: str) -> list[SubTask]:
    """Ask Claude to decompose the goal into subtasks. Returns a list of SubTask objects."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=512,
        system=PLAN_SYSTEM,
        messages=[{"role": "user", "content": f"Goal: {goal}"}]
    )

    raw = response.content[0].text.strip()

    # Strip accidental markdown fences if Claude adds them
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    subtask_dicts = json.loads(raw)
    return [SubTask(**d) for d in subtask_dicts]


# ── Execution ─────────────────────────────────────────────────────────────────

EXEC_SYSTEM = """You are a task execution agent.
You will be given a single subtask and its context from the overall goal.
Use the available tools to complete the subtask.
Call exactly ONE tool per turn. Do not explain what you are doing — just call the tool.
"""


def _run_single_step(goal: str, subtask: SubTask, prior_outputs: list[str]) -> str:
    """
    Run one subtask through the agent loop.
    Returns the tool output string, or raises on failure.
    """
    context = "\n".join(prior_outputs) if prior_outputs else "No prior steps yet."

    messages = [
        {
            "role": "user",
            "content": (
                f"Overall goal: {goal}\n\n"
                f"Subtask {subtask.id}: {subtask.name}\n"
                f"Description: {subtask.description}\n\n"
                f"Context from previous steps:\n{context}\n\n"
                "Use a tool to complete this subtask now."
            )
        }
    ]

    response = client.messages.create(
        model=MODEL,
        max_tokens=512,
        system=EXEC_SYSTEM,
        tools=TOOL_SCHEMAS,
        messages=messages
    )

    # Find the tool_use block in the response
    tool_use_block = next(
        (block for block in response.content if block.type == "tool_use"),
        None
    )

    if tool_use_block is None:
        # Claude returned text instead of a tool call — treat text as output
        text_block = next(
            (block for block in response.content if block.type == "text"),
            None
        )
        return text_block.text if text_block else "Step completed (no tool output)."

    tool_name  = tool_use_block.name
    tool_input = tool_use_block.input

    if tool_name not in TOOL_REGISTRY:
        raise ValueError(f"Unknown tool: {tool_name}")

    return TOOL_REGISTRY[tool_name](tool_input)


async def execute(goal: str, subtasks: list[SubTask]):
    """
    Async generator — yields StepEvent dicts consumed by the SSE endpoint.
    Each subtask is attempted once, retried once on failure, then marked failed.
    """
    prior_outputs: list[str] = []

    for subtask in subtasks:
        # Signal start
        yield StepEvent(
            type="step_start",
            step_id=subtask.id,
            step_name=subtask.name
        ).model_dump()

        output = None
        error  = None

        for attempt in range(2):   # max 2 attempts
            try:
                output = _run_single_step(goal, subtask, prior_outputs)
                break
            except Exception as exc:
                if attempt == 0:
                    # First failure — retry with simplified context
                    prior_outputs_backup = prior_outputs
                    prior_outputs = ["Retry attempt — using simplified context."]
                    try:
                        output = _run_single_step(goal, subtask, prior_outputs)
                        prior_outputs = prior_outputs_backup + [output]
                        break
                    except Exception as retry_exc:
                        prior_outputs = prior_outputs_backup
                        error = str(retry_exc)
                else:
                    error = str(exc)

        if output is not None:
            prior_outputs.append(f"Step {subtask.id} ({subtask.name}): {output}")
            yield StepEvent(
                type="step_done",
                step_id=subtask.id,
                step_name=subtask.name,
                output=output
            ).model_dump()
        else:
            yield StepEvent(
                type="step_error",
                step_id=subtask.id,
                step_name=subtask.name,
                error=error or "Unknown error"
            ).model_dump()

    yield StepEvent(type="complete").model_dump()
