# Cambios

## 0.2.1 — 2026-12-01
- Probado con Seedance real: un plano de 5 s a 720p (texto a video) se generó, se descargó y quedó en el registro.
- El costo de Seedance ahora se calcula con los tokens que informa BytePlus (≈ US$ 7 por millón; 5 s a 720p ≈ US$ 0,76). La estimación previa sube a US$ 0,15 por segundo.

## 0.2.0 — 2026-12-01
- Panel web local en español (`panel.py`): avance, fichas, capítulos y costos.
- `revisar.py` (cruce entre documentos) y `duracion.py` (estimación de segundos).
- `produccion.py`: Seedance (BytePlus internacional) y Kling por API, con lista de trabajos, costo estimado, confirmación escrita y registro. Kling también por MCP (`kling-mcp.md`).
- Repo instalable como plugin de Claude Code (marketplace propio) y con skills.sh.
- Formatos documentados en `skills/culebron-latino/referencias/formatos.md`.

## 0.1.0 — 2026-12-01
- Primera versión: seis skills en español (entrada, desarrollo, guion, storyboard, prompts y revisión).
- Tarjetas de telenovela venezolana y mexicana, más las adaptadas del short-drama chino.
- Guía de diálogo por país.
- Derivado de zenstory-ai/drama-skills (MIT), commit 028d869.
