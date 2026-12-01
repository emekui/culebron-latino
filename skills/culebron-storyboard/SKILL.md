---
name: culebron-storyboard
description: Convierte el guion de un microdrama vertical (60 a 90 s por capítulo) en una biblia visual fija por personaje y lugar y en la lista de planos de cada capítulo, lista para pasar a prompts de imagen y video. Úsalo cuando pidan «storyboard», «lista de planos», «desglose de planos», «diseño de personajes», «diseño visual», «biblia visual», «que no cambie la cara», «que el vestuario no cambie entre planos» o «cómo filmo esta escena en vertical». No escribe guiones ni los prompts finales (eso es culebron-prompts) ni genera imágenes o videos.
license: MIT
---

# Culebrón Latino: storyboard

Toma el guion aprobado y lo vuelve dos documentos que cualquier director, ilustrador o generador de IA puede seguir sin adivinar: el **diseño visual** (cómo se ve cada persona, cada lugar y cada objeto que importa, siempre igual) y el **storyboard** de cada capítulo (qué se ve en cada plano, cuánto dura y cómo termina). En un microdrama la cara es la historia: si la protagonista cambia de nariz entre el plano 3 y el 4, el público se sale.

## Entrada

1. **Guion completo del capítulo** (`capitulos/EP01/guion.md` o el que entregue el autor): se trabaja ese archivo; si hay diferencias con borradores de la conversación, manda el archivo.
2. **Solo una escena o una idea de escena**: modo borrador. Entrega una tabla corta de planos con su frase de continuidad, sin armar todo el diseño visual.
3. **Ya existe `diseno-visual.md`**: se reutiliza tal cual. Solo se agregan fichas nuevas o estados nuevos (cambio de ropa, herida, lluvia), nunca se reescribe una ficha aprobada.

Antes de partir, confirma o asume y anota: país y época, formato (9:16 vertical por defecto), estilo (realista con IA, animado o actores reales) y duración objetivo del capítulo.

## Flujo

1. **Época y estilo.** Arriba de `diseno-visual.md`, una línea de formato y estilo y otra de época (teléfonos, autos, uniformes, luz de las casas). Nada de objetos de otra década sin motivo de guion.
2. **Inventario por escena.** Quién aparece en cuadro, quién solo se oye, qué lugares y qué objetos se tocan, se pasan de mano o se leen. Los objetos que solo se nombran no llevan ficha. Si un «ella» puede ser dos personas, se marca como duda para el autor; no se adivina.
3. **Fichas fijas.** Por cada personaje, vestuario, lugar y objeto clave: rasgos que nunca cambian, estado en este capítulo y la **frase de continuidad** en inglés, idéntica en cada prompt. Lee `referencias/continuidad.md`.
4. **Voz.** Cada personaje que habla lleva voz y acento en su ficha. Lee `referencias/voces.md`.
5. **Planos.** Escena por escena, de 1,5 a 5 s por plano, casi todo en primer plano de caras. Cada plano con una sola acción que termina en algo visible. Lee `referencias/planos.md`.
6. **Escenas fuertes.** Humillación, cachetada, revelación y reencuentro siguen los bloqueos de `referencias/planos.md`; el golpe y la reacción van en planos separados.
7. **Saltos de tiempo.** Un «años después» se filma, no se escribe: corte por objeto o mano en el mismo lugar del cuadro, voz en off, cambio de luz o de vestuario. Sin rótulo incrustado; `[TEXTO EN PANTALLA]` solo para un letrero o mensaje que existe en la historia, si la serie lo permite.
8. **Planos cortos y costo.** Los proveedores cobran un mínimo por video (Seedance 3 s, Kling 5 s). Prefiere tomas de 4 a 6 s con el movimiento dentro; agrupa en una sola generación los planos muy cortos que comparten cuadro, o genera el mínimo y recorta en la edición. Reglas de ahorro en `referencias/planos.md`.
9. **Resumen del capítulo.** Al final del storyboard, bajo `## Resumen del capítulo`: suma de duraciones contra el objetivo, fichas nuevas, planos cortos agrupados y dudas para el autor.

## Entregables

**`diseno-visual.md`** (uno por serie, se actualiza por capítulo):

```markdown
- Formato y estilo: microdrama realista generado con IA, vertical 9:16
- Época: actual (2020s); celulares de pantalla completa, micros y colectivos, luz LED fría en oficinas

## Personaje · Valentina Rojas
- Rasgos fijos: mujer de 29 años, rostro ovalado, cejas rectas y gruesas, lunar pequeño bajo el ojo izquierdo, pelo castaño oscuro ondulado hasta los hombros, 1,62 m, hombros rectos.
- Voz: mezzo cálida, habla rápido y corta las frases cuando se enoja; acento chileno urbano suave.
- Estado EP01: EP01-E01 a EP01-E03 uniforme de mesera; EP01-E04 rímel corrido en el ojo derecho.
- Frase de continuidad: `29-year-old Latina woman, oval face, straight thick eyebrows, small mole under her left eye, dark brown wavy shoulder-length hair`

## Vestuario · Valentina — uniforme de mesera
- Rasgos fijos: delantal burdeos sobre camisa blanca de manga corta, placa sin texto en el pecho, zapatillas negras.
- Frase de continuidad: `burgundy waiter apron over a short-sleeved white shirt, blank name tag`
```

**`capitulos/EP01/storyboard.md`**, un bloque por plano:

```markdown
## P01-07 · La cachetada
- Escena: EP01-E03 · Salón del restaurante, noche
- Duración: 2 s
- Tamaño: primer plano de Valentina · Ángulo: frontal, altura de ojos · Movimiento: fijo
- Acción con fin: la mano de Doña Mercedes entra desde cuadro derecho y le golpea la mejilla; Valentina gira la cara hacia cuadro izquierdo y queda quieta, la mano en la mejilla.
- Luz: lámpara cálida colgante arriba a la derecha, mitad izquierda de la cara en sombra.
- Continuidad: Personaje Valentina + Vestuario uniforme de mesera; rímel aún intacto.
- Sonido: golpe seco; murmullo del salón se corta.

## P01-08 · La mano en la mejilla
- Escena: EP01-E03 · Salón del restaurante, noche
- Duración: 2 s
- Tamaño: detalle · Ángulo: frontal · Movimiento: fijo
- Acción con fin: la mano de Valentina sube a la mejilla y queda quieta.
- Luz: lámpara cálida colgante arriba a la derecha.
- En cuadro: mano de Valentina
- Continuidad: Vestuario Valentina uniforme de mesera (manga).
- Sonido: silencio.

## Resumen del capítulo
- Duración total: 78 s, dentro de 60 a 90 s.
- Fichas nuevas: Vestuario Valentina — uniforme de mesera.
- Planos cortos: P01-07 y P01-08 duran 2 s y no comparten cuadro; se generan de 3 s y se recortan en la edición.
- Dudas para el autor: ninguna.
```

Los planos de solo manos (u otra parte del cuerpo) llevan `En cuadro: manos de Valentina` (o `Personajes: Valentina (solo manos)`): no piden frase de cara, pero sí la `Frase de manos` de la ficha si la tiene y la frase del vestuario citado en `Continuidad:`.

## Reglas que no se negocian

- Ningún rostro puede parecerse a una persona real (actor, político, influencer, vecina). Rasgos inventados y combinados; nunca «parecida a…».
- Un menor puede protagonizar un prólogo de infancia (rescate, juego, aventura), siempre protegido, sin violencia gráfica contra él y nunca en romance ni con contenido sexual. Todo romance y conflicto de pareja es entre adultos. La edad va escrita en cada ficha.
- Sin marcas, logos ni nombres comerciales: placas, envases y letreros van lisos o con nombres inventados.
- Sin subtítulos ni rótulos incrustados: cada red pone los subtítulos y los saltos de tiempo se cuentan con imagen. Texto en pantalla solo si es parte de la historia (un mensaje en el celular, un letrero) y con la redacción exacta del guion.
- El storyboard no cambia diálogos ni hechos del guion. Si un plano no cabe en su duración, se propone partirlo o se devuelve al guionista.

## Revisión antes de entregar

- [ ] Cada escena del guion tiene planos (o una nota de por qué se salta).
- [ ] Ningún plano lleva dos acciones grandes ni dos movimientos de cámara.
- [ ] Cada acción termina en una posición clara (mano quieta, mirada fija, puerta cerrada).
- [ ] Toda persona en cuadro cita su ficha y su frase de continuidad.
- [ ] La luz de una escena viene siempre del mismo lado.
- [ ] La suma de duraciones queda dentro de 60 a 90 s (o del objetivo del autor).
- [ ] Los planos de solo manos dicen `En cuadro: manos de …`.
- [ ] Los planos muy cortos que comparten cuadro están agrupados o marcados para recortar en la edición.
- [ ] El storyboard cierra con `## Resumen del capítulo`.

Siguiente paso: `culebron-prompts` toma cada plano y escribe su prompt de imagen y de video.

Método derivado de Drama Skills (zenstory-ai, MIT).
