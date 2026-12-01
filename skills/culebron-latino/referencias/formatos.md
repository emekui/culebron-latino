# Formatos que leen las herramientas

Los scripts de `scripts/` (`duracion.py`, `revisar.py` y `culebron_lib.py`) leen los archivos de la serie con este formato. Son tolerantes: si algo no calza, lo avisan y siguen. Lo que está aquí es la forma **canónica**; las variantes aceptadas van al final de cada sección.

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

- Escena: `## EP01-E01 INT. · Lugar · Momento`. Se acepta `## E03 …` o `## ESC03 …` (se lee como `EP01-E03` según la carpeta) con aviso.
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
- `Alias` (opcional) sirve cuando el guion o el storyboard llaman al personaje de otra forma.
- Un personaje se reconoce por nombre completo, por una parte del nombre que no se confunda con otro («Valentina» → «Valentina Rojas») o por alias, sin importar mayúsculas ni tildes.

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
- Varios campos en una viñeta se separan con ` · `. Un trozo sin `Campo:` se suma al campo anterior (así `Escena: ESC03 · Salón…` guarda el lugar).
- `Escena:` acepta `EP01-E03`, `ESC03` o `E03`; lo que sigue al ID es el lugar.
- `Personajes:` (opcional, agregado por las herramientas) dice quién está **en cuadro**. Si no está, se toman los nombres que siguen a `Personaje` en `Continuidad:`. `Personajes: ninguno` para planos sin gente.
- Duración en segundos, con coma o punto (`2,5 s`).
- Los subtítulos `##` que no son un ID de plano (por ejemplo `## Cierre` o `## Dudas`) se ignoran.

## prompts.md

Un bloque por plano, con el mismo ID del storyboard:

````markdown
## P01-07 · La cachetada
- Modo: imagen a video (referencias: cuadro inicial P01-07, cara de Valentina)
- Duración: 2 s · Audio: sale del modelo
- Modelo: (opcional)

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
- La frase de continuidad de cada personaje en cuadro tiene que aparecer **literal** en el cuadro inicial (o en el video, si el plano no tiene cuadro inicial). Solo se ignoran los saltos de línea.

## revision.md

Se busca en `capitulos/EPxx/revision.md` y, si no está, en `revision/EPxx-revision.md`. Se leen `Puntaje: 31/40` (o la fila `Total` de la tabla) y `Veredicto: …`.


## Claves de `serie.md` para producir

- `Producción: seedance | kling-api | kling-mcp`: con qué se generan los videos.
- `Modelo seedance: dreamina-seedance-2-5-flash-261115` y `Modelo kling: …`: el modelo de cada proveedor.
- `Resolución de video: 720p`
- `Precio seedance: 0,12` y `Precio kling: 0,10`: precios en US$ por segundo, solo para estimar. También se pueden poner en `produccion/precios.json`.

## Imágenes

- **Cuadro inicial de cada plano:** `produccion/EP01/cuadros/P01-01.png`.
- **Referencias de personajes y lugares:** `referencias-visuales/<nombre>.png`.
- **Foto de la ficha en el panel:** el campo `Imagen:` de la ficha. Si no está, el panel busca en `referencias/`, `imagenes/` o `fichas/` un archivo cuyo nombre contenga el del personaje.

## Registro de producción

`produccion/registro.jsonl` tiene una línea JSON por trabajo, con estos campos: `id`, `capitulo`, `plano`, `proveedor`, `modelo`, `estado` (`ok`, `rechazado` o `error`), `motivo`, `costo_usd`, `tokens`, `archivo` y `fecha`.
