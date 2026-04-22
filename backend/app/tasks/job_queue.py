from __future__ import annotations

import asyncio
import json
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Awaitable, Callable

from app.core.config import settings
from app.core.logging import get_logger
from app.schemas.common import ErrorInfo, Job, JobStatus, JobType

log = get_logger(__name__)

JobHandler = Callable[[str, dict[str, Any]], Awaitable[dict[str, Any] | None]]


def _now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class _QueueItem:
    job_id: str
    job_type: JobType
    payload: dict[str, Any]


class JobQueue:
    def __init__(self) -> None:
        self._q: asyncio.Queue[_QueueItem] = asyncio.Queue()
        self._jobs: dict[str, Job] = {}
        self._handlers: dict[JobType, JobHandler] = {}
        self._cancel_flags: dict[str, asyncio.Event] = {}
        self._worker_task: asyncio.Task[None] | None = None
        self._history_path: Path = settings.outputs_dir / "job_history.json"

    def register_handler(self, job_type: JobType, handler: JobHandler) -> None:
        self._handlers[job_type] = handler

    def start(self) -> None:
        settings.outputs_dir.mkdir(parents=True, exist_ok=True)
        if self._worker_task is None or self._worker_task.done():
            self._worker_task = asyncio.create_task(self._worker_loop())

    def list_jobs(self) -> list[Job]:
        return sorted(self._jobs.values(), key=lambda j: j.created_at, reverse=True)

    def get_job(self, job_id: str) -> Job | None:
        return self._jobs.get(job_id)

    def cancel(self, job_id: str) -> bool:
        ev = self._cancel_flags.get(job_id)
        if ev is None:
            return False
        ev.set()
        j = self._jobs.get(job_id)
        if j and j.status in {JobStatus.queued, JobStatus.running}:
            j.status = JobStatus.cancelled
            j.finished_at = _now()
            self._persist()
        return True

    def enqueue(self, job_type: JobType, payload: dict[str, Any]) -> Job:
        job_id = uuid.uuid4().hex
        job = Job(
            id=job_id,
            type=job_type,
            status=JobStatus.queued,
            created_at=_now(),
            input=payload,
        )
        self._jobs[job_id] = job
        self._cancel_flags[job_id] = asyncio.Event()
        self._q.put_nowait(_QueueItem(job_id=job_id, job_type=job_type, payload=payload))
        self._persist()
        return job

    def is_cancelled(self, job_id: str) -> bool:
        ev = self._cancel_flags.get(job_id)
        return bool(ev and ev.is_set())

    async def _worker_loop(self) -> None:
        log.info("Job worker started (max_concurrent=%s)", settings.max_concurrent_jobs)
        sem = asyncio.Semaphore(settings.max_concurrent_jobs)
        while True:
            item = await self._q.get()
            await sem.acquire()
            asyncio.create_task(self._run_one(item, sem))

    async def _run_one(self, item: _QueueItem, sem: asyncio.Semaphore) -> None:
        try:
            job = self._jobs.get(item.job_id)
            if job is None:
                return
            if job.status == JobStatus.cancelled:
                return
            handler = self._handlers.get(item.job_type)
            if handler is None:
                job.status = JobStatus.failed
                job.finished_at = _now()
                job.message = f"No handler registered for {item.job_type}"
                self._persist()
                return

            job.status = JobStatus.running
            job.started_at = _now()
            job.progress = 0.0
            self._persist()

            result = await handler(item.job_id, item.payload)
            if job.status == JobStatus.cancelled:
                return

            job.status = JobStatus.succeeded
            job.finished_at = _now()
            job.progress = 1.0
            job.result = result or {}
            self._persist()
        except Exception as e:
            job = self._jobs.get(item.job_id)
            if job is not None:
                job.status = JobStatus.failed
                job.finished_at = _now()
                job.message = "Job failed"
                job.error = ErrorInfo(message=str(e))
                self._persist()
        finally:
            sem.release()

    def _persist(self) -> None:
        try:
            self._history_path.parent.mkdir(parents=True, exist_ok=True)
            data = [j.model_dump(mode="json") for j in self.list_jobs()[:200]]
            self._history_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except Exception:
            pass


job_queue = JobQueue()

