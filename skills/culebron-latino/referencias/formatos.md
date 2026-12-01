# Formatos que leen las herramientas

Los scripts de `scripts/` (`duracion.py`, `revisar.py`, `panel.py`, `produccion.py` y `culebron_lib.py`) leen los archivos de la serie con este formato. Son tolerantes: si algo no calza, lo avisan y siguen. Lo que está aquí es la forma **canónica**; las variantes aceptadas van al final de cada sección.

## serie.md

Título con `#` y una línea `Clave: valor` por dato (con o sin viñeta). Una clave sin valor abre una lista con las viñetas que siguen; un subtítulo `##` también.

```markdown
# La llave del taller

- Formato: vertical 9:16
- País: Chile
- Duración del capítulo: 60 a 90 s
- Velocidad de habla: 2,5 palabras/s
- Segundos por acción: 2
- Reglas propias:
  - Sin marcas reales.
```

| Clave | Uso | Por defecto |
|---|---|---|
| `Duración del capítulo` (o `Duración objetivo`) | Un rango `60 a 90 s` o un número (`75 s`, se toma ±15 %) | 60 a 90 s, objetivo 75 |
| `Velocidad de habla` | Palabras por segundo del diálogo y la voz en off | 2,5 |
| `Segundos por acción` | Lo que suma cada párrafo de acción | 2 |

## guion.md

El de `culebron-guion/referencias/formato-guion.md`, sin cambios. Los comentarios HTML no cuentan.

- Escena: `## EP01-E01 INT. · Lugar · Momento`. El ID de escena se escribe siempre completo, `EP01-E03`, en el guion, el storyboard, las revisiones y cualquier nota. Por compatibilidad, el script lee formas abreviadas antiguas con un aviso, pero no se usan.
- Diálogo: `NOMBRE (acotación): texto`, nombre en MAYÚSCULAS.
- Marcas válidas: `[VOZ EN OFF]`, `[FUERA DE CUADRO]`, `[SONIDO]`, `[TEXTO EN PANTALLA]`, `[CONTINUIDAD]`, `[TRANSICIÓN]`. `[VO]`, `[OFF]` y `[OS]` se aceptan con aviso; cualquier otra es error.
- Líneas de acción seguidas sin línea en blanco forman un solo párrafo.

## diseno-visual.md

Una ficha por `## Tipo · Nombre`, con `Tipo` = `Personaje`, `Vestuario`, `Lugar` u `Objeto`. Las viñetas antes de la primera ficha son datos generales (formato, época).

```markdown
## Personaje · Valentina Rojas
- Rasgos fijos: …
- Voz: …
- Alias: Vale
- Frase de continuidad: `29-year-old Latina woman, oval face, …`
```

- La frase de continuidad puede ir entre comillas invertidas o en un bloque ```` ```text ```` en la línea siguiente.
- `Alias` (opcional, separados por coma) sirve cuando el guion o el storyboard llaman al personaje de otra forma.
- `Frase de manos` (opcional) es la frase en inglés que identifica las manos del personaje (una cicatriz, un anillo, manos viejas). La piden los planos de solo manos (ver storyboard).
- Cómo se reconoce un nombre, sin importar mayúsculas ni tildes:
  1. **Coincidencia exacta** con el nombre de una ficha o con uno de sus alias. Si la hay, gana, aunque el nombre calce a medias con otras fichas.
  2. Si no hay exacta, **coincidencia parcial** con el nombre o con un alias («Valentina» → «Valentina Rojas»).
  3. Si la parcial calza con dos o más fichas, el nombre es **ambiguo** y `revisar.py` lo marca. Se arregla con el nombre completo o con un alias exacto: si «Cárcamo» calza con «Elías Cárcamo» y con «Niño Cárcamo», `Alias: Cárcamo` en la ficha de Elías lo resuelve.

## storyboard.md

Un bloque por plano, como en `culebron-storyboard`:

```markdown
## P01-07 · La cachetada
- Escena: EP01-E03 · Salón del restaurante, noche
- Duración: 2 s
- Tamaño: primer plano · Ángulo: frontal · Movimiento: fijo
- Acción con fin: …
- Luz: …
- Personajes: Valentina, Doña Mercedes
- Continuidad: Personaje Valentina + Vestuario uniforme de mesera
- Sonido: …
```

- ID del plano: `P` + capítulo con dos dígitos + `-` + número del plano con dos dígitos. Único en el capítulo.
- Varios campos en una viñeta se separan con ` · `. Un trozo sin `Campo:` se suma al campo anterior (así `Escena: EP01-E03 · Salón…` guarda el lugar).
- `Escena:` lleva el ID completo, `EP01-E03`; lo que sigue al ID es el lugar.
- `Personajes:` (opcional, agregado por las herramientas) dice quién está **en cuadro con la cara**. Si no está, se toman los nombres que siguen a `Personaje` en `Continuidad:`. `Personajes: ninguno` para planos sin gente.
- **Planos de solo manos u otra parte del cuerpo:** `En cuadro: manos de Elías` (varias, separadas por coma: `En cuadro: mano de Elías, mano de Fermín`), o bien `Personajes: Elías (solo manos)`. Ese personaje no pide su frase de cara en el prompt, pero sí su `Frase de manos` si la ficha la tiene, y la frase de cada `Vestuario` que se cite en `Continuidad:` («Vestuario Elías ropa de taller»).
- El cierre del storyboard va bajo `## Resumen del capítulo` (duración total, fichas nuevas, dudas). Los subtítulos `##` que no son un ID de plano se ignoran.
- Duración en segundos, con coma o punto (`2,5 s`).

## prompts.md

Un bloque por plano, con el mismo ID del storyboard:

````markdown
## P01-07 · La cachetada
- Modo: imagen a video (referencias: cuadro inicial P01-07, cara de Valentina)
- Duración: 2 s · Audio: sale del modelo
- Proveedor: kling-api   (opcional: seedance | kling-api | kling-mcp)
- Modelo: kling-2.6      (opcional: ID exacto del modelo de ese proveedor)

### Cuadro inicial
```text
…
```

### Video
```text
…
```

### Negativos
```text
(opcional)
```
````

- Las referencias van entre paréntesis en `Modo:` o en un campo `Referencias:` separado por comas.
- `Proveedor:` elige con qué se genera **ese plano** y manda sobre `Producción:` de `serie.md`. `produccion.py plan --proveedor …` fuerza uno para todo el plan. Regla de `culebron-prompts`: planos con cara realista por Kling, planos sin cara pueden ir por Seedance.
- `Modelo:` es el ID exacto del modelo para ese plano (por ejemplo `kling-2.6`); manda sobre `Modelo seedance:` o `Modelo kling:` de `serie.md`. No sirve para elegir proveedor: para eso está `Proveedor:`.
- La frase de continuidad de cada personaje en cuadro tiene que aparecer **literal** en el cuadro inicial (o en el video, si el plano no tiene cuadro inicial). Solo se ignoran los saltos de línea. En los planos de solo manos, en vez de la frase de cara van la frase de manos y la del vestuario citado.

## revision-guion.md y revision.md

Cada capítulo tiene dos revisiones de `culebron-revision`:

| Revisión | Archivo | Alternativa |
|---|---|---|
| Del guion (antes del storyboard) | `capitulos/EPxx/revision-guion.md` | `revision/EPxx-revision-guion.md` |
| Final, de storyboard y prompts (antes de producir) | `capitulos/EPxx/revision.md` | `revision/EPxx-revision.md` |

De cada una se leen `Puntaje: 31/40` (o la fila `Total` de la tabla) y `Veredicto: …`. El panel y `culebron_lib.estado_serie` muestran las dos y calculan el siguiente paso con ellas.


## Claves de `serie.md` para producir

- `Producción: seedance | kling-api | kling-mcp`: proveedor por defecto de los planos que no dicen `Proveedor:` en `prompts.md`.
- `Modelo seedance: dreamina-seedance-2-5-flash-261115` y `Modelo kling: …`: el modelo de cada proveedor.
- `Resolución de video: 720p`
- `Precio seedance: 0,15` y `Precio kling: 0,10`: precios en US$ por segundo, solo para estimar. También se pueden poner en `produccion/precios.json`.
- Segundos cobrados: Seedance cobra mínimo 3 s por video (un plano de 1,5 s se cobra como 3 s); Kling cobra 5 o 10 s.

## Imágenes

- **Cuadro inicial de cada plano:** `produccion/EP01/cuadros/P01-01.png`. Si falta, `produccion.py plan` igual lista y cotiza el plano con el aviso «falta el cuadro inicial», y `ejecutar` no genera nada hasta que esté.
- **Referencias de personajes y lugares:** `referencias-visuales/<nombre>.png`.
- **Foto de la ficha en el panel:** el campo `Imagen:` de la ficha. Si no está, el panel busca en `referencias/`, `imagenes/` o `fichas/` un archivo cuyo nombre contenga el del personaje.

## Registro de producción

`produccion/registro.jsonl` tiene una línea JSON por trabajo, con estos campos: `id`, `capitulo`, `plano`, `proveedor`, `modelo`, `estado` (`ok`, `rechazado` o `error`), `motivo`, `costo_usd`, `tokens`, `archivo` y `fecha`.
