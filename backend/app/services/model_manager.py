from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from huggingface_hub import HfApi, snapshot_download

from app.core.config import settings


@dataclass
class ModelRecord:
    repo_id: str
    local_path: Path
    kind: str  # checkpoints|lora|video
    size_bytes: int | None = None


def _ensure_dirs() -> None:
    settings.models_dir.mkdir(parents=True, exist_ok=True)
    (settings.models_dir / "checkpoints").mkdir(parents=True, exist_ok=True)
    (settings.models_dir / "lora").mkdir(parents=True, exist_ok=True)
    (settings.models_dir / "video").mkdir(parents=True, exist_ok=True)


def list_local_models() -> list[dict[str, Any]]:
    _ensure_dirs()
    out: list[dict[str, Any]] = []
    for kind in ("checkpoints", "lora", "video"):
        base = settings.models_dir / kind
        if not base.exists():
            continue
        for p in base.glob("**/*"):
            if p.is_file() and p.suffix.lower() in {".safetensors", ".ckpt", ".pt", ".bin"}:
                rel = str(p.relative_to(settings.workspace_dir))
                out.append({"kind": kind, "path": rel, "name": p.name, "size_mb": round(p.stat().st_size / (1024**2), 2)})
    return sorted(out, key=lambda x: (x["kind"], x["name"]))


def search_models(query: str, limit: int = 20) -> list[dict[str, Any]]:
    api = HfApi(token=settings.hf_token)
    models = api.list_models(search=query, limit=limit)
    results: list[dict[str, Any]] = []
    for m in models:
        results.append(
            {
                "repo_id": m.modelId,
                "likes": getattr(m, "likes", None),
                "downloads": getattr(m, "downloads", None),
                "last_modified": getattr(m, "lastModified", None),
            }
        )
    return results


def _kind_to_dir(kind: str) -> Path:
    _ensure_dirs()
    if kind == "checkpoints":
        return settings.models_dir / "checkpoints"
    if kind == "lora":
        return settings.models_dir / "lora"
    if kind == "video":
        return settings.models_dir / "video"
    raise ValueError("kind must be one of: checkpoints, lora, video")


def download_model(
    repo_id: str,
    kind: str,
    revision: str | None = None,
    allow_patterns: Iterable[str] | None = None,
) -> Path:
    target_dir = _kind_to_dir(kind) / repo_id.replace("/", "__")
    target_dir.mkdir(parents=True, exist_ok=True)
    snapshot_download(
        repo_id=repo_id,
        revision=revision,
        local_dir=str(target_dir),
        local_dir_use_symlinks=False,
        token=settings.hf_token,
        allow_patterns=list(allow_patterns) if allow_patterns else None,
    )
    return target_dir


def maybe_install_requirements(model_dir: Path) -> dict[str, Any] | None:
    req = model_dir / "requirements.txt"
    if not req.exists():
        return None

    # Install into current interpreter environment (local studio venv).
    cmd = ["python", "-m", "pip", "install", "-r", str(req)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return {"exit_code": p.returncode, "stdout": p.stdout[-4000:], "stderr": p.stderr[-4000:]}


def write_model_metadata(model_dir: Path, repo_id: str, kind: str) -> None:
    meta = {"repo_id": repo_id, "kind": kind}
    (model_dir / ".aistudio.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

