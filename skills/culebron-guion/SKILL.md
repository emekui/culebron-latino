---
name: culebron-guion
description: Escribe, continúa o pule el guion de un capítulo de microdrama vertical latino (60 a 90 s) en Markdown listo para producir, respetando la voz del autor. Úsalo cuando pidan «escribe el capítulo», «guion», «pasa la escaleta a guion», «diálogos», «mejora los diálogos», «pule el guion», «quítale lo de IA» o «ordena el formato de este guion». No arma la biblia ni la escaleta, no hace planos ni prompts de video y no hace la revisión final.
license: MIT
---

# Culebrón Guion

Convierte la idea de un capítulo en un guion que se puede actuar, grabar o generar con IA, y que mueve la historia de verdad. Un capítulo dura de 60 a 90 s en formato vertical.

**Entregable único:** `capitulos/EP01/guion.md` (EP02, EP03… según el capítulo). No crees fichas aparte, tablas de beats ni actas: todo vive en el guion.

## Formato en una mirada

- Título del capítulo: `# EP01 · Título del capítulo`
- Escena: `## EP01-E01 INT. · Lugar · Noche`
- Diálogo: `PERSONAJE (acotación breve): texto`
- Marcas al inicio de línea: `[VOZ EN OFF]`, `[FUERA DE CUADRO]`, `[SONIDO]`, `[TEXTO EN PANTALLA]`, `[CONTINUIDAD]`, `[TRANSICIÓN]`

Detalle completo y ejemplo en [formato-guion.md](referencias/formato-guion.md).

## Por dónde entrar

- **Hay escaleta o biblia** (de `culebron-desarrollo`): lee con qué situación abre el capítulo, qué quiere cada personaje ahora, qué cambia y dónde corta. Escribe directo.
- **Solo hay una idea**: aclara en la conversación el subidón del capítulo (la revancha, la revelación, la risa o el golpe emocional) y su causa, y escribe. No inventes una biblia completa.
- **Hay un guion terminado del autor**: respeta su estilo. Cambia solo lo que te piden. «Quítale lo de IA» no significa borrar la voz del autor.
- **Hay un guion desordenado**: conserva palabra por palabra los diálogos y la trama; solo ordena escenas, acción, diálogos y marcas en el formato.

## Flujo de trabajo

1. **Define el capítulo en cuatro datos**: el subidón (qué viene a ver el público), la situación con que abre, el resultado que queda firme y el corte final.
2. **Escribe de corrido**. Ten claro qué hace cada escena y cómo cambia la situación al final de ella, sin guardarlo en otro archivo. Si piden el capítulo completo, escríbelo completo.
3. **Revisa antes de entregar**: hechos de la biblia, reglas de «obligatorio» y «prohibido», paja que explica al público lo que ya vio, frases repetidas. Recorta con [oficio-del-guion.md](referencias/oficio-del-guion.md).
4. **Revisa el diálogo en voz alta**: cada línea se tiene que poder decir en 2 a 3 s y sonar al país y la clase del personaje. Guía en [dialogo-latino.md](referencias/dialogo-latino.md).

## Reglas de escritura

- **No inventes hechos.** Nada de cifras, documentos, parentescos o reglas que no estén en el material. Si un cambio altera el rumbo de la trama, pregunta antes.
- **Enfrentamientos con ventaja clara.** En cada choque se nota quién gana terreno y con qué: una prueba, un permiso, un secreto, un costo. Nada de rivales que se quedan mudos sin razón ni salvadores caídos del cielo.
- **Lo que se puede actuar no se dice.** Los giros se ven y se oyen: una foto que aparece, una llave que cambia de mano, un mensaje que entra. La `[VOZ EN OFF]` es para el contraste entre lo que se dice y lo que se piensa, no para explicar.
- **El primer segundo engancha solo.** Una acción en conflicto, una imagen rara, un audio o un texto que impacta. Nada de paisajes de establecimiento.
- **Cierra en la cima.** Corta en el golpe y antes de la reacción larga. El público tiene que querer el capítulo siguiente.
- **Continuidad firme.** Heridas, deudas, objetos clave y quién sabe qué deben cuadrar hasta el final. `[CONTINUIDAD]` solo anota cambios ya mostrados en escena.
- **Pocos personajes y planos cortos.** Máximo 3 o 4 personajes con texto por capítulo y 2 o 3 locaciones. Así es factible producir con IA.
- **Para acortar**, saca primero pasillos, verificaciones repetidas y explicaciones. En el clímax conserva el estallido, la frase que remata y el gesto que cierra.

## Saltos de tiempo sin texto en pantalla

Un «años después» no se escribe como rótulo: el video no lleva texto incrustado. Se cuenta con imagen y sonido, y se anota con `[TRANSICIÓN]`:

- **Corte por objeto o por mano:** el mismo objeto o la misma mano en el mismo lugar del cuadro, antes y después (`[TRANSICIÓN] De la mano vacía del niño, corte a la mano de Elías adulto, en el mismo lugar del cuadro.`). Es lo más barato y lo más claro con IA.
- **Voz en off:** una línea que fija el tiempo sin explicarlo (`[VOZ EN OFF] ELÍAS: Veinticinco años guardé ese lazo.`).
- **Cambio de luz o de vestuario:** la misma casa con otra luz, el mismo personaje con ropa de otra época, el objeto gastado.
- Nunca un fundido de una cara de niño a una cara de adulto: es caro e inestable con IA.

`[TEXTO EN PANTALLA]` solo sirve, si la serie lo permite, para un letrero o un mensaje que **existe dentro de la historia** (un cartel, un celular, una lápida), no para un rótulo de tiempo.

## Límites de contenido

- Un menor puede protagonizar un prólogo de infancia (rescate, juego, aventura), siempre protegido, sin violencia gráfica contra él y nunca en romance ni con contenido sexual. Todo romance y conflicto de pareja es entre adultos.
- Ningún personaje es una persona real ni se parece a una con nombre o cargo reconocible.
- Sin marcas comerciales: «el celular», «la bebida», «la app del banco».
- No copies personajes, títulos ni tramas de novelas, series o películas existentes. Inspírate en los arquetipos del melodrama, no en una obra puntual.
- Sin garabatos. La rabia y el humor se hacen con ingenio, ritmo e intención.

## Duración aproximada

Sin herramientas, estima en la conversación: unas 2,5 palabras por segundo de diálogo en español a ritmo de microdrama, más 1 a 2 s por cada línea de acción con peso. Di que es una estimación. Un capítulo de 60 a 90 s rara vez supera 130 a 180 palabras de diálogo.

## Cuándo está listo

El capítulo pedido está completo en `capitulos/EP01/guion.md`, la causa y el efecto se entienden sin explicar, los diálogos se pueden decir y actuar, y el final corta donde se planeó. La revisión independiente es de `culebron-revision`. La parte visual empieza solo si el usuario la pide.

## Referencias

- [formato-guion.md](referencias/formato-guion.md): encabezados, diálogo, marcas y ejemplo completo.
- [oficio-del-guion.md](referencias/oficio-del-guion.md): mostrar, enfrentamientos, giros, recorte, gancho y cierre.
- [dialogo-latino.md](referencias/dialogo-latino.md): cómo habla cada país y cada clase social, y cómo sacar lo que suena a IA.

Método derivado de Drama Skills (zenstory-ai, MIT).
