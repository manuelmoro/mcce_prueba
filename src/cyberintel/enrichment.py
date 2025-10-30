"""Data enrichment workflows using external APIs."""
from __future__ import annotations

from datetime import datetime
from typing import Dict, Protocol

from .datalake import DataLake
from .models import EnrichmentRecord, IOC


class EnrichmentProvider(Protocol):
    """Protocol for enrichment providers."""

    def can_enrich(self, ioc: IOC) -> bool:
        ...

    def enrich(self, ioc: IOC) -> Dict[str, str]:
        ...

    @property
    def name(self) -> str:
        ...


class EnrichmentService:
    """Coordinates enrichment execution and storage."""

    def __init__(self, datalake: DataLake) -> None:
        self.datalake = datalake
        self.providers: Dict[str, EnrichmentProvider] = {}

    def register(self, provider: EnrichmentProvider) -> None:
        self.providers[provider.name] = provider

    def enrich_ioc(self, ioc: IOC) -> Dict[str, Dict[str, str]]:
        results: Dict[str, Dict[str, str]] = {}
        for provider in self.providers.values():
            if provider.can_enrich(ioc):
                data = provider.enrich(ioc)
                results[provider.name] = data
                record = EnrichmentRecord(
                    entidad_id=ioc.ioc_id,
                    fuente_enriquecimiento=provider.name,
                    timestamp_enriquecimiento=datetime.utcnow(),
                    datos=data,
                )
                self.datalake.add_enrichment(record)
        return results
