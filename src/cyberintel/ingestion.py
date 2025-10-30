"""Automation logic for ingesting credential leaks and security alerts."""
from __future__ import annotations

from datetime import datetime
from typing import Callable, Dict, Iterable, List, Protocol

from .datalake import DataLake
from .models import CredentialLeak, PendingNotification, UserStatus


class ActiveDirectoryClient(Protocol):
    """Protocol used to query the Active Directory in tests or implementations."""

    def resolve_user(self, email: str) -> UserStatus:
        ...


class AlertFeed(Protocol):
    """Protocol implemented by feed connectors."""

    def fetch_alerts(self) -> Iterable[Dict[str, object]]:
        ...


class IngestionPipeline:
    """Coordinates the ingestion pipeline described in the requirements."""

    def __init__(
        self,
        datalake: DataLake,
        feed: AlertFeed,
        ad_client: ActiveDirectoryClient,
        notification_builder: Callable[[CredentialLeak, UserStatus], PendingNotification],
    ) -> None:
        self.datalake = datalake
        self.feed = feed
        self.ad_client = ad_client
        self.notification_builder = notification_builder

    def run(self) -> List[PendingNotification]:
        """Executes the pipeline returning notifications requiring approval."""
        notifications: List[PendingNotification] = []
        for raw in self.feed.fetch_alerts():
            leak = self._parse_leak(raw)
            self.datalake.add_leak(leak)
            status = self.ad_client.resolve_user(leak.email)
            if status.activo:
                notification = self.notification_builder(leak, status)
                self.datalake.add_notification(notification)
                notifications.append(notification)
        return notifications

    def _parse_leak(self, raw: Dict[str, object]) -> CredentialLeak:
        fecha = raw.get("fecha_leak")
        if isinstance(fecha, str):
            fecha_leak = datetime.fromisoformat(fecha)
        elif isinstance(fecha, datetime):
            fecha_leak = fecha
        else:
            raise ValueError("fecha_leak no válida en la alerta")
        return CredentialLeak(
            email=str(raw["email"]).lower(),
            fuente_leak=str(raw["fuente_leak"]),
            fecha_leak=fecha_leak,
            tipo_credencial=str(raw["tipo_credencial"]),
            tipo_stealer=str(raw.get("tipo_stealer", "desconocido")),
            contexto_adicional={k: str(v) for k, v in raw.get("contexto_adicional", {}).items()},
        )
