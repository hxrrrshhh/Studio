from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.schemas.common import Job
from app.schemas.common import JobType
from app.tasks.job_queue import job_queue

router = APIRouter(prefix="/generate", tags=["generate"])


class GenerateRequest(BaseModel):
    workflow_name: str = Field(..., examples=["sample_image.json"])
    mode: str = Field(default="image", description="image|video")
    template_values: dict[str, str | int | float] = Field(
        default_factory=dict,
        description="Values substituted into workflow strings like {{prompt}}, {{width}}, {{height}}",
    )


@router.post("", response_model=Job)
def generate(req: GenerateRequest):
    if req.mode not in {"image", "video"}:
        raise HTTPException(status_code=400, detail="mode must be image|video")
    job = job_queue.enqueue(
        JobType.generate,
        {"workflow_name": req.workflow_name, "mode": req.mode, "template_values": req.template_values, "client_id": "aistudio-ui"},
    )
    return job

