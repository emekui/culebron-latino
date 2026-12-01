---
name: culebron-revision
description: Revisión independiente de un microdrama vertical latino en dos momentos, la del guion (biblia, escaleta y guion) y la final (storyboard y prompts, con continuidad, factibilidad, riesgos y costo), antes de producir; entrega observaciones con evidencia, puntaje y veredicto, sin reescribir el material. Úsalo cuando pidan «revisa el capítulo», «¿engancha?», «revisión antes de producir», «revisa el guion», «revisa la escaleta», «revisa el storyboard», «revisa los prompts» o «¿está listo para grabar?».
license: MIT
---

# Culebrón Revisión

Revisa el material de un microdrama y dice, con pruebas, qué está listo y qué hay que corregir antes de gastar en producción. **No reescribe**: señala el problema, explica el efecto, pide un cambio puntual y lo devuelve al skill que corresponde.

Lo ideal es que revise alguien que no escribió el material. Si es una autorrevisión, dilo en el informe.

## Qué revisa

- **Biblia y escaleta** (de `culebron-desarrollo`): premisa, personajes, causa y efecto entre capítulos, promesas y cierres.
- **Guion** (`capitulos/EP01/guion.md`, de `culebron-guion`): gancho, subidón, cierre, diálogo, formato y continuidad.
- **Storyboard y prompts** (`storyboard.md`, `prompts.md` y `diseno-visual.md`, de `culebron-storyboard` y `culebron-prompts`):
  - **Continuidad:** cada persona en cuadro con su ficha y su frase literal (de cara, o de manos y vestuario en los planos de solo manos); vestuario, heridas y objetos en el estado correcto de escena a escena; luz del mismo lado; miradas que encajan entre contraplanos; saltos de tiempo contados con imagen, sin rótulo.
  - **Factibilidad:** una acción y un movimiento por plano; cuadro inicial que muestra solo el comienzo; animales, manos con objetos chicos, multitudes, lluvia, texto legible y caras que giran; duraciones contra el mínimo de cada proveedor.
  - **Riesgos y costo:** personas reales, menores, marcas, texto incrustado; proveedor por plano (caras realistas por Kling, sin cara por Seedance); segundos cobrados contra útiles (`produccion.py plan --sin-guardar`).
- **Factibilidad y riesgos** en todo el material: si se puede producir con IA y si hay contenido que no debe salir.

Si falta un documento, salta solo las revisiones que dependen de él y deja constancia.

## Dos revisiones por capítulo

| Revisión | Cuándo | Qué cubre | Archivo | Pauta |
|---|---|---|---|---|
| **Del guion** | Antes del storyboard | Biblia, escaleta y guion | `capitulos/EP01/revision-guion.md` | 8 criterios, /40 |
| **Final** | Antes de producir | Storyboard y prompts contra el guion aprobado y `diseno-visual.md` | `capitulos/EP01/revision.md` | 6 criterios, /30 |

Las dos pautas están en [rubrica.md](referencias/rubrica.md). El panel y `estado_serie` leen las dos. Si una revisión no es de un capítulo, va en `revision/<tema>-revision.md`.

## Entregable

Si hay que guardarlo, en el archivo de la tabla anterior. Si basta con responder, se responde en la conversación con la misma estructura.

```markdown
# EP01 · Revisión del guion

- Alcance: biblia, escaleta, guion EP01
- Modo: revisión independiente | autorrevisión
- Puntaje: 31/40
- Veredicto: CORREGIR

## Bloqueante · REV-001 · El giro contradice la escaleta
- Dónde: guion.md / EP01-E03
- Evidencia: «ANDRÉS: Nunca tuve hermanos.» La escaleta (EP01) dice que su hermano firma la cesión.
- Efecto: la revelación del cierre deja de tener sentido.
- Cambio pedido: alinear la línea con la escaleta, sin tocar el corte final.
- Devolver a: culebron-guion
```

Cada observación lleva **dónde** (archivo, escena, línea), **evidencia** (cita breve), **efecto**, **cambio pedido** y **a quién se devuelve**. Prohibido decir «suena a IA» o «le falta algo» sin citar.

## Flujo de trabajo

1. **Fija el alcance.** Qué documentos y qué capítulos, y qué decisiones del autor ya están tomadas (esas no se discuten).
2. **Revisa lo mecánico primero.** Numeración de escenas, formato de marcas, nombres consistentes, duración estimada, rutas o datos privados que no deberían estar. En la final: `revisar.py` sin errores y `produccion.py plan --sin-guardar` para el costo.
3. **Recorre la cadena.** Biblia → escaleta → guion; en la final, guion → storyboard → prompts, plano por plano. Si algo cambió en el camino, cita las dos versiones juntas.
4. **Puntúa con la pauta.** Usa [rubrica.md](referencias/rubrica.md): ocho criterios de 0 a 5 para el guion; seis para la revisión final.
5. **Busca lo genérico.** Usa [reparar-lo-plantilla.md](referencias/reparar-lo-plantilla.md). Solo se reporta un patrón repetido si hay al menos dos casos citados.
6. **Protege lo que funciona.** Si una versión nueva borró un buen gancho o una frase fuerte, anótalo en `## Ganchos que se perdieron` con la cita original.
7. **Clasifica y decide el veredicto** según las tablas de abajo.

## Gravedad

| Nivel | Cuándo | ¿Obliga a corregir? |
|---|---|---|
| Bloqueante | Riesgo legal o ético (ver pauta), contradicción que rompe la trama, formato que impide producir | Sí |
| Mayor | Daña la comprensión de causa y efecto, la continuidad o el gancho principal | Sí, salvo que el autor lo acepte por escrito |
| Menor | Mejora de oficio: frase genérica, ritmo parejo, escena larga | No |
| Nota | Gusto personal del revisor o alternativa | No |

Un tema de estilo nunca sube a Mayor. Una contradicción con un hecho ya firme (herida, deuda, secreto revelado) es Mayor desde el primer caso.

## Veredicto

| Veredicto | Condición |
|---|---|
| APROBADO | Sin bloqueantes ni mayores pendientes |
| APROBADO CON NOTAS | Sin bloqueantes; quedan menores, notas o mayores aceptados por el autor |
| PROVISORIO | Sin bloqueantes, pero falta ver material clave o hay puntos que se deciden al ver el resultado |
| CORREGIR | Hay un bloqueante o un mayor sin aceptar |

Además del veredicto, el puntaje orienta: bajo 24/40 casi siempre significa que el capítulo no engancha aunque no tenga errores graves.

## Al re-revisar

Revisa solo lo que se pidió corregir y que lo bueno siga intacto. No reabras escenas ya aprobadas. Una revisión nueva del mismo tipo reemplaza el archivo y guarda las rondas anteriores al final.

## Límites

- No cambies el guion, la escaleta, el storyboard ni los prompts; pide el cambio.
- No impongas tramas concretas («que se descubra que es su hermana»); di qué está repetido y qué debe cambiar, y deja la solución al autor.
- Las personas reales, las marcas, la copia de obras existentes y todo lo que rompa la regla de menores son siempre bloqueantes. La regla: un menor puede protagonizar un prólogo de infancia (rescate, juego, aventura), siempre protegido, sin violencia gráfica contra él y nunca en romance ni con contenido sexual. Todo romance y conflicto de pareja es entre adultos.

## Referencias

- [rubrica.md](referencias/rubrica.md): pauta de puntaje con criterios observables y riesgos.
- [reparar-lo-plantilla.md](referencias/reparar-lo-plantilla.md): cómo detectar y orientar el arreglo de lo genérico.

Método derivado de Drama Skills (zenstory-ai, MIT).
