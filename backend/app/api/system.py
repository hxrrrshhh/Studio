from __future__ import annotations

from fastapi import APIRouter

from app.services.system_monitor import get_system_stats

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/stats")
def system_stats():
    return get_system_stats()

