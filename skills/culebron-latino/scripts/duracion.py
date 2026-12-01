#!/usr/bin/env python3
"""Estima la duración de un capítulo a partir de su guion.

Uso:
  python3 duracion.py capitulos/EP01/guion.md [--serie serie.md] [--objetivo 75] [--json]

Habla: palabras / velocidad de habla (serie.md, por defecto 2,5 palabras/s).
Acción: cada párrafo de acción suma «segundos por acción» (por defecto 2 s).
Marcas ([SONIDO], [TEXTO EN PANTALLA], [CONTINUIDAD], [TRANSICIÓN]) no suman tiempo.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import culebron_lib as cl  # noqa: E402


def buscar_serie(ruta_guion: str):
    """Busca serie.md subiendo desde la carpeta del guion (hasta 4 niveles)."""
    carpeta = os.path.dirname(os.path.abspath(ruta_guion))
    for _ in range(4):
        candidato = os.path.join(carpeta, "serie.md")
        if os.path.isfile(candidato):
            return candidato
        padre = os.path.dirname(carpeta)
        if padre == carpeta:
            break
        carpeta = padre
    return None


def calcular(ruta_guion: str, ruta_serie: str = None, objetivo=None) -> dict:
    guion = cl.leer_guion(ruta_guion)
    ruta_serie = ruta_serie or buscar_serie(ruta_guion)
    serie = cl.cargar_serie(ruta_serie) if ruta_serie else {}
    res = cl.estimar_duracion(guion, serie, objetivo)
    res["guion"] = ruta_guion
    res["titulo"] = guion["titulo"]
    res["serie"] = ruta_serie
    res["advertencias"] = guion["advertencias"]
    return res


def texto_legible(r: dict) -> str:
    f = cl.formato_num
    lineas = [r["titulo"] or r["guion"]]
    lineas.append("Duración estimada: %s s (objetivo %s s, rango %s–%s s)"
                  % (f(r["segundos"]), f(r["objetivo"]), f(r["minimo"]), f(r["maximo"])))
    lineas.append("  Habla:  %s s (%d palabras a %s palabras/s)"
                  % (f(r["segundos_habla"]), r["palabras"], f(r["velocidad_habla"])))
    lineas.append("  Acción: %s s (%d párrafos a %s s)"
                  % (f(r["segundos_accion"]), r["parrafos_accion"], f(r["segundos_por_accion"])))
    lineas.append("  Voz en off: %s %% de las palabras habladas (%d palabras)"
                  % (f(r["porcentaje_voz_en_off"]), r["palabras_voz_en_off"]))
    if r["marcas_sin_tiempo"]:
        lineas.append("  Marcas sin tiempo: " + ", ".join(
            "[%s] ×%d" % (m, n) for m, n in sorted(r["marcas_sin_tiempo"].items())))
    if r["por_escena"]:
        lineas.append("Por escena:")
        for e in r["por_escena"]:
            lineas.append("  %s  %s s" % (e["id"], f(e["segundos"])))
    if r["estado"] == "se_pasa":
        lineas.append("AVISO: se pasa por %s s del máximo. Corta diálogo o acción." % f(r["segundos"] - r["maximo"]))
    elif r["estado"] == "falta":
        lineas.append("AVISO: faltan %s s para el mínimo. Suma un golpe o una reacción." % f(r["minimo"] - r["segundos"]))
    else:
        lineas.append("OK: dentro del rango.")
    if r["serie"] is None:
        lineas.append("(Sin serie.md: valores por defecto.)")
    if r["advertencias"]:
        lineas.append("Advertencias de formato:")
        for a in r["advertencias"]:
            lineas.append("  línea %s: %s" % (a["linea"] if a["linea"] else "—", a["mensaje"]))
    lineas.append("Es una estimación: la duración real la fija el storyboard.")
    return "\n".join(lineas)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="duracion.py", description="Estima la duración de un capítulo desde su guion.")
    p.add_argument("guion", help="ruta a capitulos/EPxx/guion.md")
    p.add_argument("--serie", help="ruta a serie.md (por defecto se busca hacia arriba)")
    p.add_argument("--objetivo", type=float, help="duración objetivo en segundos (manda sobre serie.md)")
    p.add_argument("--json", action="store_true", help="salida en JSON")
    a = p.parse_args(argv)
    if not os.path.isfile(a.guion):
        print("No existe el guion: %s" % a.guion, file=sys.stderr)
        return 2
    if a.objetivo is not None and a.objetivo <= 0:
        print("--objetivo debe ser mayor que 0.", file=sys.stderr)
        return 2
    r = calcular(a.guion, a.serie, a.objetivo)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(texto_legible(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
