from __future__ import annotations

from pathlib import Path
from typing import Any

from app.core.logging import get_logger
from app.schemas.common import JobType
from app.services.generation_service import run_generation
from app.services.model_manager import download_model, maybe_install_requirements, write_model_metadata
from app.tasks.job_queue import job_queue

log = get_logger(__name__)


async def handle_download_model(job_id: str, payload: dict[str, Any]) -> dict[str, Any] | None:
    if job_queue.is_cancelled(job_id):
        return None
    repo_id = str(payload["repo_id"])
    kind = str(payload["kind"])
    revision = payload.get("revision")
    allow_patterns = payload.get("allow_patterns")

    model_dir = download_model(repo_id=repo_id, kind=kind, revision=revision, allow_patterns=allow_patterns)
    write_model_metadata(model_dir, repo_id=repo_id, kind=kind)

    res: dict[str, Any] = {"repo_id": repo_id, "kind": kind, "path": str(model_dir)}

    if payload.get("install_requirements"):
        if job_queue.is_cancelled(job_id):
            return res
        pip_res = maybe_install_requirements(model_dir)
        if pip_res is not None:
            res["requirements_install"] = pip_res
    return res


async def handle_generate(job_id: str, payload: dict[str, Any]) -> dict[str, Any] | None:
    if job_queue.is_cancelled(job_id):
        return None

    workflow_name = str(payload["workflow_name"])
    mode = payload.get("mode", "image")
    template_values = payload.get("template_values") or {}
    client_id = str(payload.get("client_id") or "aistudio")

    return await run_generation(
        workflow_name=workflow_name,
        mode=mode,
        template_values=template_values,
        client_id=client_id,
        job_id=job_id,
    )


def register_handlers() -> None:
    job_queue.register_handler(JobType.download_model, handle_download_model)
    job_queue.register_handler(JobType.generate, handle_generate)

