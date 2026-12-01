# Notas por familia de modelos

Notas prácticas para adaptar el formato genérico a cada familia. Los modelos cambian cada pocos meses: límites, duraciones y precios se revisan en la documentación oficial antes de cada producción. Aquí no hay precios; hay lo que suele funcionar y lo que suele fallar.

Si el autor no eligió modelo, escribe en formato genérico (inglés natural, sin etiquetas especiales, un plano por generación) y adapta cuando lo elija.

## 0. Antes de gastar créditos: la lista de trabajos

Todo generador cobra por intento, y en microdrama los intentos se multiplican (un capítulo puede tener 30 planos y cada uno necesitar 2 o 3 intentos). Antes de generar, arma una tabla y que el autor la apruebe:

| Trabajo | Tipo | Modelo | Duración / resolución | Intentos previstos | Costo unitario | Subtotal |
|---|---|---|---|---|---|---|
| Ficha Valentina (cara) | imagen | … | 1 imagen | 8 | … | … |
| P01-01 cuadro inicial | imagen | … | 9:16 | 2 | … | … |
| P01-01 video | imagen a video | … | 3 s, 720p | 3 | … | … |
| **Total capítulo** | | | | | | … |

- Los costos se toman del panel del proveedor ese día; no se copian de memoria ni de esta guía.
- Primero fichas y una escena de prueba (3 a 5 planos). Si la cara se mantiene y la actuación funciona, recién entonces el capítulo completo.
- Prueba en la resolución más baja; sube la resolución solo en las tomas aprobadas.
- Anota los intentos reales y ajusta la previsión del siguiente capítulo.
- Si un plano falla tres veces, no sigas pagando: vuelve al storyboard y simplifícalo.

### Reglas de ahorro

Cada proveedor cobra un mínimo por video: **Seedance, 3 s** (un plano de 1,5 s se cobra como 3 s); **Kling, 5 s** (o 10). `produccion.py plan` muestra «segundos cobrados vs. segundos útiles» para ver lo que se pierde.

1. **Menos planos y más largos.** Tomas de 4 a 6 s con el movimiento de cámara dentro, en vez de muchos planos de 2 s.
2. **Borradores en 480p.** Se prueba en baja resolución (`Resolución de video: 480p` en `serie.md`) y solo lo aprobado pasa a 720p.
3. **Reutiliza los planos de ambiente entre capítulos**: se generan una vez y se usan de nuevo.
4. **Fotos con movimiento** (zoom o paneo en la edición) para paisaje, objetos y transiciones: no se genera video.
5. **Planos cortos del mismo cuadro, juntos**: se generan en una sola toma y se cortan en la edición; si no comparten cuadro, se genera el mínimo y se recorta.

### Proveedor por plano

En `prompts.md`, `- Proveedor: seedance | kling-api | kling-mcp` elige el proveedor de cada plano y manda sobre `Producción:` de `serie.md`; `- Modelo:` fija el ID exacto del modelo para ese plano. La regla: **planos con cara realista → Kling; planos sin cara → pueden ir a Seedance.** `produccion.py plan` agrupa la cola por proveedor.

## 1. Kling

- **Estructura que responde bien:** cuatro bloques.

```text
[Asset Roles] @Image1 is the opening frame; keep its framing. @Image2 is the woman: keep her face and outfit.
[Overall Settings] Vertical 9:16, one continuous 4-second shot, realistic drama, night, warm lamp light. Static close-up. No subtitles, no background music.
[Sequence of Events] 0–1.5 s: ... 1.5–4 s: ...
[Audio] She says in Spanish with a soft Mexican accent: "..." Ambient: quiet restaurant murmur.
```

- **Cada referencia con su rol.** Si no dices qué controla cada imagen, el modelo adivina. Nombra siempre al mismo personaje con la misma etiqueta.
- **Corta solo.** Tiende a dividir el plano en varias tomas. Para un plano único, escribe `one continuous N-second shot`. Si le das cuadro inicial y final con ángulos distintos, inserta un corte a mitad de camino: el cuadro final debe tener la misma cámara que el inicial.
- **Agrega subtítulos y música por su cuenta.** Escribe `No subtitles, no background music.` en la configuración general.
- **Diálogo con audio:** acepta español; pon el idioma y el acento antes de la frase y, con varios personajes, `One speaker at a time; others listen silently.`
- Prompts cortos se completan con inventos del modelo; prompts detallados se siguen más al pie de la letra.
- Varias tomas en una sola generación: escribe la duración total, los cortes (`hard cuts at 2.0 and 4.0 seconds`) y un tramo por toma. Útil para reacciones rápidas de 1,5 a 2 s que no llegan al mínimo del modelo.

## 2. Seedance (ByteDance / BytePlus)

- **Fuerte en:** reacciones sutiles en primer plano, manos, seguir a un personaje caminando, ambientes de noche.
- **Estructura:** narración en orden de causa a efecto; para varias tomas, tramos con tiempo (`Shot 1 [0:00–0:02]: ...`). Las referencias se nombran con las etiquetas de la plataforma (por ejemplo `@image1`); revisa la sintaxis exacta en su documentación y no la mezcles con la de otros modelos.
- **Cuadro inicial vs. referencias:** si el primer cuadro debe quedar exacto, usa el modo de cuadro inicial. En el modo de referencias el primer cuadro es una guía, no un candado.
- **Pantallas de celular:** tiende a poner las notificaciones flotando en el aire. Escribe que aparecen solo en la superficie de la pantalla; los números importantes se montan en edición.
- **Cobra mínimo 3 s por video.** Un plano de 1,5 o 2 s se genera de 3 s y se recorta en la edición, o se agrupa con otro del mismo cuadro.
- **Límite comprobado — caras fotorrealistas:** BytePlus **rechaza como imagen de entrada las caras fotorrealistas que podrían ser de personas reales** (error `PrivacyInformation`). Esto pasa aunque la cara la haya generado una IA. En la práctica:
  - Sirve muy bien para **planos sin rostro**: manos, objetos, espaldas, siluetas, lugares, multitudes lejanas, insertos.
  - Los **personajes con cara** van con `- Proveedor: kling-api` (o `kling-mcp`) en su bloque, o se animan en otro modelo, o se usan avatares con licencia que la plataforma acepte, o un estilo no fotorrealista (animado, ilustrado).
  - Prueba con una sola imagen antes de planificar un capítulo entero sobre este modelo.
- Con varias tomas en una generación, las últimas palabras de una toma pueden filtrarse a la siguiente y las reacciones mudas a veces quedan congeladas. Las reacciones importantes, mejor en generaciones separadas.

## 3. MiniMax (Hailuo)

- **Fuerte en:** acercamientos de presentación, varias personas en cuadro con una sola hablando.
- **Estructura:** bloques en inglés separados para la descripción de imagen y acción, el sonido ambiente y la música (`music: N/A` si no hay). En modo con referencias, un bloque que define a cada personaje y lugar y cuánto debe conservarse de cada referencia.
- **Diálogo:** se marca con etiquetas propias y número de hablante. El texto de la frase va solo, sin etiquetas de imagen dentro.
- **Elegir: cuadro inicial exacto o voz de referencia.** Si agregas audio de referencia o varias imágenes de personaje, pierde el candado del primer cuadro. Decide por plano: primer cuadro exacto (y voz en edición) o voz consistente (y primer cuadro aproximado).
- **Tarda en hablar.** En modo de cuadro inicial suele empezar a hablar uno o dos segundos tarde. Deja margen o recorta el inicio en edición.
- **Reacciones en primer plano:** estímulo → una palabra de emoción (`he freezes`) → dos señales visibles → quieto en menos de 2 s.
- Sin imagen tiende al fotorrealismo; para animación, di el estilo al inicio de cada toma y excluye `photorealistic`.
- Algunas versiones reescriben el prompt automáticamente. Si necesitas el diálogo textual, desactiva esa opción o revisa el resultado.

## 4. Wan (Alibaba)

- **Fuerte en:** instrucciones largas en lenguaje natural y combinaciones de muchas referencias.
- **Estructura:** narración corrida, sin bloques. Las referencias se nombran con su número de orden según la plataforma, siempre el mismo número para el mismo personaje.
- **Cuadro inicial y referencias no se combinan.** Si mezclas el primer cuadro con imágenes de personaje, pasa a modo de referencias y el primer cuadro deja de ser exacto; dilo en el texto («la imagen 1 es el primer cuadro»).
- **Diálogo:** después de la acción de hablar, `says: "..."`, con idioma y acento. Revisa que la frase no se corte al final.
- **Reescritura automática activada por defecto** en la API: puede cambiar diálogos, cortes o agregar música. Desactívala cuando necesites el texto exacto o revisa toma por toma.
- Duraciones flexibles: útil para planos muy cortos de reacción.

## 5. Elegir modelo por tipo de plano

| Plano | Qué priorizar |
|---|---|
| Primer plano con diálogo | primer cuadro exacto + voz consistente; prueba cuál de las dos sacrificas |
| Reacción muda de 1,5 a 2 s | modelo con duraciones cortas o varias tomas por generación |
| Caminata, persecución | buen seguimiento de cámara |
| Insertos sin cara (manos, objetos, pantallas) | cualquiera; aquí sirven los que no aceptan caras realistas |
| Pelea o cachetada | un golpe por generación, el modelo que mejor mantenga la cara al girar |

No casarse con un modelo: en una misma serie es normal usar uno para caras, otro para insertos y otro para planos de acción. Lo que no cambia entre modelos son las fichas, las frases de continuidad y la luz.

## 6. Reglas que valen para todos

- Ninguna cara de persona real, ni como referencia ni como nombre en el prompt.
- Sin marcas ni logos.
- `No subtitles` siempre: los subtítulos los pone cada red.
- Revisar los términos de uso del proveedor sobre contenido generado, uso comercial y voces sintéticas antes de publicar.
