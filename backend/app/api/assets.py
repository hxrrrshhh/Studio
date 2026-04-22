from __future__ import annotations

import os
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.config import settings

router = APIRouter(prefix="/assets", tags=["assets"])


@router.post("/upload")
async def upload_asset(file: UploadFile = File(...)):
    name = (file.filename or "upload.bin").replace("\\", "_").replace("/", "_")
    data = await file.read()

    # Prefer ComfyUI input/ if managed/known.
    target_dir: Path
    if settings.comfyui_dir is not None:
        target_dir = Path(settings.comfyui_dir) / "input"
    else:
        target_dir = settings.outputs_dir / "images"

    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        out_path = (target_dir / name).resolve()
        if out_path.parent != target_dir.resolve():
            raise HTTPException(status_code=400, detail="invalid filename")
        out_path.write_bytes(data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {
        "filename": name,
        "bytes": len(data),
        "saved_to": str(out_path),
        "hint": "Use `filename` as LoadImage input in ComfyUI workflows.",
    }

