"""Automatic actor report generation for scheduled and trigger-based workflows."""
from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional

from .datalake import DataLake
from .models import ActorProfile, IOC, ReportSchedule, TriggerRule


class ReportGenerator:
    """Generates reports combining actor data and correlated sources."""

    def __init__(self, datalake: DataLake) -> None:
        self.datalake = datalake

    def generate_actor_report(self, actor_id: str) -> Dict[str, object]:
        actor = self.datalake.actor_profiles.get(actor_id)
        if not actor:
            raise KeyError(f"Actor {actor_id} no encontrado")
        campaigns = self.datalake.campaigns_for_actor(actor_id)
        related_iocs = [ioc for ioc in self.datalake.iter_iocs() if ioc.metadata.get("actor_id") == actor_id]
        enrichments = [r for r in self.datalake.enrichments if r.entidad_id == actor_id]
        return {
            "actor": actor,
            "campanas": campaigns,
            "iocs": related_iocs,
            "enriquecimientos": enrichments,
        }

    def generate_if_due(self, referencia: Optional[datetime] = None) -> List[Dict[str, object]]:
        referencia = referencia or datetime.utcnow()
        generated: List[Dict[str, object]] = []
        for schedule in self.datalake.list_report_schedules():
            if schedule.needs_generation(referencia):
                generated.append(self.generate_actor_report(schedule.actor_id))
                schedule.ultimo_envio = referencia
        return generated

    def process_triggers(self, ioc: IOC) -> List[Dict[str, object]]:
        reports: List[Dict[str, object]] = []
        for trigger in self.datalake.list_triggers():
            if trigger.matches(ioc) and ioc.metadata.get("actor_id") == trigger.actor_id:
                reports.append(self.generate_actor_report(trigger.actor_id))
        return reports

    def export_report(self, report: Dict[str, object], formato: str) -> str:
        formato = formato.lower()
        if formato not in {"pdf", "markdown", "word"}:
            raise ValueError("Formato de exportación no soportado")
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
        return f"reporte_{report['actor'].actor_id}_{timestamp}.{self._extension(formato)}"

    @staticmethod
    def _extension(formato: str) -> str:
        return {
            "pdf": "pdf",
            "markdown": "md",
            "word": "docx",
        }[formato]
