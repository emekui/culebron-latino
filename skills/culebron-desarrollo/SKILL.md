---
name: culebron-desarrollo
description: Convierte una idea, un tema o un argumento suelto en la biblia de una serie de microdramas verticales (60 a 90 s por capítulo) y su escaleta capítulo a capítulo, con el pulso de la telenovela latinoamericana y el ritmo de los short-dramas. Úsalo cuando pidan «armar una serie», «tengo una premisa», «hazme la escaleta», «biblia de personajes», «microdrama», «culebrón», «teleserie», «novela corta para redes», «capítulos verticales» o «adaptar esta historia a mi ciudad». No escribe guiones escena por escena ni prompts de video.
license: MIT
---

# Culebrón Latino: desarrollo

Lleva una idea cruda a dos documentos que cualquier guionista o productor puede tomar: la **biblia** (quién, qué quiere, qué lo frena, qué secreto explota) y la **escaleta** (qué pasa en cada capítulo de 60 a 90 s y dónde se corta). El autor manda: tema, final y tono son decisión suya; las tarjetas de género son sugerencias, no reglas.

## Entrada: qué hacer según lo que llega

1. **Solo una emoción o un tema** («quiero algo de una mujer que se venga de su familia»): propone 2 o 3 rumbos que se jueguen distinto (otra forma de ganar, otro enemigo, otro costo), no el mismo con otro nombre. Que el autor elija.
2. **Premisa clara o argumento armado**: no inventes alternativas; profundiza en esa dirección. Pregunta solo si falta algo que cambia al protagonista, el conflicto central o el final.
3. **Una historia ya escrita (cuento, novela, guion largo)**: conserva lo intocable (quién es quién, qué se juega, cómo termina) y comprime el resto. Registra qué se cortó y qué se fusionó.
4. **Un solo capítulo o una pieza suelta**: basta con una biblia mínima (media página) y una escaleta de 1 a 5 capítulos.

Antes de escribir, confirma (o asume y anota): país y ciudad, número de capítulos, duración por capítulo, tono, límites de contenido y si se producirá con IA, con actores o mixto.

## Flujo

1. **Premisa en una frase.** Protagonista + lo que quiere ya + quién o qué lo frena + qué le cuesta + qué ve el público en cada capítulo. Lee `referencias/premisa-y-personajes.md`.
2. **Elige el género.** Abre `tarjetas/README.md`, carga **1 tarjeta principal** y, si hace falta, **1 secundaria**. Nunca más.
3. **Aterriza el lugar.** Carga **1 tarjeta de ambiente** de `ambientes/` (país o región: fundo del sur, norte minero, eje cafetero, llano, hacienda…). Ciudad, barrio, oficios, clases sociales, modo de hablar: lee `referencias/adaptacion-local.md`. Opcional, si la serie lleva un toque fantástico: suma **la mecánica de la deuda** (`mitologia/la-deuda-sobrenatural.md`) **+ 1 tarjeta regional** de `mitologia/` (Chiloé y sur de Chile, México, Colombia, Venezuela).
4. **Arma el reparto y la red de presiones.** Cada relación en dos sentidos: qué necesita A de B y qué le teme B a A.
5. **Diseña la escalera de la temporada.** Primer triunfo temprano, escalones de presión, secretos con fecha de explosión, final. Lee `referencias/arquitectura-de-capitulos.md`.
6. **Escribe la escaleta capítulo a capítulo.** Gancho, subidón y corte de cada uno. Lee `mecanica/la-mecanica-china.md` y `referencias/ganchos-y-subidones.md`.
7. **Revisa** con la lista del final y entrega.

## Entregables

**`biblia.md`**
- Título provisional, logline (premisa en una frase), tono, país y ciudad, formato (capítulos × segundos).
- Lo que el público viene a ver: la emoción principal y cómo se paga en cada capítulo.
- Personajes: nombre, edad (con la regla de menores del final), oficio, qué quiere, qué no transa, su arma, su punto ciego, su secreto.
- Mapa de relaciones en dos sentidos.
- Tabla de secretos: qué es verdad, quién lo sabe, quién no, cuándo lo sabe el público, en qué capítulo explota.
- Lugares fijos (de 3 a 5, reutilizables) y objetos clave (la carta, el anillo, el acta).
- Final decidido o abierto.

**`escaleta.md`**, una ficha por capítulo:

```
CAP 07 · «El acta»
Arranque (0–2 s): ...
Quiere: ...
Choca con: ...
Giro: ...
Subidón (lo que el público vino a ver): ...
Corte (último cuadro): ...
Queda así para el 08: quién sabe qué, quién tiene qué, dónde están.
Siembra / cosecha: S-03 sembrado / S-01 cosechado.
```

Al final de la escaleta: tabla de siembras y cosechas, y marcas de capítulos de pago si el autor las pidió.

## Cuándo leer cada referencia

| Necesitas | Lee |
|---|---|
| Premisa, protagonista, villano, relaciones, arco | `referencias/premisa-y-personajes.md` |
| Estructura de un capítulo de 60–90 s y de la temporada | `referencias/arquitectura-de-capitulos.md` |
| Tipos de gancho, subidón, cachetada, giro, corte | `referencias/ganchos-y-subidones.md` |
| Llevar la trama a una ciudad concreta | `referencias/adaptacion-local.md` |
| Paisaje, oficios y habla de una región | 1 tarjeta de `ambientes/` |
| Toque sobrenatural o leyenda local (opcional) | La mecánica de la deuda (`mitologia/la-deuda-sobrenatural.md`) + 1 tarjeta regional de `mitologia/` |
| La mecánica de ritmo del short-drama chino, al armar la escaleta | `mecanica/la-mecanica-china.md` |
| Sabor del género, escenas clásicas, ahorro en producción | `tarjetas/README.md` y 1 o 2 tarjetas |

## Revisión antes de entregar

- ¿Cada capítulo cambia algo visible (poder, prueba, relación, secreto)? Si se puede borrar sin que la historia se rompa, se fusiona.
- ¿El primer triunfo con calma llega en los primeros 3 a 5 capítulos?
- ¿Cada corte deja una pregunta concreta, no solo un grito en negro?
- ¿Los secretos tienen pistas sembradas antes de explotar?
- ¿El villano tiene un interés real y no solo maldad?
- ¿Ningún personaje, título o frase sale de una telenovela existente? ¿Ninguna persona real, ninguna marca?
- ¿Diálogos sin garabatos ni burlas a grupos?
- ¿Se cumple la regla de menores? Un menor puede protagonizar un prólogo de infancia (rescate, juego, aventura), siempre protegido, sin violencia gráfica contra él y nunca en romance ni con contenido sexual. Todo romance y conflicto de pareja es entre adultos.
- ¿Los lugares caben en 3 a 5 sets reutilizables?

No escribas escenas con diálogo completo ni prompts de imagen o video: eso le toca a otros pasos de Culebrón Latino.

Método derivado de Drama Skills (zenstory-ai, MIT).
