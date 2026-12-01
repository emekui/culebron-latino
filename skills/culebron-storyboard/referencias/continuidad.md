# Continuidad: que la cara, la ropa y el lugar no cambien

En producción con IA cada plano se genera por separado. El modelo no recuerda el plano anterior: si no le repites lo mismo con las mismas palabras y la misma imagen de referencia, inventa otra persona. La continuidad no se revisa al final; se diseña antes.

## 1. Tres capas por ficha

Cada ficha de `diseno-visual.md` separa lo que nunca cambia de lo que cambia por capítulo y de lo que es solo del plano.

| Capa | Personaje | Lugar | Objeto |
|---|---|---|---|
| **Fija** (va en la ficha) | forma de la cara, cejas, ojos, nariz, boca, pelo, marcas (lunar, cicatriz), estatura, contextura, edad | distribución, puertas y ventanas, muebles que no se mueven, materiales | forma, tamaño, material, marcas propias |
| **Estado** (va en «Estado EP0X») | ropa completa, peinado, maquillaje, heridas, suciedad, embarazo visible | de día o de noche, lluvia, corte de luz, desorden después de una pelea | quién lo tiene, abierto o cerrado, roto, manchado |
| **Del plano** (va en el storyboard, no en la ficha) | expresión, postura, hacia dónde mira, qué mano usa | ángulo de cámara, lente | en qué mano está, en qué lado del cuadro |

- Un cambio que dura varias escenas o necesita imagen propia (la protagonista se pone el vestido rojo para la fiesta) se vuelve una ficha de **Vestuario** aparte: `Valentina — vestido de la fiesta`.
- Un cambio chico que dura un par de planos (hombro mojado, labio partido) se anota en el estado, con escena de inicio y de fin.
- Una herida de fin de capítulo sigue en el siguiente salvo que el guion diga que sanó.
- Flashbacks y sueños pueden romper la continuidad, pero se marcan: «flashback, 10 años antes, ficha Valentina — adolescente» (si muestra a un menor, vale la regla de toda la serie: un menor puede protagonizar un prólogo de infancia (rescate, juego, aventura), siempre protegido, sin violencia gráfica contra él y nunca en romance ni con contenido sexual. Todo romance y conflicto de pareja es entre adultos.)

## 2. Escribir rasgos que el modelo pueda dibujar

Nada de «guapa», «mirada intensa» o «aire misterioso». Eso no se ve. Escribe lo que una cámara registra:

- **Cara:** forma (ovalada, cuadrada, mandíbula ancha, mentón partido), cejas (rectas, arqueadas, pobladas), ojos (almendrados, caídos, separados), nariz (recta, ancha, con giba), boca (labios finos o gruesos), piel (tono y una marca: lunar, pecas, cicatriz).
- **Pelo:** largo, textura, color, peinado y por dónde cae.
- **Silueta reconocible de espaldas o de perfil:** hombros caídos, cuello largo, camina inclinado, trenza larga. Sirve para los planos donde no se ve la cara.
- **Escala entre personajes:** «Andrés le saca una cabeza a Valentina». Si no se dice, el modelo los iguala.
- **Diversidad real:** Latinoamérica no es un solo tono de piel. Elige rasgos coherentes con el lugar y la historia de cada familia, sin caricaturas.

## 3. La frase de continuidad (el candado)

Cada ficha clave lleva una **frase de continuidad**: una línea corta en inglés (los modelos de imagen la siguen mejor) que se pega **idéntica** en cada prompt donde ese personaje, vestuario u objeto aparece.

```text
Personaje:  29-year-old Latina woman, oval face, straight thick eyebrows, small mole under her left eye, dark brown wavy shoulder-length hair
Vestuario:  burgundy waiter apron over a short-sleeved white shirt, blank name tag
Objeto:     small gold locket with a scratched oval lid
Lugar:      narrow family restaurant, red-tiled floor, long wooden counter on the back wall, hanging warm pendant lamps
```

Reglas del candado:

- Sustantivos y adjetivos, sin verbos ni posiciones («in her hand», «on the table» van en el plano, no en el candado).
- No se parafrasea ni se reordena. Si cambias «dark brown» por «chestnut», el modelo lo toma como otra persona.
- No se le pone candado a todo: solo a lo que se repite en muchos planos y se nota si cambia (cara de los protagonistas, uniforme, el objeto que mueve la trama).
- Si en el plano ya va una imagen de referencia que fija esa cara o esa ropa, en el prompt de **video** se puede omitir el candado y gastar las palabras en la actuación. En el prompt de **imagen** siempre va.
- Prompt de imagen y de video en idiomas distintos: usa el mismo idioma para el candado en ambos o no lo cruces.

## 4. Fichas de personaje con IA, paso a paso

1. **Hoja de personaje frontal.** Cuerpo entero de frente más un recuadro de cabeza y hombros de perfil, fondo gris liso, luz suave frontal, sin texto ni flechas. Genera de 4 a 8 opciones.
2. **Elige una sola cara** y guárdala como referencia maestra (`referencias-visuales/valentina-cara.png`). Desde aquí, todo se genera **desde esa imagen**, no desde texto puro.
3. **Primer plano de cara** a partir de la maestra: es la referencia que más se usa en vertical. Revisa que el lunar, las cejas y el nacimiento del pelo coincidan.
4. **Cada vestuario** se genera con la cara maestra como referencia y solo cambia la ropa.
5. **Prueba de estrés:** genera la misma cara de tres cuartos, de perfil, llorando y con luz de noche. Si se pierde en alguna, ajusta la frase de continuidad antes de producir.
6. **Revisión de parecido:** compara la cara final con gente conocida. Si alguien dice «se parece a tal actriz», cambia dos rasgos marcados (cejas, nariz, mentón) y repite. Nunca uses fotos de personas reales como referencia de cara, ni nombres de famosos en el prompt.

## 5. Cómo evitar que la cara cambie

- **Siempre imagen de referencia + frase de continuidad.** Texto solo, nunca.
- **Derivar, no regenerar.** Si el plano siguiente es la misma cámara con otro gesto, edita el cuadro aprobado del plano anterior («ahora con los ojos llenos de lágrimas») en vez de generar desde cero.
- **Contraplano: cambia de referencia de lugar.** Al girar 180° la cámara, usa la imagen del lugar visto desde ese lado + la referencia de cara; no fuerces el fondo del plano anterior.
- **Una cara protagonista por plano** cuando se pueda. Dos personajes parecidos en el mismo cuadro tienden a mezclarse; diferéncialos por pelo, tono y ropa.
- **Evita lentes muy angulares en primer plano** (deforman la nariz) y movimientos violentos de cabeza en video (el modelo rehace la cara al volver).
- **Revisa en grupo.** Pon los cuadros iniciales del capítulo uno al lado del otro antes de pasar a video. Una cara distinta se ve de inmediato en la tira.

## 6. Luz y lugar

- **Cada lugar define de dónde viene la luz** (ventana al este, lámpara colgante sobre la mesa). En toda la escena la luz llega del mismo lado y con la misma temperatura.
- Ubica los muebles en relación unos con otros («la caja registradora está al final del mesón, junto a la puerta de la cocina»), no con «a la izquierda»: al cambiar de cámara la izquierda se invierte.
- Cuando la cámara cambia mucho de dirección, el cuadro dice qué se ve de izquierda a derecha y qué queda detrás de cámara. Eso evita que la puerta salte de pared.
- Lugares con época: un departamento de clase media de hoy no tiene tele de tubo, salvo que la historia lo pida. El desgaste normal (pintura descascarada, mantel gastado) sí se puede.

## 7. Texto en objetos

Todo objeto con letras elige una opción en su ficha:

1. **Legible:** texto exacto del guion (un mensaje en el celular: «No vengas. Ya sabe todo.»).
2. **Solo forma:** etiqueta o sello con colores, sin letras reconocibles.
3. **Liso:** sin texto.
4. **Se agrega en edición:** el área queda limpia para montar el texto después.

Nunca marcas reales. Si el guion nombra una, se cambia por un nombre inventado o se deja liso.
