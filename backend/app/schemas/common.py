from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field


class JobStatus(str, Enum):
    queued = "queued"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"
    cancelled = "cancelled"


class JobType(str, Enum):
    download_model = "download_model"
    generate = "generate"
    install_requirements = "install_requirements"


class ErrorInfo(BaseModel):
    message: str
    details: Any | None = None


class Job(BaseModel):
    id: str
    type: JobType
    status: JobStatus
    created_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None

    progress: float | None = Field(default=None, ge=0, le=1)
    message: str | None = None
    error: ErrorInfo | None = None

    # payloads (kept minimal for UI)
    input: dict[str, Any] | None = None
    result: dict[str, Any] | None = None


class OutputItem(BaseModel):
    kind: Literal["image", "video"]
    path: str  # workspace-relative path
    created_at: datetime
    job_id: str | None = None

