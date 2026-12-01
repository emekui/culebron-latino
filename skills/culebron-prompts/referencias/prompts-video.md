# Prompts de video

El prompt de video no describe cómo se ve el plano (eso ya lo fija el cuadro inicial). Describe **qué pasa**: quién se mueve, cómo, hasta dónde, qué hace la cámara y qué se oye.

## 1. Dos modos

- **Imagen a video (recomendado):** subes el cuadro inicial (y si el modelo lo permite, la cara de referencia). El prompt no repite ropa ni cara; parte de la postura inicial y se concentra en la acción. Si no subes imagen que fije la ropa, la frase de continuidad del vestuario sí va.
- **Texto a video:** sin imagen. El prompt describe todo: personajes con su frase de continuidad, lugar, encuadre, luz y después la acción. Úsalo solo para planos sin cara reconocible (manos, objetos, paisajes, multitudes de espalda) o pruebas rápidas.

Si solo subes referencias de personaje o lugar, sin cuadro inicial, escribe el encuadre exacto (`framed from mid-chest up, face fills the upper third`), o el modelo abre en plano general.

## 2. Estructura

```text
[Encuadre y cámara] [Postura inicial] [Acción principal con su fin] [Reacción] [Sonido] [Posición final] [Exclusiones mínimas]
```

Ejemplo (imagen a video, 4 s):

```text
Static medium close-up, one continuous 4-second shot. Starting from her standing with the envelope pressed against her chest. She slowly opens the flap with her right thumb, pulls out a folded paper and unfolds it. Her eyes stop on the page; her lips part, then press tight together; her left hand rises to cover her mouth. She holds still, staring at the paper, until the end. Quiet kitchen hum, paper rustling. No subtitles, no background music.
```

- **Tiempo presente**, en el orden en que ocurre.
- **Partir de lo quieto.** No «ella está por levantarse»; «ella está sentada, las manos en las rodillas».
- **Causa → acción → contacto → resultado:** «suena la puerta; ella gira la cabeza hacia cuadro izquierdo; se pone de pie apoyando la mano en la mesa; queda de pie, mirando la puerta».
- **Lo que ya se sostenía, se sigue sosteniendo:** si en el plano anterior él la tenía del brazo, dilo («still gripping her arm»).
- **Sin medidas imposibles:** nada de «gira 7 grados». Sí: «gira la cabeza hasta mirar por encima del hombro».

## 3. Actuación con fin claro

Las emociones sueltas («shocked», «devastated») hacen que la cara se mueva sin control. Traduce la emoción a lo que se ve, en orden:

1. **Algo la detiene:** la mirada se fija, la mano se detiene, contiene la respiración.
2. **La emoción se filtra:** el ceño se frunce apenas, la sonrisa se congela, la mandíbula se aprieta.
3. **El cuerpo decide:** se echa hacia atrás, empuja el papel, se levanta, da la espalda.
4. **Queda quieta:** sostiene la posición hasta el final del plano.

Una palabra de emoción + dos señales visibles funciona mejor que una lista larga o que solo la palabra: `She freezes — eyes locked on the photo, thumb stopped mid-scroll — and holds.`

**Cuánto actuar:** en realismo, contenido en lo cotidiano y un solo gesto grande en el clímax (alzar la vista de golpe, girarse y salir). En animación o en culebrón muy intenso, se puede exagerar más.

**Varios personajes:** solo actúa quien cambia. Si todos reaccionan, que reaccionen distinto y a destiempo: la que sabía el secreto baja la vista; el que no sabía se gira medio segundo después.

**Duración y acción:** en 2 s cabe una reacción; en 4 s, una acción con su reacción; en 5 s, dos acciones encadenadas. Más que eso, se rompe el movimiento o se pierde el final. Si no cabe, se parte el plano.

## 4. Lenguaje de cámara

| Quieres | Escribe |
|---|---|
| Cámara quieta | `static shot`, `locked-off camera` |
| Acercarse lento a la cara | `slow push-in from medium shot to close-up on her face` |
| Alejarse | `slow pull-back revealing the room` |
| Acercamiento brusco (gancho o revelación) | `fast push-in to an extreme close-up of his eyes` |
| Seguir a alguien | `handheld tracking shot following her from behind` |
| Girar la cámara | `pan left to reveal the man at the door` |
| Por encima del hombro | `over-the-shoulder shot from behind him, his shoulder blurred in the foreground` |
| Lente | `85mm, shallow depth of field` (cara aislada); `35mm` (cercano y natural); `24mm` (espacio, opresión) |

- **Un movimiento por tramo.** No pidas «static» y «push-in» en el mismo tramo. Si la cámara espera y después se mueve, divide el tiempo:

```text
0–1.5 s: static medium shot, she reads the message.
1.5–4 s: slow push-in to a close-up as her eyes fill with tears.
```

- Los tramos no se superponen y suman exactamente la duración del plano. Si sobra tiempo, el modelo alarga todo en cámara lenta; si falta, corta el final.
- Para mantener un plano sin cortes, dilo: `one continuous shot, no cuts`. Algunos modelos insertan cortes solos.

## 5. Sonido y diálogo

- **Audio del modelo:** diálogo entre comillas, en español, textual. Antes: quién habla, cómo y con qué acento.
  `She says in Spanish with a soft Colombian accent, low and steady: "Usted no tiene idea de lo que hizo."`
- Quien no habla: `the man listens with lips closed`.
- Varios diálogos: uno a la vez, en orden, `one speaker at a time`.
- **Voz en off:** `her voice-over is heard; her lips stay closed`.
- **Ambiente y efectos:** di qué los provoca y cuándo: `a chair scrapes as he stands`.
- **Música:** no. Se pone en edición. Escribe `no background music` (no «silencio total», que borra también las voces).
- **Doblaje posterior:** no pongas el texto. Describe cuándo abre la boca, el ritmo y la respiración.
- **Tiempo para hablar:** en español natural se dicen de 2,5 a 3,5 palabras por segundo. Resta el tiempo de reacción y de movimiento. Una frase de 10 palabras necesita unos 3 a 4 s libres. Muchos modelos tardan medio segundo o más en empezar a hablar.
- **El diálogo no se inventa ni se corrige** en el prompt. Si no cabe, vuelve al guion.

## 6. Qué negativos sí sirven

Los negativos largos («no deformed hands, no extra fingers, no bad anatomy, no blur…») casi no ayudan y ensucian el prompt. Sirven los que atacan un problema concreto del modelo o del plano:

| Problema | Negativo útil |
|---|---|
| El modelo agrega subtítulos o letras | `no subtitles, no on-screen text` |
| Agrega música | `no background music` |
| Corta el plano en dos | `one continuous shot, no cuts` |
| El que no habla mueve la boca | `[nombre/descripción] keeps lips closed` |
| Aparecen logos en ropa o envases | `unbranded, no logos` |
| Notificaciones flotando en el aire | `the notification appears only on the phone screen, nothing floating in the air` |
| Personajes extra | `only these two people in the room` |

Mejor aún: **dilo en positivo**. En vez de «que no se le vea la cara al hablar por teléfono», escribe «she talks on the phone in profile».

## 7. Escenas difíciles

- **Dos manos peleando por un objeto:** el modelo los fusiona. Mejor: uno lo tiene y lo aprieta contra la mesa, el otro mira su mano. O dos planos.
- **Pensamientos y negaciones** («no lo toma»): no se ven. Escribe lo visible: «sus manos quedan quietas sobre la mesa».
- **Movimientos finos de dedos** (abrir un collar, enhebrar): tapa el detalle con la mano o el ángulo, o pártelo en dos planos.
- **Espejos:** de lado, con el reflejo desenfocado.
- **Golpes:** un tramo por golpe, un solo atacante a la vez. Describe el recorrido del golpe y cómo el cuerpo del otro lo recibe (gira, retrocede, choca con la pared). Nunca la deformación de la cara.
  `0–1 s: he swings his right fist toward the other man's jaw; 1–2 s: the other man's head snaps to frame left and he stumbles back into the shelf, bottles rattling.`

## 8. Cuando el resultado falla

| Síntoma | Ajuste |
|---|---|
| La cara cambió | sube la referencia de cara además del cuadro inicial; reduce los giros de cabeza; acorta el plano |
| No terminó la acción | menos acciones, posición final explícita, `holds still until the end` |
| Cámara lenta rara | los tramos no suman la duración; ajusta |
| Se movió todo menos lo pedido | nombra quién se mueve y quién `stays still` |
| Cortes inesperados | `one continuous shot, no cuts`; cuadro inicial y final con la misma cámara |
| Habló otro personaje | `one speaker at a time`, labios cerrados para el resto |

Corrige solo el síntoma de ese intento. No repitas la misma frase tres veces para «darle más peso».
