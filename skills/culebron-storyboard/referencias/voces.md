# Voces y acentos

Una voz que cambia entre capítulos rompe al personaje tanto como una cara que cambia. Cada personaje que habla (en cuadro, en off o fuera de cuadro) lleva su línea de **Voz** en `diseno-visual.md`. Los que no hablan no la necesitan.

## 1. Voz fija vs. actuación del plano

| Va en la ficha (no cambia) | Va en el storyboard o el guion (cambia por escena) |
|---|---|
| Registro (grave, medio, agudo), textura (ronca, limpia, nasal, aireada), edad que suena | Respiración agitada porque viene corriendo |
| Ritmo habitual (rápido, pausado), cómo termina las frases | Un susurro, un grito, una palabra recalcada |
| Acento y país, palabras propias, cómo pronuncia los nombres de la serie | La voz quebrada en la escena del llanto |

Un cambio largo (la villana finge ser otra persona varios capítulos, el protagonista envejece 20 años) se anota como estado con inicio y fin, sin reescribir la voz base.

## 2. Cómo escribir la línea de voz

**Protagonistas y antagonistas** (detallado):

```markdown
- Voz: mezzo cálida, suena de 28 a 32; habla rápido y corta las frases cuando se enoja; al llorar baja el volumen en vez de gritar. Acento chileno urbano suave. Evitar: tono de locutora, dramatismo de doblaje.
```

**Secundarios** (una línea):

```markdown
- Voz: hombre de 50, ronco, habla corto y apurado; acento costeño colombiano.
```

- No uses emociones como descripción base («voz enojada»): eso es de la escena.
- Si dos personajes se enfrentan seguido y tienen voz parecida, escribe la diferencia: «Don Ernesto cierra las frases seco; Andrés las deja caer con un suspiro».
- Nombres propios con una sola pronunciación en toda la serie («Ximena» = «Jimena»). Anótalo una vez y no cambies.

## 3. Acentos por país (guía rápida)

Úsalos para dar lugar y clase social, nunca para burlarse. Elige un acento base para la serie y marca solo a quien viene de otro lado.

| País o zona | Rasgos útiles para la voz | Cuidado con |
|---|---|---|
| **México (centro)** | entonación cantadita al final, «¿mande?», «órale», ritmo medio | no convertirlo en acento de caricatura de telenovela de los 90 |
| **México (norte)** | más golpeado y directo, vocales abiertas | |
| **Colombia (Bogotá)** | pausado, claro, «usted» incluso con cercanos | no mezclar con el paisa |
| **Colombia (paisa)** | cantado, «pues» al final, voseo | |
| **Colombia (costa)** | rápido, aspira la «s», muy expresivo | |
| **Argentina / Uruguay** | voseo, «sh» en «ll» e «y», entonación italiana | |
| **Chile** | rápido, aspira la «s», «po», «cachai», termina frases subiendo | que no se vuelva incomprensible para otros países |
| **Perú (Lima)** | claro y pausado, «pe», «causa» | |
| **Venezuela** | rápido, alegre, «chamo», «vale» | |
| **Caribe (Cuba, Puerto Rico, Rep. Dominicana)** | aspira o pierde la «s», «r» como «l» en algunos casos | no exagerar |
| **Centroamérica** | voseo en varios países, ritmo suave | elegir un país, no mezclar |

Para audiencias de varios países, un **español neutro con un toque local** suele funcionar mejor que un acento cerrado. Las palabras locales pueden ir en el guion aunque el acento sea suave.

## 4. Cómo pedirle la voz a un generador

- Los modelos de video con audio y las voces sintéticas aceptan instrucciones como `speaks in Spanish with a soft Chilean accent, warm mid-range female voice, fast pace`. El diálogo va siempre entre comillas y en español, palabra por palabra como está en el guion.
- Muchos modelos tienden al acento de España o al español «de doblaje». Pide el país explícitamente y revisa en la primera prueba.
- Si se usa una muestra de voz como referencia: que sea propia, de un actor que firmó su autorización, o una voz sintética con licencia. **Nunca** la voz clonada de una persona real sin permiso.
- De la muestra se toma el timbre, no la emoción ni el eco de la sala. Anótalo: «tomar: timbre y edad; no tomar: tristeza de la grabación, ruido de fondo».
- Si nadie ha escuchado la muestra, se dice: «sin escuchar todavía». No se describe una voz por el nombre del archivo.

## 5. Voz en off y fuera de cuadro

- **Voz en off (pensamiento o narración):** el personaje en cuadro no mueve los labios. Si su cara está de frente, se dice explícitamente en el plano («labios cerrados»), o se filma de perfil o de espaldas.
- **Fuera de cuadro (alguien habla desde otra pieza):** la voz suena con distancia y dirección. El plano dice de dónde viene: «voz de Doña Mercedes desde la cocina, a cuadro izquierdo».
- **Música:** no va en cada plano. Se pone en edición. Solo se escribe si suena dentro de la escena (una radio, alguien cantando).
