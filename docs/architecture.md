# Arquitectura de Referencia

La solución propuesta está organizada en servicios modulares alrededor de un Data Lake en
memoria que simula la infraestructura objetivo. Cada visión de los requerimientos se mapea con
un módulo independiente que encapsula los datos y procesos necesarios.

## Visión 1 – Gestión de Leaks y Brechas de Seguridad
* **Ingestión automática:** `ingestion.IngestionPipeline` consume `AlertFeed` y genera objetos
  `CredentialLeak` normalizados.
* **Consulta de Directorio Activo:** se abstrae mediante la interfaz `ActiveDirectoryClient` y la
  clase de ejemplo `DummyAD`.
* **Alertas y notificaciones:** `NotificationService` crea `PendingNotification` que requieren
  aprobación manual.
* **Dashboard:** `dashboard.build_dashboard` agrega métricas mensuales y por stealer.

## Visión 2 – Informes sobre Ciberactores
* **Chat:** `chat.ChatService` conserva la conversación contextual.
* **Generación de informes:** `reports.ReportGenerator` combina campañas, IOCs y
  enriquecimientos.
* **Programaciones y triggers:** `ReportSchedule` y `TriggerRule` se almacenan en el `DataLake`.
* **Exportación:** `ReportGenerator.export_report` soporta formatos PDF, Markdown y Word.

## Visión 3 – Grafo de Ciberinteligencia
* **Modelo STIX-like:** `graph.Graph` administra `GraphNode` y `GraphEdge` con atributos
  temporales.
* **Filtros:** métodos `filter_nodes` y `filter_edges` permiten segmentar por tipo, país y fechas.
* **Exportación:** `Graph.to_json` genera una estructura interoperable.

## Visión 4 – Ingesta Manual y NLP
* **Documentos:** `manual_ingest.ManualIngestionService` almacena el archivo original con hash
  SHA256 y metadatos de trazabilidad.
* **Extracciones NLP:** `NLPExtraction` permanece en staging hasta la aprobación analista.

## Visión 5 – Enriquecimiento de Datos
* **Proveedores externos:** `enrichment.EnrichmentService` registra proveedores compatibles con
  cada tipo de IOC.
* **Registro de procedencia:** los `EnrichmentRecord` conservan `fuente_enriquecimiento` y
  `timestamp_enriquecimiento`.

## Visión 6 – Visualización Geográfica
* **Capas y filtros:** `geo.GeoService` administra `GeoLayer` y expone GeoJSON para consumo de
  un mapa interactivo.

## Visión 7 – Procesamiento Multimedia
* **Transcripción y traducción:** `multimedia.MultimediaProcessor` delega a engines externos y
  almacena `MultimediaTranscript` integrados con el resto de la plataforma.

## Almacenamiento y Persistencia
* El `DataLake` opera en memoria para la demo, con capacidad de serializar snapshots JSON.
* El diseño facilita reemplazarlo por almacenes distribuidos o bases de grafos reales.

## Flujo End-to-End
1. Ingesta automática de leaks → verificación AD → notificaciones pendientes.
2. Cálculo de métricas → actualización de dashboards.
3. Enriquecimiento de IOCs y sincronización con el grafo.
4. Programación / trigger de informes y exportación.
5. Ingesta manual de documentos y extracción NLP con validación.
6. Procesamiento multimedia y correlación con entidades existentes.
7. Visualización geográfica mediante GeoJSON y grafo relacional.
