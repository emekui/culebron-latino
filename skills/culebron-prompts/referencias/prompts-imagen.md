# Prompts de imagen

Dos tipos: **fichas** (personajes, vestuarios, lugares, objetos), que se hacen una vez y sirven de referencia para toda la serie, y **cuadros iniciales**, uno por plano.

## 1. Orden del prompt

Escribe en este orden y salta lo que no aplique. Sin títulos ni numeración dentro del texto:

1. **Qué es la imagen:** hoja de personaje de cuerpo entero, primer plano de referencia, lugar vacío, objeto, cuadro inicial vertical.
2. **Rasgos fijos:** la frase de continuidad de `diseno-visual.md`, copiada tal cual.
3. **Estado de esta imagen:** vestuario, peinado, heridas, hora del día, objeto abierto o cerrado.
4. **Encuadre:** formato (9:16), tamaño de plano, lente, altura de cámara.
5. **Material, color y luz:** de dónde viene la luz y qué ilumina.
6. **Limpieza:** fondo, qué no debe aparecer, tratamiento del texto.

No sirven: «masterpiece», «8K», «hermosa», «ultra realista», «cinematográfico» a secas. Gastan palabras y no fijan nada. Mejor un rasgo concreto.

## 2. Ficha de personaje

- Cuerpo entero de frente + recuadro de cabeza y hombros de perfil, sobre la misma línea de piso.
- Luz suave frontal desde arriba a la izquierda: se ven bien los huesos de la cara y las capas de ropa. Evita luz desde abajo o contraluz total.
- Fondo gris claro liso. Sin objetos en las manos ni cosas que tapen la cara.
- Pide explícitamente que no haya etiquetas ni flechas: `no view labels, no callout lines, no dimension marks`.

```text
Full-body character sheet of a 29-year-old Latina woman, front view with a head-and-shoulders profile inset on the same ground line. Oval face, straight thick eyebrows, small mole under her left eye, dark brown wavy shoulder-length hair, warm medium-brown skin, slim build, 1.62 m tall. Burgundy waiter apron over a short-sleeved white shirt, blank name tag, black canvas sneakers. Calm, guarded expression. Soft even key light from upper front-left, plain light-grey background, same face and hair in both views, no view labels, no callout lines, no props in hands, no text, no logos, no watermark.
```

```text
Head-and-shoulders reference portrait of a man in his early fifties, square jaw, deep nasolabial folds, salt-and-pepper short hair receding at the temples, thick dark mustache, small scar through his right eyebrow, light olive skin. Charcoal suit jacket, white shirt open at the collar. Neutral expression, looking straight at the camera. Soft frontal light, plain mid-grey background, photorealistic, no text, no watermark.
```

**Después de elegir la cara:** cada nueva imagen de ese personaje se genera con la cara aprobada como referencia. Texto solo, nunca.

## 3. Vestuario y estados

Con la cara aprobada como referencia, cambia solo lo que cambia:

```text
Same woman as the reference image, same face, hair and mole. Now wearing a fitted red satin evening dress with thin straps, small gold hoop earrings, hair pinned up with loose strands at the temples. Full-body front view, plain light-grey background, soft frontal light, no text, no watermark.
```

Para ediciones puntuales (agregar una herida, mojar la ropa), escribe solo el cambio y lo que se mantiene: `Add smudged mascara under her right eye. Keep face, hair, clothing and lighting unchanged.`

## 4. Lugares

- Empieza por desde dónde mira la cámara, después puertas, ventanas y muebles fijos con su relación, después materiales y luz.
- Sin personas (`empty, no people`) salvo figuras lejanas si hace falta escala.
- Si el lugar se filmará desde varios lados, haz una imagen madre y genera las otras vistas con ella como referencia, con la misma luz.

```text
Empty interior of a narrow family restaurant seen from the entrance door looking toward the back. A long wooden counter runs along the back wall, ending at a swinging kitchen door on the right; six small tables with red checkered tablecloths line the left wall under two windows. Red terracotta tile floor, cream walls with peeling paint near the ceiling, warm pendant lamps hanging over each table, blue dusk light through the windows. Eye-level framing, vertical 9:16, empty, no people, no signage text, no logos, no watermark.
```

## 5. Objetos

Tamaño con referencia común (palma de la mano, hoja carta), material, marcas propias y la parte que lo identifica bien visible.

```text
Product-style reference of a small oval gold locket on a thin chain, about the size of a thumbnail, lid slightly scratched across the front, tiny hinge on the left side, shown closed and slightly angled on a plain off-white surface. Soft diffuse light, crisp metal reflections, no engraving, no text, no watermark.
```

## 6. Cuadro inicial de cada plano

Es el primer instante del plano, no un resumen. Si al final del plano ella tiene el sobre en la mano, en el cuadro inicial no lo tiene.

1. **Formato y encuadre:** `9:16 vertical close-up, 50mm lens at eye level, slight low angle`.
2. **Lugar y profundidad:** qué hay adelante, al medio y al fondo.
3. **Personajes:** frase de continuidad, dónde están, hacia dónde apunta el cuerpo y hacia dónde la cabeza (por separado), manos, mirada.
4. **Gesto quieto:** mandíbula apretada, nudillos blancos, ojos llenos de lágrimas. No «está nerviosa».
5. **Luz y estilo:** el lado de la luz de la escena, el estilo de la serie, y solo las exclusiones que importan.

```text
9:16 vertical medium two-shot, 35mm lens at chest height. Inside the narrow family restaurant at night, a half-empty glass of water on the table edge in the blurred foreground. On the left, a 29-year-old Latina woman, oval face, straight thick eyebrows, small mole under her left eye, dark brown wavy shoulder-length hair, burgundy waiter apron over a short-sleeved white shirt, stands holding an empty tray against her chest, eyes lowered. On the right, an elegant woman in her late fifties, sharp cheekbones, silver bob haircut, cream tailored blazer, sits at the table with her chin raised, looking up at her coldly. Warm pendant lamp from upper frame right, deep shadow on the left wall. Photorealistic, natural skin texture, no text, no logos, no watermark.
```

**Cuando la cámara cambia mucho de dirección**, agrega qué se ve de izquierda a derecha y qué queda detrás de cámara: `From left to right: the kitchen door, the end of the counter, the window. The entrance door is behind the camera, not visible.` Evita que la puerta salte de pared.

**Planos cerrados y detalles** no llevan descripción del lugar: solo lo que entra en cuadro.

## 7. Texto en la imagen

| Caso | Cómo escribirlo |
|---|---|
| Debe leerse (mensaje en un celular) | el texto exacto entre comillas, el idioma y dónde está: `phone screen showing a single chat bubble that reads "No vengas. Ya sabe todo."`. No pongas `no text` en el mismo prompt. |
| Solo forma | `label with color blocks only, no readable characters` |
| Liso | `plain surface, no text` |
| Se agrega en edición | `blank screen area`, se monta el texto después |

Los modelos de imagen todavía se equivocan con letras. Si el texto sale mal dos veces, déjalo liso y móntalo en edición.

## 8. Estilos no realistas

Para series animadas o de cómic, el estilo va al principio y se repite igual en todas las imágenes: `2D animated drama style, clean closed line art, cel-shaded two-tone shadows, flat color blocks`. Genera 3 o 4 imágenes de prueba (una cara, un lugar, una escena fuerte) antes de producir y ajusta lo que se desvíe (color, línea, sombras), sin tocar las caras.
