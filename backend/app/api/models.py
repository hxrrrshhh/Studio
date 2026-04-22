from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.schemas.common import Job
from app.schemas.common import JobType
from app.services import model_manager
from app.tasks.job_queue import job_queue

router = APIRouter(prefix="/models", tags=["models"])


class ModelSearchResponse(BaseModel):
    repo_id: str
    likes: int | None = None
    downloads: int | None = None
    last_modified: str | None = None


class DownloadModelRequest(BaseModel):
    repo_id: str = Field(..., examples=["runwayml/stable-diffusion-v1-5"])
    kind: str = Field(..., description="checkpoints|lora|video")
    revision: str | None = None
    allow_patterns: list[str] | None = Field(
        default_factory=lambda: ["**/*.safetensors", "**/*.ckpt", "**/*.pt", "**/*.bin", "requirements.txt", "*.json", "*.yaml", "*.yml"]
    )
    install_requirements: bool = True


@router.get("/search", response_model=list[ModelSearchResponse])
def search(query: str, limit: int = 20):
    if not query.strip():
        return []
    return model_manager.search_models(query=query, limit=limit)


@router.get("/local")
def local_models():
    return {"models": model_manager.list_local_models()}


@router.post("/download", response_model=Job)
def download(req: DownloadModelRequest):
    if req.kind not in {"checkpoints", "lora", "video"}:
        raise HTTPException(status_code=400, detail="kind must be checkpoints|lora|video")

    job = job_queue.enqueue(
        JobType.download_model,
        {
            "repo_id": req.repo_id,
            "kind": req.kind,
            "revision": req.revision,
            "allow_patterns": req.allow_patterns,
            "install_requirements": req.install_requirements,
        },
    )
    return job

