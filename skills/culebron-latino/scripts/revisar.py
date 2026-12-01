#!/usr/bin/env python3
"""Verificaciones cruzadas deterministas de una serie Culebrón Latino.

Uso:
  python3 revisar.py <raiz-serie> [--capitulo EP01] [--json]

Revisa que guion, storyboard, prompts y diseño visual cuadren entre sí.
Código de salida: 0 sin errores, 1 con errores, 2 si la raíz no existe.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import culebron_lib as cl  # noqa: E402

ERROR, AVISO = "error", "aviso"


class Revision:
    def __init__(self, raiz: str):
        self.raiz = raiz
        self.hallazgos = []

    def add(self, nivel, archivo, linea, codigo, mensaje):
        self.hallazgos.append({"nivel": nivel, "archivo": os.path.relpath(archivo, self.raiz) if archivo else None,
                               "linea": linea, "codigo": codigo, "mensaje": mensaje})

    def advertencias(self, archivo, lista):
        for a in lista:
            self.add(AVISO, archivo, a["linea"], "formato", a["mensaje"])


def _espacios(texto: str) -> str:
    return re.sub(r"\s+", " ", texto or "").strip()


def _sin_ficha(nombre, personajes) -> str:
    """Motivo por el que un nombre no se resuelve a una ficha ('' si se resuelve)."""
    c = cl.candidatos_personaje(nombre, personajes)
    if len(c) == 1:
        return ""
    if c:
        return "«%s» es ambiguo: puede ser %s. Usa el nombre completo o agrega un Alias en la ficha." % (
            nombre, " o ".join(c))
    return "«%s» no tiene ficha en diseno-visual.md." % nombre


def revisar(raiz: str, capitulo: str = None) -> list:
    raiz = os.path.abspath(raiz)
    rv = Revision(raiz)
    serie = cl.cargar_serie(raiz)
    if not serie["existe"]:
        rv.add(AVISO, None, None, "serie", "No hay serie.md: se usan valores por defecto (objetivo %s s)."
               % cl.formato_num(serie["duracion_objetivo"]))
    else:
        rv.advertencias(serie["ruta"], serie["advertencias"])
    minimo, maximo, _ = cl.rango_objetivo(serie)

    ruta_dv = os.path.join(raiz, "diseno-visual.md")
    dv = cl.leer_diseno_visual(ruta_dv) if os.path.isfile(ruta_dv) else None
    if dv is not None:
        rv.advertencias(ruta_dv, dv["advertencias"])

    caps = cl.listar_capitulos(raiz)
    if capitulo:
        buscado = capitulo.upper()
        caps = [c for c in caps if c.upper() == buscado]
        if not caps:
            rv.add(ERROR, None, None, "capitulo", "No existe capitulos/%s." % capitulo)
            return rv.hallazgos
    if not caps:
        rv.add(AVISO, None, None, "capitulo", "La serie todavía no tiene capítulos en capitulos/EPxx/.")

    for cap in caps:
        _revisar_capitulo(rv, raiz, cap, dv, minimo, maximo)
    return rv.hallazgos


def _revisar_capitulo(rv: Revision, raiz, cap, dv, minimo, maximo):
    base = os.path.join(raiz, "capitulos", cap)
    num_cap = int(cl.RE_ID_CAPITULO.match(cap).group(1))
    r_guion, r_sb, r_pr = (os.path.join(base, n) for n in ("guion.md", "storyboard.md", "prompts.md"))
    guion = cl.leer_guion(r_guion) if os.path.isfile(r_guion) else None
    sb = cl.leer_storyboard(r_sb) if os.path.isfile(r_sb) else None
    pr = cl.leer_prompts(r_pr) if os.path.isfile(r_pr) else None

    # ---- guion
    escenas = {}
    if guion is not None:
        for a in guion["advertencias"]:
            if not a["mensaje"].startswith("Marca desconocida"):
                rv.add(AVISO, r_guion, a["linea"], "formato", a["mensaje"])
        if guion["id_capitulo"] and int(guion["id_capitulo"][2:]) != num_cap:
            rv.add(AVISO, r_guion, 1, "titulo", "El título dice %s pero la carpeta es %s." % (guion["id_capitulo"], cap))
        previo = 0
        for esc in guion["escenas"]:
            ident = esc["id"]
            m = cl.RE_ID_ESCENA.match(ident)
            if not m:
                rv.add(ERROR, r_guion, esc["linea"], "id-escena",
                       "ID de escena «%s» mal formado; se espera EP%02d-E01." % (esc["id_original"], num_cap))
            else:
                if int(m.group(1)) != num_cap:
                    rv.add(ERROR, r_guion, esc["linea"], "id-escena",
                           "La escena %s no corresponde al capítulo %s." % (ident, cap))
                n = int(m.group(2))
                if previo and n != previo + 1 and ident not in escenas:
                    rv.add(AVISO, r_guion, esc["linea"], "id-escena",
                           "Numeración de escenas salta de E%02d a E%02d." % (previo, n))
                previo = n
            if ident in escenas:
                rv.add(ERROR, r_guion, esc["linea"], "id-duplicado",
                       "Escena %s repetida (ya está en la línea %s)." % (ident, escenas[ident]["linea"]))
            else:
                escenas[ident] = esc
            for ln in esc["lineas"]:
                if ln.get("desconocida"):
                    rv.add(ERROR, r_guion, ln["linea"], "marca-desconocida",
                           "Marca desconocida «[%s]». Válidas: %s." % (ln["marca"], ", ".join(
                               "[%s]" % x for x in cl.MARCAS_CONOCIDAS)))
                if dv is not None and ln["tipo"] == "dialogo" and ln["personaje"]:
                    motivo = _sin_ficha(ln["personaje"], dv["personajes"])
                    if motivo:
                        rv.add(AVISO, r_guion, ln["linea"], "personaje-sin-ficha",
                               "%s habla, pero %s" % (ln["personaje"], motivo))
    elif sb is not None or pr is not None:
        rv.add(AVISO, r_guion, None, "falta-guion", "Hay storyboard o prompts pero no guion.md en %s." % cap)

    # ---- storyboard
    planos = {}
    if sb is not None:
        rv.advertencias(r_sb, sb["advertencias"])
        if dv is None:
            rv.add(AVISO, os.path.join(raiz, "diseno-visual.md"), None, "falta-diseno",
                   "No hay diseno-visual.md: no se pueden verificar personajes ni frases de continuidad.")
        con_planos = set()
        total = 0.0
        for p in sb["planos"]:
            m = cl.RE_ID_PLANO.match(p["id_original"])
            if not m:
                rv.add(ERROR, r_sb, p["linea"], "id-plano",
                       "ID de plano «%s» mal formado; se espera P%02d-01." % (p["id_original"], num_cap))
            elif int(m.group(1)) != num_cap:
                rv.add(ERROR, r_sb, p["linea"], "id-plano",
                       "El plano %s no corresponde al capítulo %s." % (p["id"], cap))
            if p["id"] in planos:
                rv.add(ERROR, r_sb, p["linea"], "id-duplicado",
                       "Plano %s repetido (ya está en la línea %s)." % (p["id"], planos[p["id"]]["linea"]))
                continue
            planos[p["id"]] = p
            lc = p["lineas_campos"]
            if p["escena"]:
                con_planos.add(p["escena"])
                if guion is not None and p["escena"] not in escenas:
                    rv.add(ERROR, r_sb, lc.get("escena", p["linea"]), "escena-inexistente",
                           "%s apunta a la escena %s, que no está en guion.md." % (p["id"], p["escena"]))
            if p["duracion"] is not None:
                total += p["duracion"]
                if p["duracion"] < cl.PLANO_MIN or p["duracion"] > cl.PLANO_MAX:
                    rv.add(AVISO, r_sb, lc.get("duracion", p["linea"]), "duracion-plano",
                           "%s dura %s s; lo normal es de %s a %s s." % (
                               p["id"], cl.formato_num(p["duracion"]), cl.formato_num(cl.PLANO_MIN),
                               cl.formato_num(cl.PLANO_MAX)))
            if dv is not None:
                linea_p = lc.get("en_cuadro", lc.get("personajes", lc.get("continuidad", p["linea"])))
                for nombre in p["personajes"] + [x["personaje"] for x in p["partes"]]:
                    motivo = _sin_ficha(nombre, dv["personajes"])
                    if motivo:
                        rv.add(ERROR, r_sb, linea_p, "personaje-sin-ficha", "%s: %s" % (p["id"], motivo))
        if guion is not None:
            for ident, esc in escenas.items():
                if ident not in con_planos:
                    rv.add(AVISO, r_sb, None, "escena-sin-planos",
                           "La escena %s del guion no tiene planos." % ident)
        if sb["planos"]:
            f = cl.formato_num
            if total > maximo:
                rv.add(AVISO, r_sb, None, "duracion-total",
                       "Los planos suman %s s; se pasa del máximo de %s s." % (f(total), f(maximo)))
            elif total < minimo:
                rv.add(AVISO, r_sb, None, "duracion-total",
                       "Los planos suman %s s; no llega al mínimo de %s s." % (f(total), f(minimo)))

    # ---- prompts
    if pr is not None:
        rv.advertencias(r_pr, pr["advertencias"])
        bloques = {}
        for b in pr["bloques"]:
            m = cl.RE_ID_PLANO.match(b["id_original"])
            if not m:
                rv.add(ERROR, r_pr, b["linea"], "id-plano",
                       "ID de bloque «%s» mal formado; se espera P%02d-01." % (b["id_original"], num_cap))
            elif int(m.group(1)) != num_cap:
                rv.add(ERROR, r_pr, b["linea"], "id-plano",
                       "El bloque %s no corresponde al capítulo %s." % (b["id"], cap))
            if b["id"] in bloques:
                rv.add(ERROR, r_pr, b["linea"], "id-duplicado",
                       "Bloque %s repetido (ya está en la línea %s)." % (b["id"], bloques[b["id"]]["linea"]))
                continue
            bloques[b["id"]] = b
            if not b["cuadro_inicial"] and not b["video"]:
                rv.add(ERROR, r_pr, b["linea"], "prompt-vacio", "%s no tiene prompt de imagen ni de video." % b["id"])
            if sb is not None and b["id"] not in planos:
                rv.add(ERROR, r_pr, b["linea"], "bloque-sin-plano",
                       "El bloque %s no existe en storyboard.md." % b["id"])
            if b["proveedor"] and b["proveedor"] not in cl.PROVEEDORES:
                rv.add(ERROR, r_pr, b["linea"], "proveedor",
                       "%s: proveedor «%s» desconocido; usa %s." % (
                           b["id"], b["proveedor_original"], ", ".join(cl.PROVEEDORES)))
            if b["modelo"] and not cl.RE_MODELO.match(b["modelo"]):
                rv.add(ERROR, r_pr, b["linea"], "modelo",
                       "%s: «Modelo: %s» no es un ID de modelo (letras, números, punto, guion). "
                       "Para elegir proveedor usa «Proveedor:»." % (b["id"], b["modelo"]))
        if sb is not None:
            for pid, p in planos.items():
                b = bloques.get(pid)
                if b is None:
                    rv.add(ERROR, r_sb, p["linea"], "plano-sin-prompt",
                           "El plano %s no tiene bloque en prompts.md." % pid)
                    continue
                if b["duracion"] is not None and p["duracion"] is not None and abs(b["duracion"] - p["duracion"]) > 0.05:
                    rv.add(AVISO, r_pr, b["linea"], "duracion-distinta",
                           "%s dura %s s en prompts y %s s en storyboard." % (
                               pid, cl.formato_num(b["duracion"]), cl.formato_num(p["duracion"])))
                if dv is None:
                    continue
                texto = _espacios(b["cuadro_inicial"] or b["video"] or "")
                donde = "cuadro inicial" if b["cuadro_inicial"] else "video"
                for nombre in p["personajes"]:
                    clave = cl.resolver_personaje(nombre, dv["personajes"])
                    if clave is None:
                        continue
                    frase = _espacios(dv["personajes"][clave]["frase_continuidad"])
                    if not frase:
                        continue
                    if frase not in texto:
                        rv.add(ERROR, r_pr, b["linea"], "frase-continuidad",
                               "%s: falta la frase de continuidad de %s, literal, en el %s." % (pid, clave, donde))
                # planos de solo manos (o de otra parte del cuerpo): sin frase de cara,
                # pero con la frase de manos de la ficha y la de cada vestuario citado
                con_cara = {cl.resolver_personaje(n, dv["personajes"]) for n in p["personajes"]}
                solo_partes = []
                for x in p["partes"]:
                    clave = cl.resolver_personaje(x["personaje"], dv["personajes"])
                    if clave and clave not in con_cara and clave not in solo_partes:
                        solo_partes.append(clave)
                for clave in solo_partes:
                    frase = _espacios(dv["personajes"][clave].get("frase_manos"))
                    if frase and frase not in texto:
                        rv.add(ERROR, r_pr, b["linea"], "frase-manos",
                               "%s: falta la frase de manos de %s, literal, en el %s." % (pid, clave, donde))
                if solo_partes:
                    for clave in cl.vestuarios_citados(p["continuidad"], dv["vestuarios"]):
                        frase = _espacios(dv["vestuarios"][clave]["frase_continuidad"])
                        if frase and frase not in texto:
                            rv.add(ERROR, r_pr, b["linea"], "frase-vestuario",
                                   "%s: falta la frase del vestuario «%s», literal, en el %s." % (pid, clave, donde))


def _texto(hallazgos, raiz) -> str:
    serie = cl.cargar_serie(raiz)
    salida = ["Revisión de %s" % (("«%s»" % serie["titulo"]) if serie.get("titulo") else raiz)]
    orden = sorted(hallazgos, key=lambda h: (h["nivel"] != ERROR, h["archivo"] or "", h["linea"] or 0))
    for h in orden:
        lugar = h["archivo"] or "(serie)"
        if h["linea"]:
            lugar += ":%s" % h["linea"]
        salida.append("%-6s %s  [%s] %s" % (h["nivel"].upper(), lugar, h["codigo"], h["mensaje"]))
    e = sum(1 for h in hallazgos if h["nivel"] == ERROR)
    a = len(hallazgos) - e
    if not hallazgos:
        salida.append("Sin hallazgos: todo cuadra.")
    else:
        salida.append("Resumen: %d %s, %d %s." % (e, "error" if e == 1 else "errores", a, "aviso" if a == 1 else "avisos"))
    return "\n".join(salida)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="revisar.py", description="Verificaciones cruzadas de una serie Culebrón Latino.")
    p.add_argument("raiz", help="carpeta de la serie (donde está serie.md)")
    p.add_argument("--capitulo", help="revisar solo este capítulo, por ejemplo EP01")
    p.add_argument("--json", action="store_true", help="salida en JSON")
    a = p.parse_args(argv)
    if not os.path.isdir(a.raiz):
        print("No existe la carpeta: %s" % a.raiz, file=sys.stderr)
        return 2
    hallazgos = revisar(a.raiz, a.capitulo)
    errores = sum(1 for h in hallazgos if h["nivel"] == ERROR)
    if a.json:
        print(json.dumps({"raiz": os.path.abspath(a.raiz), "errores": errores,
                          "avisos": len(hallazgos) - errores, "hallazgos": hallazgos},
                         ensure_ascii=False, indent=2))
    else:
        print(_texto(hallazgos, a.raiz))
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main())
