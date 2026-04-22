from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import assets, generate, jobs, models, system, workflows
from app.core.config import settings
from app.tasks.handlers import register_handlers
from app.tasks.job_queue import job_queue


def create_app() -> FastAPI:
    app = FastAPI(title="AI Studio Backend", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health():
        return {"ok": True}

    app.include_router(system.router)
    app.include_router(models.router)
    app.include_router(workflows.router)
    app.include_router(assets.router)
    app.include_router(generate.router)
    app.include_router(jobs.router)

    outputs_dir = settings.outputs_dir
    outputs_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/static/outputs", StaticFiles(directory=str(outputs_dir)), name="outputs")

    @app.on_event("startup")
    async def _startup():
        register_handlers()
        job_queue.start()
        settings.workflows_dir.mkdir(parents=True, exist_ok=True)

    return app


app = create_app()

