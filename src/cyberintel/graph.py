"""Knowledge graph utilities following STIX-inspired vocabulary."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

from .models import GraphEdge, GraphNode


@dataclass
class Graph:
    nodes: Dict[str, GraphNode]
    edges: List[GraphEdge]

    def __init__(self) -> None:
        self.nodes = {}
        self.edges = []

    def upsert_node(self, node: GraphNode) -> None:
        self.nodes[node.node_id] = node

    def add_edge(self, edge: GraphEdge) -> None:
        self.edges.append(edge)

    def filter_nodes(self, tipo: Optional[str] = None, pais: Optional[str] = None) -> Iterable[GraphNode]:
        for node in self.nodes.values():
            if tipo and node.tipo != tipo:
                continue
            if pais and node.atributos.get("pais") != pais:
                continue
            yield node

    def filter_edges(self, fecha_inicio: Optional[str] = None, fecha_fin: Optional[str] = None) -> Iterable[GraphEdge]:
        for edge in self.edges:
            inicio = edge.atributos.get("fecha_inicio")
            fin = edge.atributos.get("fecha_fin")
            if fecha_inicio and inicio and inicio < fecha_inicio:
                continue
            if fecha_fin and fin and fin > fecha_fin:
                continue
            yield edge

    def to_json(self) -> Dict[str, object]:
        return {
            "nodes": [
                {
                    "id": node.node_id,
                    "type": node.tipo,
                    "attributes": node.atributos,
                }
                for node in self.nodes.values()
            ],
            "edges": [
                {
                    "source": edge.source,
                    "target": edge.target,
                    "type": edge.relacion,
                    "attributes": edge.atributos,
                }
                for edge in self.edges
            ],
        }
