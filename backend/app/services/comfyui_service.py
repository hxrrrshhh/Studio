from __future__ import annotations

import os
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

from app.core.config import settings
from app.core.logging import get_logger

log = get_logger(__name__)


@dataclass
class ComfyUIInfo:
    base_url: str
    managed: bool
    pid: int | None = None


class ComfyUIService:
    def __init__(self) -> None:
        self._proc: subprocess.Popen[str] | None = None

    @property
    def base_url(self) -> str:
        return f"http://{settings.comfyui_host}:{settings.comfyui_port}"

    async def is_ready(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=1.0) as client:
                r = await client.get(f"{self.base_url}/system_stats")
                return r.status_code == 200
        except Exception:
            return False

    async def ensure_running(self) -> ComfyUIInfo:
        if await self.is_ready():
            return ComfyUIInfo(base_url=self.base_url, managed=False, pid=None)

        if settings.comfyui_dir is None:
            raise RuntimeError(
                "ComfyUI is not reachable and AISTUDIO_COMFYUI_DIR is not set. "
                "Set AISTUDIO_COMFYUI_DIR to your local ComfyUI folder or start ComfyUI manually."
            )

        comfy_dir = Path(settings.comfyui_dir)
        if not comfy_dir.exists():
            raise RuntimeError(f"ComfyUI dir does not exist: {comfy_dir}")

        if self._proc is None or self._proc.poll() is not None:
            python_exe = os.environ.get("AISTUDIO_COMFYUI_PYTHON", "python")
            cmd = [python_exe, "main.py", "--listen", settings.comfyui_host, "--port", str(settings.comfyui_port)]
            log.info("Starting ComfyUI: %s (cwd=%s)", " ".join(cmd), str(comfy_dir))
            self._proc = subprocess.Popen(
                cmd,
                cwd=str(comfy_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,  # type: ignore[attr-defined]
            )

        # Wait briefly for readiness
        deadline = time.time() + 25
        while time.time() < deadline:
            if await self.is_ready():
                return ComfyUIInfo(base_url=self.base_url, managed=True, pid=self._proc.pid if self._proc else None)
            await _sleep(0.5)

        raise RuntimeError("Timed out waiting for ComfyUI to become ready.")

    async def submit_workflow(self, workflow: dict[str, Any], client_id: str) -> str:
        await self.ensure_running()
        payload = {"prompt": workflow, "client_id": client_id}
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.post(f"{self.base_url}/prompt", json=payload)
            r.raise_for_status()
            data = r.json()
            prompt_id = data.get("prompt_id")
            if not prompt_id:
                raise RuntimeError(f"Unexpected ComfyUI response: {data}")
            return str(prompt_id)

    async def get_history(self, prompt_id: str) -> dict[str, Any]:
        await self.ensure_running()
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.get(f"{self.base_url}/history/{prompt_id}")
            r.raise_for_status()
            return r.json()


async def _sleep(seconds: float) -> None:
    # Local helper to avoid importing asyncio in module global for faster import.
    import asyncio

    await asyncio.sleep(seconds)


comfyui_service = ComfyUIService()

