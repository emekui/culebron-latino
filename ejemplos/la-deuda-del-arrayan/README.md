# La deuda del arrayán · serie de ejemplo

Microdrama vertical original ambientado en Chiloé, hecho de punta a punta con Culebrón Latino, como lo usaría cualquier autor: desarrollo, guion, revisión del guion, storyboard, prompts y revisión final del capítulo 1.

> **Sin imágenes ni videos generados: solo hasta los prompts.**

## La premisa

De niño, Elías Cárcamo suelta a un zorro de un lazo en el arrayanal, y el zorro le habla: «Te debo, para siempre». Veinticinco años después, Elías es un carpintero de ribera a punto de perder su lancha, y un viejo que la lluvia no moja le devuelve el cuchillo que perdió ese día y le pide que cuide a su hija y se case con ella, si ella quiere. Aurora le dice que no delante de todo el pueblo, su novio lo humilla, y desde ahí cada capítulo es una revancha con calma y un favor del bosque que alguien paga caro.

El niño protagoniza solo el prólogo, un rescate, siempre protegido y sin violencia contra él. Todo romance y conflicto de pareja es entre adultos. El ser del bosque, el **Señor del Arrayanal**, es inventado para esta serie. La Pincoya y el Caleuche aparecen solo como folclore de fondo.

## Qué muestra el ejemplo

| Archivo | Etapa | Qué mirar |
|---|---|---|
| `serie.md` | puerta de entrada | Ficha con las claves que leen los scripts (`Duración del capítulo`, `Producción: seedance`, precio) y las reglas propias del proyecto. |
| `biblia.md` | culebron-desarrollo | El pacto en una frase con su letra chica, personajes de ocho datos, trato (tú, usted, voseo) y tabla de secretos. |
| `escaleta.md` | culebron-desarrollo | 10 capítulos con arranque, subidón y corte; tabla de siembras y cosechas; la cuenta de favores y su precio. |
| `diseno-visual.md` | culebron-storyboard | Fichas fijas con frase de continuidad en inglés; el niño, el zorro y el viejo como fichas separadas; `Frase de manos` para Elías y Fermín. |
| `capitulos/EP01/guion.md` | culebron-guion | Capítulo de unos 76 s: prólogo, humillación, el cuchillo que vuelve y el corte antes de la reacción. |
| `capitulos/EP01/storyboard.md` | culebron-storyboard | 36 planos, 87 s; los planos de manos van con `En cuadro: manos de Elías`; cierra con `## Resumen del capítulo`. |
| `capitulos/EP01/prompts.md` | culebron-prompts | Fichas de referencia y, por plano, cuadro inicial, video y `- Proveedor:`: los planos con cara van por Kling y los sin cara por Seedance. |
| `capitulos/EP01/revision-guion.md` | culebron-revision | Revisión del guion en dos rondas: la primera dio 29/40 y CORREGIR; tras corregir, 34/40 y APROBADO CON NOTAS. |
| `capitulos/EP01/revision.md` | culebron-revision | Revisión final de storyboard y prompts: continuidad, factibilidad, riesgos y costo; 25/30 y APROBADO CON NOTAS. |

## Tarjetas que se combinaron

- **Género principal:** `tarjetas/cachetada-y-revancha.md` (humillación pública → calma → revancha con pruebas). Sin tarjeta secundaria.
- **Ambiente:** `ambientes/chile-chiloe-isla.md` (palafitos, lanchas, carpintería de ribera, minga, el que vuelve del norte).
- **Mitología:** la mecánica de la deuda, `mitologia/la-deuda-sobrenatural.md` (pacto, precio de cada favor, escalera de revelación), + 1 tarjeta regional, `mitologia/chiloe-y-sur-de-chile.md` (el rumbo 2, «El Señor del Arrayanal», y el respeto por lo sagrado).
- **Mecánica:** `mecanica/la-mecanica-china.md` (subidón, cachetada, el público sabe más, corte antes de la reacción).

## Cómo abrirlo

Desde la raíz del repositorio:

```bash
# Panel local, solo lectura: avance, las dos revisiones, fichas, guion con planos y prompts lado a lado
python3 skills/culebron-latino/scripts/panel.py ejemplos/la-deuda-del-arrayan

# Cruce de guion, storyboard, prompts y diseño visual (termina con 0 errores)
python3 skills/culebron-latino/scripts/revisar.py ejemplos/la-deuda-del-arrayan --capitulo EP01

# Duración estimada del guion (76,4 s, dentro de 60 a 90 s)
python3 skills/culebron-latino/scripts/duracion.py ejemplos/la-deuda-del-arrayan/capitulos/EP01/guion.md --serie ejemplos/la-deuda-del-arrayan/serie.md
```

El panel imprime en la terminal un enlace con llave (127.0.0.1); Ctrl+C lo cierra.

## Costo estimado

Todavía no hay cuadros iniciales, pero el plan igual muestra la lista y el costo, avisa qué cuadros faltan y no escribe nada:

```bash
python3 skills/culebron-latino/scripts/produccion.py plan ejemplos/la-deuda-del-arrayan --capitulo EP01 --sin-guardar
```

- **Seedance** (planos sin cara: zorro, manos, objetos): 12 videos, 36 s cobrados (mínimo 3 s por video) × US$ 0,15 = **US$ 5,40**.
- **Kling por API** (planos con cara): 24 videos de 5 s, 120 s cobrados × US$ 0,10 = **US$ 12,00**.
- **Total: US$ 17,40** por una pasada, sin contar las fichas ni los cuadros iniciales (imágenes), ni los reintentos. Es una estimación; el precio real lo fija el proveedor ese día.
- **Segundos cobrados vs. útiles:** 156 s cobrados por 87 s útiles, porque 27 planos duran menos del mínimo. Las reglas de ahorro (tomas más largas, borradores en 480p, planos de ambiente reutilizados) bajan esa diferencia.
- Mientras falten los cuadros en `produccion/EP01/cuadros/`, `ejecutar` no genera nada.
