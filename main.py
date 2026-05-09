"""
main.py
-------
FastAPI application.

Endpoints:
  POST /api/run   — accepts a goal, returns task plan + kicks off SSE stream
  GET  /api/stream/{task_id} — SSE stream of step events
  GET  /health    — health check

The SSE approach works like this:
  1. Client POSTs goal to /api/run  →  receives task_id + initial plan JSON
  2. Client opens EventSource to /api/stream/{task_id}
  3. Server streams StepEvents as each subtask completes
"""

import asyncio
import json
import uuid
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv

from models import GoalRequest, StepEvent
from agent import plan, execute

load_dotenv()

app = FastAPI(title="Autonomous Task Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store: task_id → (goal, subtasks)
# In production you'd use Redis or a DB
task_store: dict[str, dict] = {}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/run")
def run_goal(body: GoalRequest):
    """
    Decompose the goal into subtasks, store them, return task_id + plan.
    The frontend uses the task_id to open the SSE stream.
    """
    if not body.goal.strip():
        raise HTTPException(status_code=400, detail="Goal cannot be empty.")

    try:
        subtasks = plan(body.goal)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Planning failed: {str(e)}")

    task_id = str(uuid.uuid4())
    task_store[task_id] = {
        "goal":     body.goal,
        "subtasks": subtasks,
    }

    return {
        "task_id":  task_id,
        "goal":     body.goal,
        "subtasks": [s.model_dump() for s in subtasks],
    }


@app.get("/api/stream/{task_id}")
async def stream_task(task_id: str):
    """
    SSE endpoint. Opens a stream and yields events as subtasks execute.
    """
    if task_id not in task_store:
        raise HTTPException(status_code=404, detail="Task not found.")

    stored   = task_store[task_id]
    goal     = stored["goal"]
    subtasks = stored["subtasks"]

    async def event_generator():
        try:
            async for event_dict in execute(goal, subtasks):
                # SSE format: data: <json>\n\n
                yield f"data: {json.dumps(event_dict)}\n\n"
                await asyncio.sleep(0)   # yield control to the event loop
        except Exception as e:
            error_event = StepEvent(type="error", error=str(e)).model_dump()
            yield f"data: {json.dumps(error_event)}\n\n"
        finally:
            # Clean up after streaming completes
            task_store.pop(task_id, None)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control":  "no-cache",
            "X-Accel-Buffering": "no",    # needed for nginx proxies
        }
    )
