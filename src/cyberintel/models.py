"""Domain models for the cyber intelligence platform."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class CredentialLeak:
    """Representation of a credential leak event."""

    email: str
    fuente_leak: str
    fecha_leak: datetime
    tipo_credencial: str
    tipo_stealer: str
    contexto_adicional: Dict[str, str]


@dataclass(frozen=True)
class UserStatus:
    """Outcome of querying the active directory."""

    email: str
    activo: bool
    atributos: Dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class NotificationTemplate:
    """Reusable template for analyst approved notifications."""

    template_id: str
    subject: str
    body: str


@dataclass
class PendingNotification:
    """Notification awaiting analyst approval."""

    leak: CredentialLeak
    user_status: UserStatus
    template: NotificationTemplate
    creado_en: datetime
    aprobado_en: Optional[datetime] = None
    aprobado_por: Optional[str] = None

    def approve(self, analyst: str, timestamp: Optional[datetime] = None) -> None:
        if self.aprobado_en is not None:
            raise ValueError("La notificación ya fue aprobada")
        self.aprobado_en = timestamp or datetime.utcnow()
        self.aprobado_por = analyst


@dataclass(frozen=True)
class ActorProfile:
    """Summary information for a malicious actor."""

    actor_id: str
    nombre: str
    pais_origen: Optional[str]
    descripcion: str


@dataclass(frozen=True)
class Campaign:
    """Representation of a campaign linked to an actor."""

    campaign_id: str
    actor_id: str
    nombre: str
    fecha_inicio: Optional[datetime]
    fecha_fin: Optional[datetime]
    ttp: Sequence[str]
    descripcion: str


@dataclass(frozen=True)
class IOC:
    """Indicator of Compromise."""

    ioc_id: str
    tipo: str
    valor: str
    severidad: str
    fuente: str
    metadata: Dict[str, str]


@dataclass(frozen=True)
class EnrichmentRecord:
    """Metadata about an enrichment performed over an entity."""

    entidad_id: str
    fuente_enriquecimiento: str
    timestamp_enriquecimiento: datetime
    datos: Dict[str, str]


@dataclass(frozen=True)
class GraphNode:
    """Node in the cyber intelligence knowledge graph."""

    node_id: str
    tipo: str
    atributos: Dict[str, str]


@dataclass(frozen=True)
class GraphEdge:
    """Temporal relationship between graph nodes."""

    source: str
    target: str
    relacion: str
    atributos: Dict[str, str]


@dataclass(frozen=True)
class MultimediaTranscript:
    """Transcript generated from multimedia processing."""

    media_id: str
    tipo: str
    idioma_origen: Optional[str]
    texto: str
    traducido_es: str
    metadata: Dict[str, str]


@dataclass(frozen=True)
class DocumentMetadata:
    """Metadata for manually ingested documents."""

    document_id: str
    nombre: str
    hash_sha256: str
    usuario: str
    fecha_carga: datetime
    ruta: str


@dataclass(frozen=True)
class NLPExtraction:
    """Result of NLP pipeline awaiting validation."""

    document_id: str
    confianza: float
    iocs: Sequence[IOC]
    actores: Sequence[str]
    ttps: Sequence[str]
    palabras_clave: Sequence[str]
    aprobado: bool = False


@dataclass
class ReportSchedule:
    """Configuration for scheduled report generation."""

    actor_id: str
    periodicidad_dias: int
    ultimo_envio: Optional[datetime] = None

    def needs_generation(self, referencia: datetime) -> bool:
        if self.ultimo_envio is None:
            return True
        delta = referencia - self.ultimo_envio
        return delta.days >= self.periodicidad_dias


@dataclass
class TriggerRule:
    """Trigger that creates reports when a severe IOC is ingested."""

    actor_id: str
    severidad_minima: str

    def matches(self, ioc: IOC) -> bool:
        niveles = ["baja", "media", "alta", "critica"]
        try:
            return niveles.index(ioc.severidad.lower()) >= niveles.index(self.severidad_minima.lower())
        except ValueError:
            return False


@dataclass
class DashboardStats:
    """Aggregated statistics for dashboards."""

    timeline_por_mes: List[Tuple[str, int]]
    top_stealers: List[Tuple[str, int]]


@dataclass
class GeoPoint:
    """Representation of a geolocated entity for map visualisation."""

    entity_id: str
    tipo: str
    latitud: float
    longitud: float
    pais: Optional[str]
    metadata: Dict[str, str]


@dataclass
class GeoLayer:
    """Layer of geospatial entities."""

    nombre: str
    puntos: List[GeoPoint] = field(default_factory=list)

    def to_geojson(self) -> Dict[str, object]:
        return {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {
                        "entity_id": punto.entity_id,
                        "tipo": punto.tipo,
                        "pais": punto.pais,
                        **punto.metadata,
                    },
                    "geometry": {
                        "type": "Point",
                        "coordinates": [punto.longitud, punto.latitud],
                    },
                }
                for punto in self.puntos
            ],
        }


@dataclass
class MediaAnalysisRequest:
    """Request object used to trace multimedia processing."""

    media_id: str
    tipo: str
    origen: str
    fecha_ingesta: datetime


@dataclass
class ChatMessage:
    """Message exchanged in the analyst chat interface."""

    author: str
    content: str
    timestamp: datetime


@dataclass
class ChatSession:
    """History of chat interactions for actor investigation."""

    session_id: str
    actor_id: Optional[str]
    mensajes: List[ChatMessage] = field(default_factory=list)

    def add_message(self, author: str, content: str, timestamp: Optional[datetime] = None) -> None:
        self.mensajes.append(ChatMessage(author=author, content=content, timestamp=timestamp or datetime.utcnow()))
