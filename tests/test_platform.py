from datetime import datetime
from pathlib import Path

from cyberintel.chat import ChatService
from cyberintel.datalake import DataLake
from cyberintel.enrichment import EnrichmentService
from cyberintel.geo import GeoService
from cyberintel.ingestion import IngestionPipeline
from cyberintel.manual_ingest import ManualIngestionService
from cyberintel.models import (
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
from cyberintel.multimedia import MultimediaProcessor
from cyberintel.notifications import DEFAULT_TEMPLATE, NotificationService
from cyberintel.reports import ReportGenerator
from cyberintel.dashboard import build_dashboard


class DummyFeed:
    def __init__(self, alerts):
        self.alerts = alerts

    def fetch_alerts(self):
        return self.alerts


class DummyAD:
    def __init__(self, mapping):
        self.mapping = {k.lower(): v for k, v in mapping.items()}

    def resolve_user(self, email: str) -> UserStatus:
        return UserStatus(email=email, activo=self.mapping.get(email.lower(), False), atributos={})


class DummySpeech:
    def transcribe(self, media_path: str) -> str:
        return "texto de prueba"


class DummyTranslator:
    def translate(self, text: str, target_language: str) -> str:
        return f"{text}-{target_language}"


class DummyProvider:
    name = "Dummy"

    def can_enrich(self, ioc: IOC) -> bool:
        return True

    def enrich(self, ioc: IOC):
        return {"pais": "España"}


def test_end_to_end_flow(tmp_path: Path) -> None:
    datalake = DataLake(storage_dir=tmp_path)

    notification_service = NotificationService()
    notification_service.register_template(DEFAULT_TEMPLATE)

    feed = DummyFeed([
        {
            "email": "user@example.com",
            "fuente_leak": "FeedX",
            "fecha_leak": datetime.utcnow().isoformat(),
            "tipo_credencial": "password",
            "tipo_stealer": "Redline",
            "contexto_adicional": {},
        }
    ])
    ad = DummyAD({"user@example.com": True})

    pipeline = IngestionPipeline(
        datalake,
        feed,
        ad,
        notification_builder=lambda leak, status: notification_service.build_notification(
            leak, status, template_id=DEFAULT_TEMPLATE.template_id
        ),
    )
    notifications = pipeline.run()
    assert len(notifications) == 1
    assert datalake.leaks_by_email("user@example.com")

    dashboard = build_dashboard(datalake)
    assert dashboard.timeline_por_mes
    assert dashboard.top_stealers[0][0] == "Redline"

    actor = ActorProfile(actor_id="actor-1", nombre="APT", pais_origen="Rusia", descripcion="demo")
    datalake.upsert_actor(actor)
    datalake.upsert_campaign(
        Campaign(
            campaign_id="camp-1",
            actor_id="actor-1",
            nombre="Campaña",
            fecha_inicio=datetime(2024, 1, 1),
            fecha_fin=None,
            ttp=["T1059"],
            descripcion="desc",
        )
    )

    ioc = IOC(
        ioc_id="ioc-1",
        tipo="ip",
        valor="8.8.8.8",
        severidad="alta",
        fuente="RecordedFuture",
        metadata={"actor_id": "actor-1"},
    )
    datalake.upsert_ioc(ioc)

    enrichment_service = EnrichmentService(datalake)
    enrichment_service.register(DummyProvider())
    enrichment_service.enrich_ioc(ioc)
    assert datalake.enrichments_for_entity("ioc-1")

    datalake.add_report_schedule(ReportSchedule(actor_id="actor-1", periodicidad_dias=1))
    datalake.add_trigger(TriggerRule(actor_id="actor-1", severidad_minima="media"))

    generator = ReportGenerator(datalake)
    assert generator.generate_if_due()
    assert generator.process_triggers(ioc)

    geo_service = GeoService()
    geo_service.register_layer(
        GeoLayer(
            nombre="Infraestructura",
            puntos=[GeoPoint(entity_id="ioc-1", tipo="IP", latitud=40.4, longitud=-3.7, pais="España", metadata={})],
        )
    )
    export = geo_service.export_geojson()
    assert export["features"]

    manual_service = ManualIngestionService(datalake, storage_dir=tmp_path / "manual")
    sample = tmp_path / "doc.txt"
    sample.write_text("contenido", encoding="utf-8")
    document = manual_service.ingest_document(sample, usuario="analista")
    manual_service.stage_extractions(document, iocs=[ioc], actores=["actor-1"], ttps=["T1059"], palabras_clave=["clave"], confianza=0.9)
    assert datalake.list_pending_extractions()

    multimedia = MultimediaProcessor(datalake, speech_to_text=DummySpeech(), translator=DummyTranslator())
    request = MediaAnalysisRequest(media_id="media-1", tipo="audio", origen="OSINT", fecha_ingesta=datetime.utcnow())
    multimedia.process_audio(request, media_path="audio.wav")
    assert datalake.multimedia

    chat_service = ChatService(datalake)
    chat_service.create_session("session-1", actor_id="actor-1")
    chat_service.post_message("session-1", author="analista", content="hola")
    assert datalake.get_chat("session-1").mensajes
