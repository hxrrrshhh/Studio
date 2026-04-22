from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.core.config import settings

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.get("")
def list_workflows():
    settings.workflows_dir.mkdir(parents=True, exist_ok=True)
    files = sorted([p.name for p in settings.workflows_dir.glob("*.json")])
    return {"workflows": files}


@router.get("/{name}")
def get_workflow(name: str):
    p = (settings.workflows_dir / name).resolve()
    if p.parent != settings.workflows_dir.resolve() or not p.exists():
        raise HTTPException(status_code=404, detail="workflow not found")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"invalid json: {e}")


class SaveWorkflowRequest(BaseModel):
    name: str = Field(..., examples=["my_workflow.json"])
    workflow: dict[str, Any]


@router.post("")
def save_workflow(req: SaveWorkflowRequest):
    if not req.name.endswith(".json"):
        raise HTTPException(status_code=400, detail="name must end with .json")
    settings.workflows_dir.mkdir(parents=True, exist_ok=True)
    p = (settings.workflows_dir / req.name).resolve()
    if p.parent != settings.workflows_dir.resolve():
        raise HTTPException(status_code=400, detail="invalid name")
    p.write_text(json.dumps(req.workflow, indent=2), encoding="utf-8")
    return {"ok": True, "name": req.name}

