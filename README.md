# Culebrón Latino 🎬

[![skills.sh](https://skills.sh/b/emekui/culebron-latino)](https://skills.sh/emekui/culebron-latino)

**Skills para Claude Code que enseñan a crear microdramas latinos**: series verticales de capítulos de 60 a 90 segundos, con el ritmo de los short-dramas chinos y el alma de la telenovela venezolana y mexicana.

De la idea al guion, del guion al storyboard y del storyboard a los prompts de imagen y video, listos para generarse con IA.

> Basado en [Drama Skills](https://github.com/zenstory-ai/drama-skills) de zenstory-ai (licencia MIT). Tomamos su método de oficio, que nació en la producción de cientos de short-dramas chinos, y lo reescribimos en español para la cultura latina. Ver [NOTICE.md](NOTICE.md).

## Qué trae

| Skill | Para qué sirve | Entregable |
|---|---|---|
| [`culebron-latino`](skills/culebron-latino/SKILL.md) | Puerta de entrada: arma el plan y te lleva por las etapas | — |
| [`culebron-desarrollo`](skills/culebron-desarrollo/SKILL.md) | De la idea a la biblia de la serie y la escaleta de capítulos | `biblia.md`, `escaleta.md` |
| [`culebron-guion`](skills/culebron-guion/SKILL.md) | Escribe y pule el guion de cada capítulo | `capitulos/EP01/guion.md` |
| [`culebron-storyboard`](skills/culebron-storyboard/SKILL.md) | Diseño visual fijo de personajes y lugares, y lista de planos | `diseno-visual.md`, `capitulos/EP01/storyboard.md` |
| [`culebron-prompts`](skills/culebron-prompts/SKILL.md) | Prompts de imagen y video, sin amarrarse a un proveedor | `capitulos/EP01/prompts.md` |
| [`culebron-revision`](skills/culebron-revision/SKILL.md) | Revisión independiente del guion y, antes de gastar, del storyboard y los prompts | `capitulos/EP01/revision-guion.md`, `capitulos/EP01/revision.md` |

**La mecánica china, con alma latina.** El skill destila qué hace adictivo un short-drama chino (el subidón, «la cachetada», el giro, el humilde que resulta poderoso, el cierre que corta antes de la reacción) y lo lleva a **ambientes reales de cada país**: el fundo del sur de Chile con su patrón y su peón, el norte minero con turnos de 14×14, la finca del eje cafetero, el hato llanero, la hacienda mexicana, Caracas del este y del oeste, y otros más.

**Tarjetas de género**: la humilde y el rico, la villana, el secreto de origen, la que vuelve transformada, el amor imposible por clase, la venganza telenovelera, el gran reencuentro, y las adaptadas del drama chino (cachetada y revancha, de abajo hacia arriba, identidad oculta, el millonario y el contrato, segunda oportunidad, familia en guerra, comedia de pega y vida de barrio).

## Instalar

**Como plugin de Claude Code** (recomendado, se actualiza con un comando):

```
/plugin install culebron-latino --marketplace emekui/culebron-latino
```

**Con skills.sh:**

```bash
npx skills add emekui/culebron-latino
```

**A mano:**

```bash
git clone https://github.com/emekui/culebron-latino.git
mkdir -p ~/.claude/skills
cp -r culebron-latino/skills/* ~/.claude/skills/
```

Reinicia Claude Code y pídele, por ejemplo: *«Armemos un culebrón de 10 capítulos sobre una garzona humillada que vuelve como dueña del restaurante.»*

## Herramientas (versión 0.3)

Scripts en `skills/culebron-latino/scripts/`, en Python 3.9+ y solo con la biblioteca estándar, así que no hay que instalar nada:

| Script | Qué hace |
|---|---|
| `panel.py` | **Panel web local** para la persona que dirige la serie: avance por capítulo, fichas de personajes con su foto, guion y planos con sus prompts, y lo gastado por proveedor. Incluye el **taller de la historia**: la temporada completa en tarjetas, los hilos (siembras y cosechas), las cachetadas de cada capítulo y las tarjetas de género y ambiente que usa la serie. Solo corre en tu computador (127.0.0.1), con clave en la URL, y solo muestra: no modifica nada. |
| `revisar.py` | Revisa que todo calce entre documentos antes de gastar: personajes sin ficha, planos sin prompt, IDs repetidos y frases de continuidad que faltan. |
| `duracion.py` | Estima cuántos segundos dura un capítulo y avisa si se pasa del objetivo o se queda corto. |
| `produccion.py` | Genera los videos con **Seedance** (BytePlus internacional) o **Kling por API**, eligiendo el proveedor plano por plano (`- Proveedor:` en `prompts.md`). Primero muestra la lista de trabajos por proveedor, el costo estimado y los segundos cobrados contra los útiles, aunque falten los cuadros iniciales (`--sin-guardar` no escribe nada), y solo genera después de que escribes `CONFIRMO <código>`. Lleva un registro de todo lo generado y rechazado. |

**Kling por MCP:** si usas el conector de Kling en Claude, en `serie.md` pon `Producción: kling-mcp` (o `- Proveedor: kling-mcp` en los planos que quieras) y Claude genera con el conector siguiendo el mismo flujo de confirmación y registro. Ver `skills/culebron-prompts/referencias/kling-mcp.md`.

**Llaves:** solo por variables de entorno (`BYTEPLUS_ARK_API_KEY`; `KLING_ACCESS_KEY` y `KLING_SECRET_KEY`). Nunca se imprimen ni se guardan en archivos. El script solo se conecta a los dominios oficiales de cada proveedor.

> La conexión con la **API de Kling** es experimental: Kling cambió su forma de autenticar y todavía no se prueba con llaves reales. Si recibes un error 401, abre un issue. La conexión con Seedance está probada con la API real (1-dic-2026).

## Gastar menos en video

Los proveedores cobran un mínimo por video (Seedance 3 s, Kling 5 s), así que muchos planos cortos salen caros. Las reglas de ahorro, en `culebron-storyboard/referencias/planos.md` y `culebron-prompts/referencias/modelos.md`:

1. **Menos planos y más largos**: tomas de 4 a 6 s con el movimiento de cámara dentro, en vez de muchos planos de 2 s.
2. **Borradores en 480p**: solo lo aprobado pasa a 720p.
3. **Reutilizar los planos de ambiente** entre capítulos.
4. **Fotos con movimiento** (zoom o paneo en la edición) para paisaje, objetos y transiciones.

`produccion.py plan` muestra «segundos cobrados vs. segundos útiles» para ver lo que se pierde por los mínimos.

## Ejemplo

En [`ejemplos/la-deuda-del-arrayan/`](ejemplos/la-deuda-del-arrayan/) hay una serie original hecha de punta a punta con el skill: un microdrama ambientado en Chiloé, con biblia, escaleta, diseño visual y el capítulo 1 completo (guion, revisión del guion, storyboard de 36 planos, prompts con proveedor por plano y revisión final). Sirve para ver cada formato y para probar los scripts:

```bash
python3 skills/culebron-latino/scripts/revisar.py ejemplos/la-deuda-del-arrayan --capitulo EP01
python3 skills/culebron-latino/scripts/panel.py ejemplos/la-deuda-del-arrayan
python3 skills/culebron-latino/scripts/produccion.py plan ejemplos/la-deuda-del-arrayan --capitulo EP01 --sin-guardar
```

## Reglas que el skill respeta siempre

- Ningún personaje ni rostro puede parecerse a una persona real.
- Un menor puede protagonizar un prólogo de infancia (rescate, juego, aventura), siempre protegido, sin violencia gráfica contra él y nunca en romance ni con contenido sexual. Todo romance y conflicto de pareja es entre adultos.
- No se copian personajes, títulos ni tramas de obras existentes: se usan los patrones universales del género.
- Sin subtítulos ni rótulos incrustados en el video: cada red pone los suyos, y los saltos de tiempo se cuentan con imagen.

## Colabora

Este repo es colaborativo. Lo que más buscamos:
- **Tarjetas de género nuevas**: el culebrón turco, la radionovela, el drama de barrio porteño…
- **Cómo se habla en tu país** para la guía de diálogo.
- **Notas de modelos** de video e imagen: qué funcionó y qué no.
- **Ejemplos reales** de capítulos hechos con el skill.

Lee [CONTRIBUTING.md](CONTRIBUTING.md) y abre un issue o una discusión. Seguimos el [código de conducta](CODE_OF_CONDUCT.md).

## Licencia

[MIT](LICENSE). Conserva el aviso de zenstory-ai/drama-skills, de donde nace este proyecto.
