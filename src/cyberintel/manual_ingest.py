"""Manual document ingestion and NLP extraction staging."""
from __future__ import annotations

from datetime import datetime
from hashlib import sha256
from pathlib import Path
from typing import Iterable

from .datalake import DataLake, ensure_directory
from .models import DocumentMetadata, IOC, NLPExtraction


class ManualIngestionService:
    """Handles manual uploads and NLP extraction flow."""

    def __init__(self, datalake: DataLake, storage_dir: Path) -> None:
        self.datalake = datalake
        self.storage_dir = storage_dir
        ensure_directory(self.storage_dir)

    def ingest_document(self, ruta_fichero: Path, usuario: str) -> DocumentMetadata:
        contenido = ruta_fichero.read_bytes()
        hash_val = sha256(contenido).hexdigest()
        destino = self.storage_dir / ruta_fichero.name
        destino.write_bytes(contenido)
        metadata = DocumentMetadata(
            document_id=hash_val,
            nombre=ruta_fichero.name,
            hash_sha256=hash_val,
            usuario=usuario,
            fecha_carga=datetime.utcnow(),
            ruta=str(destino),
        )
        self.datalake.add_document(metadata)
        return metadata

    def stage_extractions(
        self,
        document: DocumentMetadata,
        iocs: Iterable[IOC],
        actores: Iterable[str],
        ttps: Iterable[str],
        palabras_clave: Iterable[str],
        confianza: float,
    ) -> NLPExtraction:
        extraction = NLPExtraction(
            document_id=document.document_id,
            confianza=confianza,
            iocs=list(iocs),
            actores=list(actores),
            ttps=list(ttps),
            palabras_clave=list(palabras_clave),
        )
        self.datalake.stage_extraction(extraction)
        return extraction
