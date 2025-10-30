"""Command line interface demonstrating end-to-end flows."""
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable

from .chat import ChatService
from .datalake import DataLake
from .dashboard import build_dashboard
from .enrichment import EnrichmentProvider, EnrichmentService
from .geo import GeoService
from .ingestion import IngestionPipeline
from .manual_ingest import ManualIngestionService
from .models import (
    ActorProfile,
    Campaign,
    GeoLayer,
    GeoPoint,
    IOC,
    MediaAnalysisRequest,
    ReportSchedule,
    TriggerRule,
    UserStatus,
)
from .multimedia import MultimediaProcessor, SpeechToTextEngine, TranslationService
from .notifications import DEFAULT_TEMPLATE, NotificationService
from .reports import ReportGenerator


class DummyFeed:
    """Simple alert feed used for demonstrations."""

    def __init__(self, alerts: Iterable[Dict[str, object]]) -> None:
        self.alerts = list(alerts)

    def fetch_alerts(self) -> Iterable[Dict[str, object]]:
        return self.alerts


class DummyAD:
    """Active Directory stub backed by a dictionary."""

    def __init__(self, usuarios: Dict[str, bool]) -> None:
        self.usuarios = {k.lower(): v for k, v in usuarios.items()}

    def resolve_user(self, email: str) -> UserStatus:
        activo = self.usuarios.get(email.lower(), False)
        return UserStatus(email=email, activo=activo, atributos={"departamento": "Seguridad" if activo else "Desconocido"})


class DummySpeech(SpeechToTextEngine):
    def transcribe(self, media_path: str) -> str:
        return f"Transcripción simulada de {media_path}"


class DummyTranslator(TranslationService):
    def translate(self, text: str, target_language: str) -> str:
        return f"[{target_language}] {text}"


class GeoIPProvider(EnrichmentProvider):
    name = "GeoIP"

    def can_enrich(self, ioc: IOC) -> bool:
        return ioc.tipo.lower() in {"ip", "dominio"}

    def enrich(self, ioc: IOC) -> Dict[str, str]:
        return {"pais": ioc.metadata.get("pais", "Desconocido"), "ciudad": ioc.metadata.get("ciudad", "-")}


def demo() -> None:
    datalake = DataLake()
    notification_service = NotificationService()
    notification_service.register_template(DEFAULT_TEMPLATE)

    alerts = [
        {
            "email": "victima@example.com",
            "fuente_leak": "FeedX",
            "fecha_leak": datetime.utcnow().isoformat(),
            "tipo_credencial": "password",
            "tipo_stealer": "Redline",
            "contexto_adicional": {"ip": "1.2.3.4"},
        }
    ]
    feed = DummyFeed(alerts)
    ad = DummyAD({"victima@example.com": True})

    pipeline = IngestionPipeline(
        datalake=datalake,
        feed=feed,
        ad_client=ad,
        notification_builder=lambda leak, status: notification_service.build_notification(
            leak, status, template_id=DEFAULT_TEMPLATE.template_id
        ),
    )
    pipeline.run()

    dashboard = build_dashboard(datalake)
    print("Dashboard timeline:", dashboard.timeline_por_mes)
    print("Top stealers:", dashboard.top_stealers)

    actor = ActorProfile(actor_id="actor-1", nombre="APT Demo", pais_origen="Rusia", descripcion="Actor de ejemplo")
    datalake.upsert_actor(actor)
    datalake.upsert_campaign(
        Campaign(
            campaign_id="camp-1",
            actor_id=actor.actor_id,
            nombre="Campaña Demo",
            fecha_inicio=datetime(2024, 1, 1),
            fecha_fin=None,
            ttp=["T1059"],
            descripcion="Actividad simulada",
        )
    )

    enrichment_service = EnrichmentService(datalake)
    enrichment_service.register(GeoIPProvider())
    sample_ioc = IOC(
        ioc_id="ioc-1",
        tipo="ip",
        valor="8.8.8.8",
        severidad="alta",
        fuente="RecordedFuture",
        metadata={"pais": "Estados Unidos", "actor_id": actor.actor_id},
    )
    datalake.upsert_ioc(sample_ioc)
    enrichment_service.enrich_ioc(sample_ioc)

    datalake.add_report_schedule(ReportSchedule(actor_id=actor.actor_id, periodicidad_dias=7))
    datalake.add_trigger(TriggerRule(actor_id=actor.actor_id, severidad_minima="alta"))

    report_generator = ReportGenerator(datalake)
    generated = report_generator.generate_if_due()
    print("Reportes programados generados:", [r["actor"].nombre for r in generated])
    triggered = report_generator.process_triggers(sample_ioc)
    print("Reportes por trigger:", [r["actor"].nombre for r in triggered])
    if generated:
        print("Exportado como:", report_generator.export_report(generated[0], formato="markdown"))

    geo_service = GeoService()
    geo_service.register_layer(
        GeoLayer(
            nombre="Infraestructuras",
            puntos=[
                GeoPoint(
                    entity_id="infra-1",
                    tipo="IP",
                    latitud=40.4168,
                    longitud=-3.7038,
                    pais="España",
                    metadata={"descripcion": "Infraestructura sospechosa"},
                )
            ],
        )
    )
    print("GeoJSON:", geo_service.export_geojson())

    manual_service = ManualIngestionService(datalake, storage_dir=Path(".manual"))
    ejemplo = Path("ejemplo.txt")
    ejemplo.write_text("Contenido de inteligencia", encoding="utf-8")
    documento = manual_service.ingest_document(ejemplo, usuario="analista")
    manual_service.stage_extractions(
        documento,
        iocs=[sample_ioc],
        actores=[actor.actor_id],
        ttps=["T1059"],
        palabras_clave=["phishing"],
        confianza=0.85,
    )

    multimedia = MultimediaProcessor(datalake, speech_to_text=DummySpeech(), translator=DummyTranslator())
    request = MediaAnalysisRequest(media_id="media-1", tipo="audio", origen="OSINT", fecha_ingesta=datetime.utcnow())
    multimedia.process_audio(request, media_path="llamada.wav")

    chat_service = ChatService(datalake)
    chat_service.create_session("session-1", actor_id=actor.actor_id)
    chat_service.post_message("session-1", author="analista", content="Solicitar informe actualizado")

    ejemplo.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Demostración de la plataforma de ciberinteligencia")
    parser.add_argument("--demo", action="store_true", help="Ejecuta un flujo de demostración")
    args = parser.parse_args()
    if args.demo:
        demo()
    else:
        parser.print_help()
