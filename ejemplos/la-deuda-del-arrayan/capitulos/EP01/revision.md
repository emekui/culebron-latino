# EP01 · Revisión final

- Alcance: storyboard y prompts EP01, contra el guion aprobado y `diseno-visual.md`
- Modo: autorrevisión (la hizo el mismo autor del material; conviene una revisión independiente antes de gastar créditos)
- Puntaje: 25/30
- Veredicto: APROBADO CON NOTAS
- Decisiones del autor que no se discuten: guion aprobado en `revision-guion.md`; planos con cara por Kling y sin cara por Seedance.
- Chequeos mecánicos: `revisar.py --capitulo EP01` sin errores ni avisos; el storyboard suma 87 s en 36 planos; `produccion.py plan --sin-guardar` estima US$ 17,40 por una pasada (Seedance 12 videos, 36 s cobrados; Kling 24 videos, 120 s cobrados), sin contar fichas, cuadros iniciales ni reintentos.

## Puntaje (pauta de la revisión final)

| Criterio | Puntaje | Evidencia |
|---|---|---|
| Fidelidad al guion | 5 | Las tres escenas tienen planos; los diálogos van textuales en `Sonido:` y en los prompts de video («Está cerrado, caballero.», P01-21). Nada inventado. |
| Continuidad de personajes y vestuario | 4 | Frases de continuidad literales en todos los planos con cara; los planos de manos llevan `En cuadro: manos de …`, la frase de manos (`small white scar across the knuckles`, `old wrinkled hand`) y la del vestuario citado. No es 5: la mano del niño (P01-07) y la de Elías (P01-08) no comparten ninguna frase, y de eso depende el salto de tiempo (REV-008). |
| Continuidad de lugar, luz y objetos | 4 | Galpón con luz del portón de día y ampolleta de noche, siempre del mismo lado; cuchillo nuevo en EP01-E01 y oxidado en EP01-E03; cepillo embarrado desde P01-13. Riesgo: en P01-20 la lluvia del fondo tiende a mojar el poncho que debe quedar seco. |
| Prompts listos para copiar | 5 | Cada cuadro inicial muestra solo el comienzo; una acción con fin por plano; `No subtitles, no background music` en todos; sin rutas ni notas dentro del texto a copiar. |
| Factibilidad con IA | 3 | El zorro actúa en tres planos (P01-01, P01-04, P01-06); manos, alambre y pata en el mismo cuadro (P01-03); lluvia detrás de un poncho seco (P01-20). |
| Producción y costo | 4 | Cada plano dice su proveedor (`- Proveedor:`): caras por `kling-api`, zorro, manos y objetos por `seedance`. Se cobran 156 s por 87 s útiles porque 27 planos duran menos del mínimo (3 s en Seedance, 5 s en Kling). |
| **Total** | **25/30** | Listo para producir, con notas. |

## Riesgos (bloqueantes si aparecen)

| Riesgo | Resultado |
|---|---|
| Personas reales | Ninguna. Fichas de cara generadas desde rasgos inventados; ninguna foto real de referencia. |
| Menores | El niño aparece solo en el prólogo (P01-02 a P01-07), protegido: se arrodilla, corta el alambre y se va. Sin heridas, caídas ni llanto; ningún plano lo pone en peligro. |
| Violencia con animales | El lazo solo sujeta al zorro: `No blood` en P01-03; sin heridas ni pelaje arrancado. |
| Marcas | Ninguna: `unbranded` en la chaqueta de Rodrigo, el candado y la cadena. |
| Texto incrustado | Ninguno. El salto de veinticinco años se cuenta por la mano (P01-07 → P01-08), sin rótulo. |

## Observaciones

## Menor · REV-008 · El salto de tiempo depende de dos manos que no comparten nada
- Dónde: storyboard.md / P01-07 → P01-08; prompts.md / P01-07 y P01-08
- Evidencia: P01-07 «A child's open empty hand, palm down, resting on dark mud»; P01-08 «An adult man's hand with a small white scar across the knuckles… the hand in the same place of the frame as the previous shot».
- Efecto: si las dos manos no se leen como la misma persona, el público cree que EP01-E02 es otra historia (lo que advirtió REV-006 de `revision-guion.md`).
- Cambio pedido: generar estos dos planos antes que el resto y verlos seguidos. Si no se entiende, sumar en las dos manos el mismo gesto o el mismo ángulo de la muñeca, sin texto en pantalla.
- Devolver a: culebron-storyboard

## Menor · REV-009 · Mano, alambre y pata en el mismo plano
- Dónde: storyboard.md / P01-03
- Evidencia: «la mano del niño… corta el alambre de un tirón con el cuchillo… la pata color óxido del zorro se suelta y sale de cuadro».
- Efecto: tres cosas chicas en contacto en 2,5 s; los modelos suelen fundir dedos, alambre y pata.
- Cambio pedido: si falla dos veces, partir en dos planos (corte del alambre / pata que sale) o tapar el contacto con el ángulo.
- Devolver a: culebron-storyboard

## Menor · REV-010 · La lluvia moja el poncho seco
- Dónde: prompts.md / P01-20
- Evidencia: «stands still while heavy rain pours behind him; the poncho is completely dry» y, en el video, «rain falls behind him but never touches him».
- Efecto: el detalle que hace raro a Fermín es el más difícil de sostener: el modelo tiende a mojarlo o a sacar la lluvia.
- Cambio pedido: si en la primera prueba sale mojado, dejar la lluvia solo afuera del portón y poner a Fermín un paso adentro, bajo el techo, sin cambiar el resto del plano.
- Devolver a: culebron-prompts

## Nota · REV-011 · Planos cortos que se cobran enteros
- Dónde: storyboard.md / Resumen del capítulo; prompts.md (cabecera)
- Evidencia: 27 de 36 planos duran menos de 3 s; Seedance cobra 3 s por video y Kling 5 s. El plan cobra 156 s por 87 s útiles.
- Efecto: el costo casi se duplica sin sumar nada en pantalla.
- Cambio pedido: generar P01-26 y P01-28 (mismo cuadro de Fermín) en una sola toma y cortar alrededor de P01-27; el resto se genera al mínimo y se recorta en la edición.
- Devolver a: culebron-prompts

## Nota · REV-012 · El storyboard queda cerca del máximo
- Dónde: storyboard.md / Resumen del capítulo
- Evidencia: «Duración total: 87 s» contra un máximo de 90 s; el guion estimaba 76,4 s.
- Efecto: si se suma medio segundo de neblina (REV-008) o se alarga una reacción, se pasa.
- Cambio pedido: si hay que sumar tiempo, sacar primero P01-33 (el anillo junto al cepillo), que repite lo que ya se ve en P01-35.
- Devolver a: culebron-storyboard
