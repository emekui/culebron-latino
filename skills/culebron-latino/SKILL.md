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
| Revisión antes de producir | `culebron-revision` | `capitulos/EPxx/revision.md` |

## Estructura del proyecto

```
mi-serie/
  serie.md            # ficha: título, formato, país, tono, modelo de video, reglas propias
  biblia.md           # premisa, personajes, mundo, arco de la temporada
  escaleta.md         # un bloque por capítulo: gancho, subidón, cierre
  diseno-visual.md    # fichas fijas y frases de continuidad
  capitulos/
    EP01/ guion.md  storyboard.md  prompts.md  revision.md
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

desarrollo → guion → revisión del guion → storyboard → prompts → revisión final → generación (fuera de este skill).

El usuario puede entrar por cualquier etapa. Si trae un guion propio, se respeta su voz y se trabaja desde ahí.

## Reglas de toda la serie

- **Ningún personaje ni rostro puede parecerse a una persona real.** Las fotos de referencia sirven solo para dar un tipo de belleza o estilo, nunca para copiar una cara.
- **Romance, violencia y conflicto, solo entre adultos.** Si aparece un menor, va de fondo, protegido y nunca en peligro con fines de morbo.
- **No se copian personajes, títulos, diálogos ni tramas de obras existentes.** Se usan patrones universales del género.
- **Sin subtítulos incrustados en el video**: cada red pone los suyos. El texto en pantalla va solo si es parte de la historia, como un mensaje o un letrero.
- **Antes de gastar créditos**, se presenta la lista de lo que se va a generar y cuánto cuesta.

## Estado de la serie

Cuando pregunten «¿en qué va la serie?», revisa qué archivos existen y responde en 5 líneas: capítulos escritos, revisados, con storyboard y con prompts, y el siguiente paso concreto.

Método derivado de Drama Skills (zenstory-ai, MIT).
