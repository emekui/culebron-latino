---
name: culebron-latino
description: Crea o continúa un microdrama latino (culebrón, teleserie o short-drama vertical de capítulos de 60 a 90 s) y lleva el proyecto por sus etapas: desarrollo, guion, storyboard, prompts y revisión. Úsalo cuando pidan «armemos un culebrón», «una miniserie», «un microdrama», «una teleserie para TikTok o Reels», «un short-drama», «capítulos que enganchen» o «¿en qué va la serie?».
license: MIT
---

# Culebrón Latino: la puerta de entrada

Este skill arma el proyecto y deriva cada pedido al skill que le corresponde. No escribe guiones ni prompts: eso lo hacen los demás.

## Quién hace qué

| Lo que se pide | Skill | Entregable |
|---|---|---|
| Idea, premisa, personajes, temporada, escaleta | `culebron-desarrollo` | `biblia.md`, `escaleta.md` |
| Escribir o pulir un capítulo | `culebron-guion` | `capitulos/EPxx/guion.md` |
| Fichas fijas de personajes y lugares, lista de planos | `culebron-storyboard` | `diseno-visual.md`, `capitulos/EPxx/storyboard.md` |
| Prompts de imagen y de video | `culebron-prompts` | `capitulos/EPxx/prompts.md` |
| Revisión del guion | `culebron-revision` | `capitulos/EPxx/revision-guion.md` |
| Revisión final de storyboard y prompts, antes de producir | `culebron-revision` | `capitulos/EPxx/revision.md` |

## Estructura del proyecto

```
mi-serie/
  serie.md            # ficha: título, formato, país, tono, modelo de video, reglas propias
  biblia.md           # premisa, personajes, mundo, arco de la temporada
  escaleta.md         # un bloque por capítulo: gancho, subidón, cierre
  diseno-visual.md    # fichas fijas y frases de continuidad
  capitulos/
    EP01/ guion.md  revision-guion.md  storyboard.md  prompts.md  revision.md
```

Se crea solo lo que la etapa en curso necesita. No se crean archivos vacíos de etapas futuras.

## Al empezar una serie

Completa `serie.md` con lo que el usuario ya dijo y con valores por defecto para el resto. Pregunta solo si una mala suposición cambiaría la historia entera, y como máximo una vez.

Valores por defecto:
- Formato vertical 9:16, capítulos de 60 a 90 s y temporada de 10 a 20 capítulos.
- Español del país donde ocurre la historia.
- Pocos personajes: 3 a 5 principales.
- Lugares que se repiten: 3 a 4.

Anota en `serie.md` las reglas propias del proyecto, por ejemplo marcas que no se nombran o funciones que no se pueden mostrar. Todas las etapas las leen.

## Orden natural

desarrollo → guion → revisión del guion (`revision-guion.md`) → storyboard → prompts → revisión final de storyboard y prompts (`revision.md`) → generación.

El usuario puede entrar por cualquier etapa. Si trae un guion propio, se respeta su voz y se trabaja desde ahí.

## Reglas de toda la serie

- **Ningún personaje ni rostro puede parecerse a una persona real.** Las fotos de referencia sirven solo para dar un tipo de belleza o estilo, nunca para copiar una cara.
- **Menores.** Un menor puede protagonizar un prólogo de infancia (rescate, juego, aventura), siempre protegido, sin violencia gráfica contra él y nunca en romance ni con contenido sexual. Todo romance y conflicto de pareja es entre adultos.
- **No se copian personajes, títulos, diálogos ni tramas de obras existentes.** Se usan patrones universales del género.
- **Sin subtítulos incrustados en el video**: cada red pone los suyos. El texto en pantalla va solo si es parte de la historia, como un mensaje o un letrero.
- **Antes de gastar créditos**, se presenta la lista de lo que se va a generar y cuánto cuesta.

## Estado de la serie

Cuando pregunten «¿en qué va la serie?», revisa qué archivos existen y responde en 5 líneas: capítulos escritos, con el guion revisado, con storyboard, con prompts y con la revisión final, y el siguiente paso concreto.

## Herramientas

Los scripts de `scripts/` (Python 3.9+, sin instalar nada; todos sin internet salvo `produccion.py`) revisan lo que se puede contar. No reemplazan la revisión de `culebron-revision`: solo atrapan descuadres mecánicos.

- **`python3 scripts/duracion.py capitulos/EP01/guion.md`**: estima cuántos segundos dura el capítulo, cuánto es voz en off y si se pasa o le falta para el objetivo de `serie.md` (`--objetivo 75` lo cambia; `--json` para máquinas). Córrelo cada vez que se escribe o se corta un guion, antes de pasar al storyboard.
- **`python3 scripts/revisar.py <carpeta-de-la-serie> [--capitulo EP01]`**: cruza guion, storyboard, prompts y diseño visual: personajes sin ficha o ambiguos, planos sin prompt o prompts sin plano, IDs repetidos o mal escritos, escenas que no existen, frases de continuidad (de cara, de manos y de vestuario) que no están literales, proveedores desconocidos y duración total de los planos. Córrelo después de cada storyboard y de cada `prompts.md`, y siempre antes de gastar créditos. Si termina con errores (código 1), se corrigen antes de generar.
- **`python3 scripts/panel.py <carpeta-de-la-serie> [--puerto 8765] [--no-abrir]`**: abre en el navegador un panel local, solo de lectura, para quien dirige la serie: avance y siguiente paso por capítulo, las dos revisiones (guion y final), fichas de personajes y lugares con sus imágenes, guion con sus planos y prompts lado a lado, la revisión automática, los costos de `produccion/registro.jsonl` y el taller de la historia (temporada en tarjetas, hilos de siembras y cosechas, cachetadas por capítulo y tarjetas del skill con filtro por país y tipo). Solo se ve en este computador (127.0.0.1, con una llave en el enlace que imprime la terminal); Ctrl+C lo cierra.
- **`python3 scripts/produccion.py plan <carpeta-de-la-serie> --capitulo EP01 [--planos P01-03,P01-04] [--proveedor seedance|kling-api|kling-mcp] [--sin-guardar]`**: el único script que se conecta a internet, y solo para generar. Arma la cola de videos desde `prompts.md`, agrupada por proveedor, y muestra el costo **estimado** y la frase exacta `CONFIRMO <hash>`. Si faltan cuadros iniciales (`produccion/EP01/cuadros/P01-01.png`), igual muestra la lista y el costo con el aviso «falta el cuadro inicial», pero no da la frase de confirmación y `ejecutar` no genera nada hasta que estén. `--sin-guardar` solo muestra: no escribe nada en la serie. Recién cuando el autor la escribe: `produccion.py ejecutar <serie> --plan <hash> --confirmo <hash>` envía, espera, descarga a `produccion/EP01/` y anota cada trabajo en `produccion/registro.jsonl`; `produccion.py estado <serie>` resume lo gastado y lo rechazado. Llaves solo por variables de entorno (`BYTEPLUS_ARK_API_KEY`, `KLING_ACCESS_KEY`, `KLING_SECRET_KEY`); el proveedor de cada plano sale de `- Proveedor:` en su bloque de `prompts.md`; si no lo tiene, de `serie.md` (`Producción: seedance | kling-api | kling-mcp`); `--proveedor` fuerza uno para todo el plan.

Los formatos exactos que leen están en `referencias/formatos.md`.

Método derivado de Drama Skills (zenstory-ai, MIT).
