# Plataforma de Ciberinteligencia (Referencia de Implementación)

Este repositorio contiene una implementación de referencia que demuestra cómo satisfacer los
requerimientos planteados para la plataforma integral de ciberinteligencia. El objetivo del
código es servir como base y prueba de concepto, proporcionando estructuras de datos,
servicios y flujos automatizados que cubren las siete visiones funcionales descritas.

## Estructura del proyecto

```
src/cyberintel/
├── chat.py                # Chat de analistas para consultas sobre actores
├── dashboard.py           # Agregación de métricas para el panel de control
├── datalake.py            # Data Lake en memoria con persistencia ligera
├── enrichment.py          # Enriquecimiento de IOCs con proveedores externos
├── geo.py                 # Gestión de capas y exportación GeoJSON
├── graph.py               # Construcción y filtrado del grafo de inteligencia
├── ingestion.py           # Ingesta automática de credenciales filtradas
├── main.py                # CLI de demostración end-to-end
├── manual_ingest.py       # Flujo de ingesta manual y staging NLP
├── models.py              # Modelos de dominio (credenciales, actores, IOCs, etc.)
├── multimedia.py          # Procesamiento básico de audio/video/imágenes
├── notifications.py       # Plantillas y aprobación de notificaciones
├── reports.py             # Generación programada y por triggers de informes
└── __init__.py
```

Los tests en `tests/test_platform.py` validan un flujo integrado que cubre las visiones
planteadas: ingesta automática, verificación en directorio activo, generación de dashboard,
informes, grafo, enriquecimiento, ingesta manual, multimedia y chat.

## Requisitos

* Python 3.11+
* `pytest` para ejecutar las pruebas automatizadas

## Ejecución de la demo

```bash
python -m cyberintel.main --demo
```

La demo ejecuta un flujo completo que ingesta un leak simulado, genera estadísticas,
configura informes, realiza enriquecimiento, gestiona capas geoespaciales, procesa un
documento manual y produce transcripciones multimedia.

## Ejecutar las pruebas

```bash
pytest
```

Las pruebas verifican que los componentes principales interactúan correctamente y que se
cumplen los requisitos funcionales clave de la plataforma.
