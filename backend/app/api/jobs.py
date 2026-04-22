from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.tasks.job_queue import job_queue

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("")
def list_jobs():
    return {"jobs": [j.model_dump(mode="json") for j in job_queue.list_jobs()]}


@router.get("/{job_id}")
def get_job(job_id: str):
    j = job_queue.get_job(job_id)
    if j is None:
        raise HTTPException(status_code=404, detail="job not found")
    return j.model_dump(mode="json")


@router.post("/{job_id}/cancel")
def cancel(job_id: str):
    ok = job_queue.cancel(job_id)
    return {"ok": ok}

