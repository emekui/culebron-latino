---
name: culebron-prompts
description: Escribe los prompts de imagen (fichas de personaje, lugares, objetos y cuadro inicial de cada plano) y de video (movimiento, actuación, cámara y sonido) de un microdrama vertical, listos para copiar en cualquier generador. Úsalo cuando pidan «prompts», «prompt de imagen», «prompt de video», «cuadro inicial», «primer frame», «ficha de personaje con IA», «animar este plano», «pasar el storyboard a Kling / Seedance / Hailuo / Wan» o «la IA no hace lo que le pido». No arma el storyboard (eso es culebron-storyboard) ni ejecuta generaciones.
license: MIT
---

# Culebrón Latino: prompts

Convierte cada plano del storyboard en dos textos: el **prompt de imagen**, que fija cómo se ve el primer instante del plano, y el **prompt de video**, que dice qué pasa desde ahí hasta el final. Funciona con cualquier generador; las notas por modelo son un ajuste fino, no un requisito.

## Entrada

1. **`diseno-visual.md` + `capitulos/EP01/storyboard.md`** de `culebron-storyboard`: modo completo. Se escribe `capitulos/EP01/prompts.md` con un bloque por plano.
2. **Un plano suelto o una idea** («una mujer recibe una cachetada en un restaurante»): modo borrador. Se entregan los dos prompts listos y una nota de qué faltaría para producir en serie.
3. **Un prompt que falla**: se diagnostica el síntoma (la cara cambió, la acción no terminó, apareció texto) y se corrige solo eso. Lee la sección de errores de `referencias/prompts-video.md`.

Antes de escribir, confirma o asume y anota: modelo de imagen y de video (si no hay, usa el formato genérico), si el audio sale del modelo o se dobla después, e idioma de los prompts.

## Idioma

Los prompts van **en inglés** por defecto: la mayoría de los modelos de imagen y video los siguen con más precisión. Los diálogos van **siempre en español**, entre comillas, palabra por palabra como en el guion, con el acento pedido aparte (`says in Spanish with a soft Mexican accent: "..."`). Algunos modelos entienden bien el español o el chino; si el autor prefiere prompts en español, se escriben en español y se mantiene igual en toda la serie.

## Flujo

1. **Fichas primero.** Hojas de personaje, vestuarios, lugares y objetos clave, con su frase de continuidad copiada sin cambios. Lee `referencias/prompts-imagen.md`.
2. **Cuadro inicial de cada plano.** Solo el instante en que el plano empieza: encuadre, lugar, quién está dónde, gesto, luz. Nada de lo que pasa después.
3. **Prompt de video.** Postura inicial, una acción con su fin, reacción, cámara, sonido y posición final. Lee `referencias/prompts-video.md`.
4. **Proveedor y modelo por plano.** Cada bloque puede llevar `- Proveedor: seedance | kling-api | kling-mcp`, que manda sobre `Producción:` de `serie.md`, y `- Modelo:` con el ID exacto del modelo (opcional). Regla: **los planos con cara realista van a Kling; los planos sin cara (manos, objetos, animales, espaldas, lugares) pueden ir a Seedance**, que rechaza las caras fotorrealistas. Aplica las notas del modelo elegido: lee `referencias/modelos.md`.
5. **Lista de trabajos con costo.** Antes de gastar créditos, tabla de cada imagen y video a generar, con modelo, duración, intentos esperados y costo estimado. El autor aprueba y recién ahí se genera.

## Entregable

`capitulos/EP01/prompts.md`, un bloque por plano:

````markdown
## P01-07 · La cachetada
- Modo: imagen a video (referencias: cuadro inicial P01-07, cara de Valentina)
- Duración: 2 s · Audio: sale del modelo
- Proveedor: kling-api

### Cuadro inicial
```text
9:16 vertical close-up, 50mm lens at eye level. 29-year-old Latina woman, oval face, straight thick eyebrows, small mole under her left eye, dark brown wavy shoulder-length hair, burgundy waiter apron over a short-sleeved white shirt, blank name tag. She stands in a narrow family restaurant, warm pendant lamp from upper frame right, left half of her face in shadow. Chin slightly raised, eyes fixed on someone just off frame right, hands at her sides. Photorealistic, natural skin texture, no text, no watermark.
```

### Video
```text
Static close-up, one continuous 2-second shot. An older woman's open hand enters from frame right and slaps her left cheek; her head turns sharply toward frame left with the blow, hair swinging. She stops, eyes wide, and slowly raises her own hand to her cheek, holding still until the end. A sharp slap sound, the restaurant murmur cuts to silence. No subtitles, no background music.
```
````

## Generar

Con `prompts.md` revisado (`revisar.py` sin errores), los videos se generan con `culebron-latino/scripts/produccion.py`: `plan` muestra la lista agrupada por proveedor, el costo estimado y los segundos cobrados contra los útiles, y pide `CONFIRMO <hash>` (si faltan cuadros iniciales, cotiza igual y avisa; `--sin-guardar` no escribe nada); `ejecutar` genera solo lo confirmado y lo anota en `produccion/registro.jsonl`. Funciona con Seedance (BytePlus) y la API de Kling. Si se usa el conector MCP de Kling, el flujo es el mismo y está en `referencias/kling-mcp.md`. Si Seedance rechaza un plano por cara realista, ese plano se hace con Kling.

## Reglas que no se negocian

- **Ningún rostro parecido a una persona real.** Nada de nombres de famosos, «looks like…», ni fotos de personas reales como referencia. Si una cara generada recuerda a alguien conocido, se cambia.
- **Menores.** Un menor puede protagonizar un prólogo de infancia (rescate, juego, aventura), siempre protegido, sin violencia gráfica contra él y nunca en romance ni con contenido sexual. Todo romance y conflicto de pareja es entre adultos. La edad va escrita en el prompt (`29-year-old woman`, `man in his forties`, `10-year-old boy`).
- **Sin marcas** en ropa, envases, autos ni pantallas: `blank label`, `unbranded`.
- **Sin subtítulos ni textos sobreimpresos**: los pone cada red. Texto solo si es parte de la escena (un letrero, un mensaje), con las palabras exactas del guion; nunca un rótulo de tiempo.
- **Planos con cara realista, por Kling.** Seedance rechaza las caras fotorrealistas como imagen de entrada; ahí van los planos sin cara.
- **El guion manda.** Los prompts no inventan diálogos, no cambian quién habla ni alteran el final del plano. Si algo no cabe, vuelve al storyboard.
- **Nada se genera sin la lista de trabajos aprobada.**

## Revisión antes de entregar

- [ ] La frase de continuidad está idéntica en cada cuadro inicial donde aparece ese personaje.
- [ ] El cuadro inicial no muestra nada que ocurra a mitad o al final del plano.
- [ ] Cada prompt de video tiene una acción principal y una posición final quieta.
- [ ] Un solo movimiento de cámara por tramo de tiempo.
- [ ] Diálogos en español, textuales, con el acento indicado.
- [ ] Ningún nombre de archivo, ruta ni nota de trabajo dentro del texto a copiar.
- [ ] Cada plano con cara realista dice `- Proveedor: kling-api` (o `kling-mcp`).
- [ ] Los planos de solo manos llevan la frase de manos y la del vestuario, no la de la cara.

Método derivado de Drama Skills (zenstory-ai, MIT).
