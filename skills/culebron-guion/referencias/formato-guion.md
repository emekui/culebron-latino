# Formato del guion

Un solo archivo Markdown por capítulo: `capitulos/EP01/guion.md`. El formato es simple para que lo lea una persona y también un script de producción.

## 1. Qué va y qué no va

**Va:** escenas, acción visible, diálogo, voz en off, sonidos clave, textos en pantalla, notas de continuidad y transiciones.

**No va:** tamaños de plano («primer plano», «plano general»), movimientos de cámara, prompts de imagen o video, notas de producción largas. Eso es de la etapa visual.

## 2. Título del capítulo

```markdown
# EP01 · La herencia de la casa azul
```

Un título por archivo. El número va con dos dígitos (EP01, EP12).

## 3. Encabezado de escena

```markdown
## EP01-E01 INT. · Cocina de la pensión · Noche
```

- `EP01-E01`: capítulo y número de escena, sin saltarse números.
- `INT.`, `EXT.` o `INT./EXT.`.
- Lugar concreto («Cocina de la pensión», no «Casa»).
- Momento: `Día`, `Noche`, `Amanecer`, `Atardecer`. Se puede sumar clima: `Noche, lluvia`.

## 4. Acción

Párrafos cortos, en presente, solo lo que se ve o se oye. Una idea por párrafo.

```markdown
Rosa deja el sobre sobre la mesa. No lo suelta.
```

Evita empezar un párrafo de acción con «Palabra corta:», porque se confunde con diálogo.

## 5. Diálogo

```markdown
ROSA (sin mirarlo): Firmaste sin leer. Como siempre.
TOMÁS: Eran papeles del banco.
ROSA (le muestra la última hoja): Del banco no. De tu hermano.
```

- Nombre del personaje en MAYÚSCULAS, igual en todo el guion.
- La acotación entre paréntesis es breve: un tono o un gesto pequeño. No es un párrafo.
- Cada línea se puede decir en 2 a 3 s. Si es más larga, córtala con una acción.

## 6. Marcas de producción

Siempre al inicio de la línea y entre corchetes.

| Marca | Uso | Ejemplo |
|---|---|---|
| `[VOZ EN OFF]` | Voz que no sale de la boca en escena: pensamiento, narración, recuerdo | `[VOZ EN OFF] ROSA: Esa noche aprendí a no firmar nada.` |
| `[FUERA DE CUADRO]` | Personaje presente pero que no se ve | `[FUERA DE CUADRO] TOMÁS: ¿Rosa? ¿Estás ahí?` |
| `[SONIDO]` | Sonido que cuenta algo | `[SONIDO] Vibra un celular sobre la mesa.` |
| `[TEXTO EN PANTALLA]` | Letrero o mensaje que existe dentro de la historia y el público tiene que leer (si la serie lo permite) | `[TEXTO EN PANTALLA] Mensaje: «Ya sé lo que hiciste.»` |
| `[CONTINUIDAD]` | Cambio de estado ya mostrado que la etapa visual no debe perder | `[CONTINUIDAD] Rosa ahora tiene el sobre; Tomás, la mano vendada.` |
| `[TRANSICIÓN]` | Paso de tiempo o salto especial, contado con imagen | `[TRANSICIÓN] Corte por la mano: la del niño, la del adulto, en el mismo lugar del cuadro.` |

Reglas de las marcas:

- `[CONTINUIDAD]` solo anota algo que ya ocurrió en escena. No sirve para afirmar que algo «nunca pasó» fuera de cuadro.
- `[TEXTO EN PANTALLA]` lleva el texto exacto entre comillas latinas «» y en pocas palabras. Solo para un letrero o un mensaje que existe en la historia; nunca para «años después» ni para un rótulo de lugar.
- Un salto de tiempo se marca con `[TRANSICIÓN]` y se cuenta con un corte por objeto o mano, una voz en off o un cambio de luz o de vestuario (ver «Saltos de tiempo» en `SKILL.md`).
- Un `[SONIDO]` por golpe importante; no llenes el guion de ambiente.

## 7. Notas del autor

Si hace falta una nota que no se va a grabar, va en comentario HTML y no se cuenta en la duración:

```markdown
<!-- Ojo: en EP03 se revela quién mandó el mensaje. -->
```

## 8. Ejemplo completo

```markdown
# EP01 · La herencia de la casa azul

## EP01-E01 INT. · Cocina de la pensión · Noche

[SONIDO] Un vaso se rompe contra el suelo.

Rosa, 40 años, delantal manchado, mira los vidrios. Frente a ella, Tomás guarda un papel en el bolsillo.

ROSA (seca): Sácalo.
TOMÁS: No es nada.
ROSA (estira la mano): Entonces no te cuesta.

Tomás duda. Le pasa el papel doblado. Rosa lo abre.

[TEXTO EN PANTALLA] «Cesión de derechos — Casa azul»

ROSA (baja la voz): Le vendiste la casa a tu hermano.
TOMÁS: Se la presté. Por un tiempo.
ROSA: Las casas no se prestan, Tomás.

[CONTINUIDAD] Rosa se queda con el documento.

## EP01-E02 EXT. · Puerta de la pensión · Noche

Un auto se detiene. Baja un hombre con llaves en la mano. Prueba una en la cerradura.

[FUERA DE CUADRO] ROSA: ¿Quién anda ahí?

El hombre gira la llave. La puerta se abre.

[TRANSICIÓN] Corte seco a negro.
```

## 9. Ordenar un guion ajeno

Cuando llega un guion con otro formato:

1. Conserva palabra por palabra diálogos, hechos y orden de la trama.
2. Separa cada escena con su encabezado `## EPxx-Eyy`.
3. Pasa los nombres a MAYÚSCULAS y el diálogo a `PERSONAJE (acotación): texto`.
4. Convierte indicaciones de sonido, texto o voz en off a sus marcas.
5. Lo que sea cámara o plano, sácalo del cuerpo y déjalo en un comentario para la etapa visual.
6. Si algo no se entiende, déjalo como comentario y pregunta; no lo reescribas.
