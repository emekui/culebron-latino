# Generar con el conector MCP de Kling

Cuando `serie.md` dice `Producción: kling-mcp`, los videos no los genera un script: los genera Claude con las herramientas del conector MCP de Kling, a partir del mismo `capitulos/EP01/prompts.md`. Las reglas son las mismas que con `produccion.py`: **nada se genera sin lista, costo y confirmación**, y todo queda en `produccion/registro.jsonl`.

## Antes de empezar

1. `who_am_i` para confirmar la conexión y ver cómo se llenan `model`, `arguments` e `inputs`. No se inventan nombres de modelo ni valores.
2. `query_membership_and_credits` para saber cuántos créditos quedan.
3. `python3 culebron-latino/scripts/revisar.py <serie> --capitulo EP01` sin errores.

## 1. Lista y costo (nada se envía todavía)

Corre `python3 culebron-latino/scripts/produccion.py plan <serie> --capitulo EP01 --proveedor kling-mcp [--planos …]`. Arma la misma cola que con los otros proveedores (modo, cuadro inicial, prompt de video, duración cobrada de 5 o 10 s) y guarda `produccion/plan-<hash>.json`. Muéstrale al autor:

- cada plano con su modo, duración y costo estimado;
- el total estimado, aclarando que es una **estimación** (el conector cobra en créditos de Kling; el precio en dólares es el de `serie.md` o `produccion/precios.json`);
- los créditos que quedan en la cuenta;
- la frase exacta: `CONFIRMO <hash>`.

Espera esa frase. Un «ok» suelto, una corrección o una pregunta **no** son confirmación.

## 2. Generar

Por cada trabajo del plan, en orden:

- **Imagen a video:** sube el cuadro inicial (`produccion/EP01/cuadros/P01-03.png`) con `file_upload` y llama `image_to_video` con esa imagen como primer cuadro y el texto de `### Video` como prompt.
- **Texto a video:** `text_to_video` con `### Cuadro inicial` + `### Video` juntos.
- Duración: la cobrada del plan (5 o 10 s); se recorta en el montaje. Proporción 9:16. Sin audio del modelo si el plan no lo pide.
- Copia el prompt **tal cual** está en `prompts.md`. No lo reescribas ni cambies el modelo o la duración sin preguntar.
- Sigue el avance con `query_tasks` y avisa en la conversación cada ~30 s («P01-03 sigue en proceso»).
- Descarga el video terminado a `produccion/EP01/P01-03-<n>.mp4` (el siguiente número libre). Nunca fuera de `produccion/`.

Si un trabajo se cae, se cuelga o vuelve con un error poco claro: **no lo reenvíes solo**. Avisa, reconsulta su estado con `query_tasks` (eso no cobra) y pregunta si se reintenta o se cambia algo. Si el error es de créditos o saldo, se detiene toda la cola.

## 3. Registrar

Cada trabajo, salga bien o mal, se anota con:

```bash
python3 culebron-latino/scripts/produccion.py registrar <serie> --capitulo EP01 --plano P01-03 --proveedor kling-mcp \
  --modelo <modelo> --estado ok|rechazado|error --id <id-de-tarea> \
  --archivo produccion/EP01/P01-03-1.mp4 --costo <usd-estimado> --motivo "<si falló>" --plan <hash>
```

Queda una línea en `produccion/registro.jsonl` con el mismo formato que usa `produccion.py` (`id`, `capitulo`, `plano`, `proveedor`, `modelo`, `estado`, `motivo`, `costo_usd`, `tokens`, `archivo`, `fecha`). Al final, `python3 culebron-latino/scripts/produccion.py estado <serie>` muestra el resumen.

## Cuándo conviene

- Planos que **Seedance rechazó por cara realista** (`rechazado` con motivo «parece una cara real»): se rehacen con Kling.
- Cuando no hay llaves de API pero sí una cuenta de Kling conectada.
