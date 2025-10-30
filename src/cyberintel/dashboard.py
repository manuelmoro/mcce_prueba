"""Dashboard generation utilities."""
from __future__ import annotations

from .datalake import DataLake
from .models import DashboardStats


def build_dashboard(datalake: DataLake) -> DashboardStats:
    raw = datalake.compute_dashboard()
    return DashboardStats(
        timeline_por_mes=list(raw["timeline_por_mes"].items()),
        top_stealers=list(raw["top_stealers"].items()),
    )
