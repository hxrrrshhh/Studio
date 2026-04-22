from __future__ import annotations

import subprocess
from typing import Any

import psutil

from app.core.config import settings


def _run_nvidia_smi() -> dict[str, Any] | None:
    try:
        cmd = [
            "nvidia-smi",
            "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu,name",
            "--format=csv,noheader,nounits",
        ]
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, timeout=1.5).strip()
        if not out:
            return None
        # Multi-GPU supported; we only return the first for now.
        first = out.splitlines()[0]
        parts = [p.strip() for p in first.split(",")]
        if len(parts) < 5:
            return None
        util, mem_used, mem_total, temp, name = parts[:5]
        return {
            "name": name,
            "utilization_gpu": float(util),
            "memory_used_mb": float(mem_used),
            "memory_total_mb": float(mem_total),
            "temperature_c": float(temp),
        }
    except Exception:
        return None


def get_system_stats() -> dict[str, Any]:
    cpu = psutil.cpu_percent(interval=None)
    vm = psutil.virtual_memory()
    # Prefer workspace drive/root on Windows; otherwise fall back to first partition.
    disk_path = str(settings.workspace_dir.anchor) if settings.workspace_dir.anchor else "/"
    try:
        disk = psutil.disk_usage(disk_path)
    except Exception:
        parts = psutil.disk_partitions(all=False)
        disk = psutil.disk_usage(parts[0].mountpoint) if parts else None

    gpu = _run_nvidia_smi()

    stats: dict[str, Any] = {
        "cpu": {"percent": cpu},
        "ram": {"percent": vm.percent, "used_gb": vm.used / (1024**3), "total_gb": vm.total / (1024**3)},
        "disk": None,
        "gpu": gpu,
    }

    if disk is not None:
        stats["disk"] = {
            "percent": disk.percent,
            "used_gb": disk.used / (1024**3),
            "total_gb": disk.total / (1024**3),
        }

    return stats

