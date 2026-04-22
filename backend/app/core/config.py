from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AISTUDIO_", env_file=".env", extra="ignore")

    # Paths
    workspace_dir: Path = Path(__file__).resolve().parents[3]
    models_dir: Path = workspace_dir / "models"
    outputs_dir: Path = workspace_dir / "outputs"
    workflows_dir: Path = workspace_dir / "workflows"

    # ComfyUI
    comfyui_dir: Path | None = None  # set AISTUDIO_COMFYUI_DIR or leave None to run external ComfyUI
    comfyui_host: str = "127.0.0.1"
    comfyui_port: int = 8188

    # Hugging Face
    hf_token: str | None = None

    # Backend
    api_host: str = "127.0.0.1"
    api_port: int = 8787

    # Queue
    max_concurrent_jobs: int = 1


settings = Settings()

