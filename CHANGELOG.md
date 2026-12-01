# Cambios

## 0.4.0 — 2026-12-02
Taller de la historia en el panel (`panel.py` + `taller.py`), sigue siendo de solo lectura, local (127.0.0.1), con llave y sin internet.
- **Temporada** (`/temporada`, acceso principal desde la portada): todos los capítulos de `escaleta.md` como tarjetas (Arranque, Quiere, Choca con, Giro, Subidón y Corte), con la foto `imagenes/epNN.jpg|png` si existe y el estado de guion, storyboard, prompts y revisiones; agrupados por los escalones de temporada. Una columna en celular, grilla en escritorio.
- **Hilos** (`/hilos`): siembras y cosechas como línea de tiempo de capítulos (CSS, sin JS), con avisos de hilos sin cosecha; debajo, el ritmo de favores de la escaleta o de la biblia.
- **Cachetadas** (`/cachetadas`): lectura automática de quién humilla, quién gana y si el Subidón es una revancha en público; avisa los capítulos sin Subidón o sin Corte.
- **Tarjetas** (`/tarjetas`): las tarjetas de género, ambiente, mitología y mecánica del skill instalado, renderizadas y con filtro por país, por tipo y «solo las de esta serie». La portada destaca las que usa la serie según `serie.md`, `biblia.md` o su README.
- Markdown mínimo y seguro (títulos, listas, tablas, citas, negritas) con todo el texto escapado. `culebron_lib.leer_escaleta`, `leer_tablas_md`, `leer_favores_biblia` y `personajes_biblia`.
- Pruebas nuevas con `ejemplos/la-deuda-del-arrayan` y con la serie mínima de pruebas.

## 0.3.0 — 2026-12-01
Correcciones a partir de la serie de ejemplo `ejemplos/la-deuda-del-arrayan/`.
- `produccion.py plan` ya no falla sin cuadros iniciales: lista y cotiza igual con el aviso «falta el cuadro inicial» y no da la frase de confirmación; `ejecutar` sigue negándose a generar. Nueva opción `--sin-guardar`, que no escribe nada en la serie.
- Proveedor por plano: `- Proveedor: seedance | kling-api | kling-mcp` en `prompts.md` manda sobre `serie.md` (`--proveedor` fuerza todo el plan); `plan` agrupa por proveedor y `ejecutar` envía cada plano a su proveedor. `- Modelo:` es el ID exacto del modelo de ese plano. Regla en `culebron-prompts`: caras realistas por Kling, planos sin cara por Seedance. `Precio kling:` de `serie.md` ahora se lee.
- `resolver_personaje`: la coincidencia exacta con nombre o alias gana; los alias cuentan antes de declarar un nombre ambiguo, y `revisar.py` explica la ambigüedad. Documentado en `formatos.md`.
- Regla de menores unificada en todos los archivos: un menor puede protagonizar un prólogo de infancia (rescate, juego, aventura), siempre protegido, sin violencia gráfica contra él y nunca en romance ni con contenido sexual; todo romance y conflicto de pareja es entre adultos.
- Desarrollo: «la mecánica de la deuda + 1 tarjeta regional» en vez de «1 tarjeta de mitología». Nueva tarjeta de ambiente `ambientes/chile-chiloe-isla.md`.
- IDs de escena: solo el formato `EP01-E03` en ejemplos y referencias (el script sigue leyendo formas abreviadas con aviso).
- El cierre del storyboard se llama siempre `## Resumen del capítulo`.
- Planos de solo manos: `En cuadro: manos de Elías` (o `Personajes: Elías (solo manos)`). `revisar.py` no pide la frase de cara, pero sí la `Frase de manos` de la ficha y la del vestuario citado.
- Dos revisiones por capítulo: `revision-guion.md` (guion, /40) y `revision.md` (final, storyboard y prompts: continuidad, factibilidad, riesgos y costo, /30). `culebron-revision` cubre las dos; el panel y `culebron_lib` leen las dos.
- Saltos de tiempo sin texto incrustado (corte por objeto o mano, voz en off, luz o vestuario) en `culebron-guion` y `culebron-storyboard`; `[TEXTO EN PANTALLA]` solo para letreros o mensajes de la historia.
- Seedance cobra mínimo 3 s por video, en `modelos.md` y en el cálculo; el storyboard aconseja agrupar los planos cortos del mismo cuadro o generar 3 s y recortar.
- Reglas de ahorro: menos planos y más largos (4 a 6 s), borradores en 480p, planos de ambiente reutilizados y fotos con movimiento. `plan` muestra «segundos cobrados vs. segundos útiles».
- README con la sección «Ejemplo». Pruebas nuevas para todo lo anterior.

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
