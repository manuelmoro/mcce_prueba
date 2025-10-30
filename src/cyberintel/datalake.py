"""In-memory Data Lake abstraction used for demos and unit tests."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence

from .models import (
    ActorProfile,
    Campaign,
    ChatSession,
    CredentialLeak,
    DocumentMetadata,
    EnrichmentRecord,
    GeoLayer,
    IOC,
    MultimediaTranscript,
    NLPExtraction,
    PendingNotification,
    ReportSchedule,
    TriggerRule,
)


class DataLake:
    """Stores structured and unstructured intelligence objects."""

    def __init__(self, storage_dir: Optional[Path] = None) -> None:
        self.storage_dir = storage_dir or Path(".datalake")
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.leaks: List[CredentialLeak] = []
        self.notifications: List[PendingNotification] = []
        self.actor_profiles: Dict[str, ActorProfile] = {}
        self.campaigns: Dict[str, Campaign] = {}
        self.iocs: Dict[str, IOC] = {}
        self.enrichments: List[EnrichmentRecord] = []
        self.reports_programados: Dict[str, ReportSchedule] = {}
        self.report_triggers: List[TriggerRule] = []
        self.chat_sessions: Dict[str, ChatSession] = {}
        self.documentos: Dict[str, DocumentMetadata] = {}
        self.extracciones: Dict[str, NLPExtraction] = {}
        self.geo_layers: Dict[str, GeoLayer] = {}
        self.multimedia: Dict[str, MultimediaTranscript] = {}

    # Credential leaks -----------------------------------------------------------------
    def add_leak(self, leak: CredentialLeak) -> None:
        self.leaks.append(leak)

    def leaks_by_email(self, email: str) -> List[CredentialLeak]:
        return [leak for leak in self.leaks if leak.email.lower() == email.lower()]

    # Notifications --------------------------------------------------------------------
    def add_notification(self, notification: PendingNotification) -> None:
        self.notifications.append(notification)

    def pending_notifications(self) -> List[PendingNotification]:
        return [n for n in self.notifications if n.aprobado_en is None]

    # Actors & campaigns ---------------------------------------------------------------
    def upsert_actor(self, actor: ActorProfile) -> None:
        self.actor_profiles[actor.actor_id] = actor

    def list_actors(self) -> List[ActorProfile]:
        return list(self.actor_profiles.values())

    def upsert_campaign(self, campaign: Campaign) -> None:
        self.campaigns[campaign.campaign_id] = campaign

    def campaigns_for_actor(self, actor_id: str) -> List[Campaign]:
        return [c for c in self.campaigns.values() if c.actor_id == actor_id]

    # IOCs -----------------------------------------------------------------------------
    def upsert_ioc(self, ioc: IOC) -> None:
        self.iocs[ioc.ioc_id] = ioc

    def iter_iocs(self) -> Iterable[IOC]:
        return list(self.iocs.values())

    # Enrichment records ---------------------------------------------------------------
    def add_enrichment(self, record: EnrichmentRecord) -> None:
        self.enrichments.append(record)

    def enrichments_for_entity(self, entity_id: str) -> List[EnrichmentRecord]:
        return [r for r in self.enrichments if r.entidad_id == entity_id]

    # Reports --------------------------------------------------------------------------
    def add_report_schedule(self, schedule: ReportSchedule) -> None:
        self.reports_programados[schedule.actor_id] = schedule

    def list_report_schedules(self) -> List[ReportSchedule]:
        return list(self.reports_programados.values())

    def add_trigger(self, trigger: TriggerRule) -> None:
        self.report_triggers.append(trigger)

    def list_triggers(self) -> List[TriggerRule]:
        return list(self.report_triggers)

    # Chat sessions --------------------------------------------------------------------
    def upsert_chat(self, session: ChatSession) -> None:
        self.chat_sessions[session.session_id] = session

    def get_chat(self, session_id: str) -> Optional[ChatSession]:
        return self.chat_sessions.get(session_id)

    # Manual documents -----------------------------------------------------------------
    def add_document(self, metadata: DocumentMetadata) -> None:
        self.documentos[metadata.document_id] = metadata

    def list_documents(self) -> List[DocumentMetadata]:
        return list(self.documentos.values())

    def stage_extraction(self, extraction: NLPExtraction) -> None:
        self.extracciones[extraction.document_id] = extraction

    def list_pending_extractions(self) -> List[NLPExtraction]:
        return [e for e in self.extracciones.values() if not e.aprobado]

    def approve_extraction(self, document_id: str) -> None:
        extraction = self.extracciones[document_id]
        self.extracciones[document_id] = NLPExtraction(
            document_id=extraction.document_id,
            confianza=extraction.confianza,
            iocs=extraction.iocs,
            actores=extraction.actores,
            ttps=extraction.ttps,
            palabras_clave=extraction.palabras_clave,
            aprobado=True,
        )

    # Geo layers -----------------------------------------------------------------------
    def upsert_geo_layer(self, layer: GeoLayer) -> None:
        self.geo_layers[layer.nombre] = layer

    def list_geo_layers(self) -> List[GeoLayer]:
        return list(self.geo_layers.values())

    # Multimedia transcripts -----------------------------------------------------------
    def add_multimedia(self, transcript: MultimediaTranscript) -> None:
        self.multimedia[transcript.media_id] = transcript

    # Persistence helpers --------------------------------------------------------------
    def dump_to_directory(self) -> None:
        """Persists selected datasets to JSON files for auditing."""
        import json

        payload = {
            "leaks": [self._serialize_leak(l) for l in self.leaks],
            "iocs": [self._serialize_ioc(i) for i in self.iocs.values()],
            "enrichments": [self._serialize_enrichment(e) for e in self.enrichments],
        }
        target = self.storage_dir / f"datalake_snapshot_{datetime.utcnow().isoformat()}.json"
        target.write_text(json.dumps(payload, default=str, indent=2), encoding="utf-8")

    @staticmethod
    def _serialize_leak(leak: CredentialLeak) -> Dict[str, object]:
        return {
            "email": leak.email,
            "fuente_leak": leak.fuente_leak,
            "fecha_leak": leak.fecha_leak.isoformat(),
            "tipo_credencial": leak.tipo_credencial,
            "tipo_stealer": leak.tipo_stealer,
            "contexto_adicional": leak.contexto_adicional,
        }

    @staticmethod
    def _serialize_ioc(ioc: IOC) -> Dict[str, object]:
        return {
            "ioc_id": ioc.ioc_id,
            "tipo": ioc.tipo,
            "valor": ioc.valor,
            "severidad": ioc.severidad,
            "fuente": ioc.fuente,
            "metadata": ioc.metadata,
        }

    @staticmethod
    def _serialize_enrichment(record: EnrichmentRecord) -> Dict[str, object]:
        return {
            "entidad_id": record.entidad_id,
            "fuente_enriquecimiento": record.fuente_enriquecimiento,
            "timestamp_enriquecimiento": record.timestamp_enriquecimiento.isoformat(),
            "datos": record.datos,
        }

    # Dashboard stats ------------------------------------------------------------------
    def compute_dashboard(self) -> Dict[str, Dict[str, int]]:
        timeline: Dict[str, int] = defaultdict(int)
        top_stealers: Dict[str, int] = defaultdict(int)
        for leak in self.leaks:
            key = leak.fecha_leak.strftime("%Y-%m")
            timeline[key] += 1
            top_stealers[leak.tipo_stealer] += 1
        return {
            "timeline_por_mes": dict(sorted(timeline.items())),
            "top_stealers": dict(sorted(top_stealers.items(), key=lambda item: item[1], reverse=True)),
        }


def ensure_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
