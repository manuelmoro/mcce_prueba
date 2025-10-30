"""Interactive map data preparation and filtering."""
from __future__ import annotations

from typing import Dict, List

from .models import GeoLayer, GeoPoint


class GeoService:
    """Manages geospatial layers and filters for the interactive map."""

    def __init__(self) -> None:
        self.layers: Dict[str, GeoLayer] = {}

    def register_layer(self, layer: GeoLayer) -> None:
        self.layers[layer.nombre] = layer

    def filter_points(self, tipo: str | None = None, pais: str | None = None) -> List[GeoPoint]:
        puntos: List[GeoPoint] = []
        for layer in self.layers.values():
            for punto in layer.puntos:
                if tipo and punto.tipo != tipo:
                    continue
                if pais and punto.pais != pais:
                    continue
                puntos.append(punto)
        return puntos

    def export_geojson(self) -> Dict[str, object]:
        features = []
        for layer in self.layers.values():
            for feature in layer.to_geojson()["features"]:
                feature["properties"]["layer"] = layer.nombre
                features.append(feature)
        return {"type": "FeatureCollection", "features": features}
