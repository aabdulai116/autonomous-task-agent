from pydantic import BaseModel
from typing import Optional


class GoalRequest(BaseModel):
    goal: str


class SubTask(BaseModel):
    id: int
    name: str
    description: str
    status: str = "pending"   # pending | running | done | failed
    output: Optional[str] = None
    error: Optional[str] = None


class PlanResponse(BaseModel):
    goal: str
    subtasks: list[SubTask]


class StepEvent(BaseModel):
    """Shape of every SSE event the frontend receives."""
    type: str          # "plan" | "step_start" | "step_done" | "step_error" | "complete" | "error"
    step_id: Optional[int] = None
    step_name: Optional[str] = None
    output: Optional[str] = None
    error: Optional[str] = None
    subtasks: Optional[list[dict]] = None   # sent with "plan" event
