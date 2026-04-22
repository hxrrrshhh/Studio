from __future__ import annotations

import base64
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

import httpx

from app.core.config import settings
from app.core.logging import get_logger
from app.services.comfyui_service import comfyui_service

log = get_logger(__name__)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def load_workflow(name: str) -> dict[str, Any]:
    p = (settings.workflows_dir / name).resolve()
    if p.parent != settings.workflows_dir.resolve() or not p.exists():
        raise FileNotFoundError(name)
    return json.loads(p.read_text(encoding="utf-8"))


def apply_template(workflow: dict[str, Any], values: dict[str, Any]) -> dict[str, Any]:
    # Simple deep replace for string values like "{{prompt}}"
    def _walk(x: Any) -> Any:
        if isinstance(x, dict):
            return {k: _walk(v) for k, v in x.items()}
        if isinstance(x, list):
            return [_walk(v) for v in x]
        if isinstance(x, str):
            out = x
            for k, v in values.items():
                out = out.replace(f"{{{{{k}}}}}", str(v))
            return out
        return x

    return _walk(workflow)


async def wait_for_outputs(prompt_id: str, timeout_s: float = 300.0) -> dict[str, Any]:
    # Poll /history until prompt_id exists and has outputs
    import asyncio
    import time

    deadline = time.time() + timeout_s
    last: dict[str, Any] | None = None
    while time.time() < deadline:
        hist = await comfyui_service.get_history(prompt_id)
        last = hist
        # ComfyUI returns {prompt_id: {...}} or {} depending on version
        if prompt_id in hist:
            return hist[prompt_id]
        if hist:
            # sometimes the server returns directly the object for that id
            return hist
        await asyncio.sleep(0.7)
    raise TimeoutError(f"Timed out waiting for ComfyUI outputs (prompt_id={prompt_id}). Last={last}")


async def download_comfy_asset(filename: str, subfolder: str, folder_type: str) -> bytes:
    # /view?filename=...&subfolder=...&type=output
    params = {"filename": filename, "subfolder": subfolder, "type": folder_type}
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.get(f"{comfyui_service.base_url}/view", params=params)
        r.raise_for_status()
        return r.content


async def run_generation(
    workflow_name: str,
    mode: Literal["image", "video"],
    template_values: dict[str, Any],
    client_id: str,
    job_id: str | None = None,
) -> dict[str, Any]:
    workflow = load_workflow(workflow_name)
    workflow = apply_template(workflow, template_values)
    prompt_id = await comfyui_service.submit_workflow(workflow=workflow, client_id=client_id)

    hist = await wait_for_outputs(prompt_id)

    # Collect saved files from SaveImage/SaveVideo nodes if present.
    saved: list[str] = []
    outputs = hist.get("outputs", {}) if isinstance(hist, dict) else {}
    for _node_id, node_out in outputs.items():
        for key in ("images", "gifs", "videos"):
            for item in node_out.get(key, []) if isinstance(node_out, dict) else []:
                filename = item.get("filename")
                subfolder = item.get("subfolder", "")
                ftype = item.get("type", "output")
                if filename:
                    data = await download_comfy_asset(filename=filename, subfolder=subfolder, folder_type=ftype)
                    if mode == "image":
                        out_dir = settings.outputs_dir / "images"
                    else:
                        out_dir = settings.outputs_dir / "videos"
                    out_dir.mkdir(parents=True, exist_ok=True)
                    out_path = out_dir / filename
                    out_path.write_bytes(data)
                    saved.append(str(out_path.relative_to(settings.workspace_dir)))

    # Fallback: if nothing was saved, keep the prompt_id for debugging.
    return {"prompt_id": prompt_id, "saved": saved, "mode": mode, "job_id": job_id}

