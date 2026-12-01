#!/usr/bin/env python3
"""Panel web local (solo lectura) para seguir una serie Culebrón Latino.

Uso:
  python3 panel.py <carpeta-serie> [--puerto 8765] [--no-abrir]

Escucha solo en 127.0.0.1 y pide un token aleatorio que va en la URL.
No escribe nada en la carpeta de la serie, no se conecta a internet y
usa solo la biblioteca estándar de Python 3.9+.
"""
from __future__ import annotations

import argparse
import hmac
import html
import json
import mimetypes
import os
import re
import secrets
import sys
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote, urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import culebron_lib as cl  # noqa: E402
import revisar as rv  # noqa: E402
import taller  # noqa: E402

EXT_IMAGEN = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
EXT_VIDEO = {".mp4", ".webm", ".mov"}
EXT_PERMITIDAS = EXT_IMAGEN | EXT_VIDEO
CARPETAS_REFERENCIA = ("referencias", "imagenes", "imágenes", "fichas", "diseno-visual", "diseño-visual",
                       "produccion/fichas")
ESTADOS_LISTOS = {"listo", "aprobado", "generado", "ok", "completado", "terminado", "hecho", "exito", "exitoso"}
MAX_TAMANO = 200 * 1024 * 1024


def e(x) -> str:
    """Escapa cualquier valor para HTML."""
    return html.escape("" if x is None else str(x), quote=True)


def _slug(texto: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", cl.normalizar(texto)).strip("-")


# ---------------------------------------------------------------- rutas seguras

def ruta_segura(raiz: str, relativa: str):
    """Ruta real de un archivo dentro de la serie, o None si escapa de ella."""
    relativa = unquote(relativa or "").replace("\\", "/")
    if not relativa or relativa.startswith("/") or "\x00" in relativa:
        return None
    if any(p in ("..", "") for p in relativa.split("/")):
        return None
    base = os.path.realpath(raiz)
    real = os.path.realpath(os.path.join(base, relativa))
    if not real.startswith(base + os.sep) or not os.path.isfile(real):
        return None
    return real


# ---------------------------------------------------------------- registro de producción

def _cap_registro(valor):
    if valor is None:
        return None
    s = str(valor).strip()
    m = cl.RE_ID_CAPITULO.match(s)
    if m:
        return "EP%02d" % int(m.group(1))
    if re.fullmatch(r"\d+", s):
        return "EP%02d" % int(s)
    return s or None


def leer_registro(raiz: str) -> dict:
    """Lee produccion/registro.jsonl tolerando líneas rotas."""
    ruta = os.path.join(raiz, "produccion", "registro.jsonl")
    res = {"existe": os.path.isfile(ruta), "trabajos": [], "lineas_malas": 0}
    if not res["existe"]:
        return res
    try:
        with open(ruta, "rb") as f:
            texto = f.read().decode("utf-8", errors="replace")
    except OSError:
        res["lineas_malas"] += 1
        return res
    for linea in texto.splitlines():
        if not linea.strip():
            continue
        try:
            d = json.loads(linea)
        except ValueError:
            res["lineas_malas"] += 1
            continue
        if not isinstance(d, dict):
            res["lineas_malas"] += 1
            continue
        try:
            costo = float(str(d.get("costo_usd") or 0).replace(",", "."))
        except ValueError:
            costo = 0.0
        res["trabajos"].append({
            "id": d.get("id"), "capitulo": _cap_registro(d.get("capitulo")), "plano": d.get("plano"),
            "proveedor": d.get("proveedor") or "(sin proveedor)", "modelo": d.get("modelo"),
            "estado": d.get("estado") or "", "costo": costo, "archivo": d.get("archivo"),
            "fecha": d.get("fecha")})
    return res


def _listo(trabajo) -> bool:
    return cl.normalizar(trabajo["estado"]) in ESTADOS_LISTOS


def _rechazado(trabajo) -> bool:
    return cl.normalizar(trabajo["estado"]).startswith("rechaz")


def planos_generados(registro: dict, cap: str) -> set:
    return {str(t["plano"]) for t in registro["trabajos"] if t["capitulo"] == cap and t["plano"] and _listo(t)}


# ---------------------------------------------------------------- imágenes de referencia

def imagenes_de_ficha(raiz: str, nombre: str, ficha: dict) -> list:
    """Rutas relativas (dentro de la serie) de imágenes que corresponden a una ficha."""
    encontradas = []

    def agregar(rel):
        rel = rel.replace("\\", "/")
        if rel.startswith("./"):
            rel = rel[2:]
        if os.path.splitext(rel)[1].lower() in EXT_IMAGEN and ruta_segura(raiz, rel) and rel not in encontradas:
            encontradas.append(rel)

    for clave, valor in (ficha.get("campos") or {}).items():
        if clave.startswith(("imagen", "referencia", "foto", "hoja")):
            for trozo in re.split(r"[,;]", valor or ""):
                trozo = trozo.strip().strip("`«»\"' ")
                m = re.search(r"\(([^)]+)\)", trozo)  # enlace markdown ![](ruta)
                agregar(m.group(1) if m else trozo)
    slug = _slug(nombre)
    if slug:
        base = os.path.realpath(raiz)
        for carpeta in CARPETAS_REFERENCIA:
            dir_ = os.path.join(base, carpeta)
            if not os.path.isdir(dir_):
                continue
            for actual, dirs, archivos in os.walk(dir_):
                dirs[:] = [d for d in dirs if not os.path.islink(os.path.join(actual, d))]
                for a in sorted(archivos):
                    if slug in _slug(os.path.splitext(a)[0]):
                        agregar(os.path.relpath(os.path.join(actual, a), base))
    return encontradas


# ---------------------------------------------------------------- HTML

CSS = """
:root{--fondo:#faf8f5;--tarjeta:#fff;--texto:#1f1d1a;--suave:#6b655d;--linea:#e4dfd7;--acento:#b4372b;
--ok:#1f7a3f;--no:#a33;--aviso:#9a6400;--codigo:#f3efe8;--calido:#f6ebdd}
@media (prefers-color-scheme:dark){:root{--fondo:#171513;--tarjeta:#221f1c;--texto:#eee9e2;--suave:#a39b90;
--linea:#38332d;--acento:#ef7a6b;--ok:#5fc983;--no:#f07c7c;--aviso:#e6b450;--codigo:#2b2723;--calido:#2e2620}}
*{box-sizing:border-box}
body{margin:0;background:var(--fondo);color:var(--texto);
font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{border-bottom:1px solid var(--linea);background:var(--tarjeta)}
.cont{max-width:1100px;margin:0 auto;padding:16px}
header .cont{display:flex;flex-wrap:wrap;gap:8px 20px;align-items:baseline}
header strong{font-size:18px}
nav a{margin-right:14px}
a{color:var(--acento)}
h1{font-size:26px;margin:8px 0 4px}h2{font-size:20px;margin:28px 0 8px}h3{font-size:17px;margin:16px 0 6px}
.sub{color:var(--suave);margin:0 0 12px}
.tarjeta{background:var(--tarjeta);border:1px solid var(--linea);border-radius:10px;padding:14px 16px;margin:10px 0}
.tabla{overflow-x:auto}
table{border-collapse:collapse;width:100%;background:var(--tarjeta)}
th,td{border-bottom:1px solid var(--linea);padding:8px 10px;text-align:left;vertical-align:top}
th{font-size:14px;color:var(--suave);font-weight:600}
td.c{text-align:center}
.si{color:var(--ok);font-weight:700}.no{color:var(--no);font-weight:700}
.bien{color:var(--ok)}.mal{color:var(--no)}.ojo{color:var(--aviso)}
.grilla{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px}
.frase{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:14px;background:var(--codigo);
padding:8px 10px;border-radius:6px;white-space:pre-wrap;word-break:break-word}
.imgs{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}
.imgs img{max-width:140px;max-height:200px;border-radius:6px;border:1px solid var(--linea)}
.escena h3{margin-top:22px}
.linea{margin:6px 0}.dialogo{padding-left:16px}.quien{font-weight:700;letter-spacing:.02em}
.marca{color:var(--suave);font-style:italic}
.plano{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media (max-width:720px){.plano{grid-template-columns:1fr}h1{font-size:22px}}
dl{margin:0}dt{font-size:13px;color:var(--suave);margin-top:6px}dd{margin:0}
.hallazgo{margin:6px 0}
.etiqueta{display:inline-block;font-size:12px;border-radius:999px;padding:1px 8px;margin-right:6px;border:1px solid}
""" + taller.CSS


def pagina(titulo_serie: str, titulo: str, cuerpo: str, token: str) -> bytes:
    t = quote(token)
    nav = ('<a href="/?t=%s">Portada</a><a href="/temporada?t=%s">Temporada</a><a href="/hilos?t=%s">Hilos</a>'
           '<a href="/cachetadas?t=%s">Cachetadas</a><a href="/tarjetas?t=%s">Tarjetas</a>'
           '<a href="/fichas?t=%s">Personajes y lugares</a><a href="/costos?t=%s">Costos</a>') % ((t,) * 7)
    doc = ('<!doctype html><html lang="es"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width,initial-scale=1">'
           '<meta name="color-scheme" content="light dark"><title>%s · %s</title><style>%s</style></head>'
           '<body><header><div class="cont"><strong>%s</strong><nav>%s</nav></div></header>'
           '<main class="cont">%s</main></body></html>') % (
        e(titulo), e(titulo_serie), CSS, e(titulo_serie), nav, cuerpo)
    return doc.encode("utf-8")


def _marca(valor) -> str:
    return '<span class="si" title="listo">✓</span>' if valor else '<span class="no" title="falta">✗</span>'


def _siguiente(cap: dict, generados: int, problemas: int) -> str:
    a = cap["archivos"]
    if not a["guion"]:
        return "Escribir el guion"
    if not a["storyboard"]:
        if not a.get("revision_guion"):
            return "Revisar el guion"
        return "Armar el storyboard (la lista de planos)"
    if not a["prompts"]:
        return "Escribir los textos para la IA (prompts)"
    if not a["revision"]:
        return "Hacer la revisión final (storyboard y prompts)"
    if problemas:
        return "Corregir %d %s antes de generar" % (problemas, "problema" if problemas == 1 else "problemas")
    if cap["planos"] and generados >= cap["planos"]:
        return "Listo: todos los planos generados"
    return "Generar imágenes y videos"


def _revision_celda(rev) -> str:
    if not rev:
        return _marca(False)
    texto = " · ".join(x for x in (rev.get("puntaje"), rev.get("veredicto")) if x)
    return '%s <span class="sub">%s</span>' % (_marca(True), e(texto)) if texto else _marca(True)


def _duracion(cap: dict, obj: dict) -> str:
    est = cap["duracion_estimada"]
    if est is None:
        return '<span class="sub">sin guion</span>'
    estado = {"dentro": ("bien", "bien"), "se_pasa": ("mal", "se pasa"), "falta": ("ojo", "le falta")}.get(
        cap["estado_duracion"], ("", ""))
    return '%s s <span class="%s">(%s)</span>' % (e(cl.formato_num(est)), estado[0], e(estado[1]))


def _ruta_cap(raiz, cap, nombre):
    return os.path.join(raiz, "capitulos", cap, nombre)


class Panel:
    """Arma cada vista a partir de la carpeta de la serie (lee en cada pedido: siempre al día)."""

    def __init__(self, raiz: str, token: str):
        self.raiz = os.path.realpath(raiz)
        self.token = token

    def _t(self) -> str:
        return quote(self.token)

    def titulo(self, serie=None) -> str:
        serie = serie or cl.cargar_serie(self.raiz)
        return serie.get("titulo") or os.path.basename(self.raiz)

    # ---- portada
    def portada(self) -> bytes:
        serie = cl.cargar_serie(self.raiz)
        est = cl.estado_serie(self.raiz)
        reg = leer_registro(self.raiz)
        obj = est["objetivo"]
        datos = []
        for clave, nombre in (("formato", "Formato"), ("pais", "País"), ("tono", "Tono"),
                              ("modelo_video", "Modelo de video")):
            if isinstance(serie.get(clave), str):
                datos.append("<dt>%s</dt><dd>%s</dd>" % (nombre, e(serie[clave])))
        datos.append("<dt>Duración buscada por capítulo</dt><dd>%s a %s s</dd>" % (
            e(cl.formato_num(obj["minimo"])), e(cl.formato_num(obj["maximo"]))))
        filas = []
        for cap in est["capitulos"]:
            gen = len(planos_generados(reg, cap["id"]))
            problemas = 0
            if all(cap["archivos"][k] for k in ("guion", "storyboard", "prompts")):
                problemas = sum(1 for h in rv.revisar(self.raiz, cap["id"]) if h["nivel"] == rv.ERROR)
            if cap["planos"] and gen >= cap["planos"]:
                generado = _marca(True)
            elif gen:
                generado = "%d de %d" % (gen, cap["planos"])
            else:
                generado = _marca(False)
            nombre = cap["titulo"] or cap["id"]
            filas.append(
                '<tr><td><a href="/capitulo/%s?t=%s">%s</a></td><td class="c">%s</td><td class="c">%s</td>'
                '<td class="c">%s</td><td class="c">%s</td><td class="c">%s</td><td class="c">%s</td>'
                '<td>%s</td><td>%s</td></tr>' % (
                    quote(cap["id"]), self._t(), e(nombre), _marca(cap["archivos"]["guion"]),
                    _revision_celda(cap.get("revision_guion")), _marca(cap["archivos"]["storyboard"]),
                    _marca(cap["archivos"]["prompts"]), _revision_celda(cap.get("revision")), generado,
                    _duracion(cap, obj), e(_siguiente(cap, gen, problemas))))
        if filas:
            tabla = ('<div class="tabla"><table><thead><tr><th>Capítulo</th><th>Guion</th>'
                     '<th>Revisión del guion</th><th>Storyboard</th><th>Prompts</th><th>Revisión final</th>'
                     '<th>Generado</th><th>Duración estimada</th><th>Siguiente paso</th></tr></thead>'
                     '<tbody>%s</tbody></table></div>') % "".join(filas)
        else:
            tabla = '<p class="tarjeta">Todavía no hay capítulos. Se guardan en <code>capitulos/EP01/</code>.</p>'
        base = "".join("<li>%s %s</li>" % (_marca(est["archivos"][k]), e(n)) for k, n in (
            ("serie", "Ficha de la serie"), ("biblia", "Biblia"), ("escaleta", "Escaleta"),
            ("diseno_visual", "Diseño visual (personajes y lugares)")))
        taller_html = taller.bloque_portada(self.raiz, ruta_segura, self._t(), self.token)
        cuerpo = ('<h1>%s</h1>%s<div class="tarjeta"><dl>%s</dl></div>'
                  '<h2>Avance por capítulo</h2>%s<h2>Documentos de la serie</h2>'
                  '<ul class="tarjeta" style="list-style:none">%s</ul>') % (
            e(self.titulo(serie)), taller_html, "".join(datos), tabla, base)
        return pagina(self.titulo(serie), "Portada", cuerpo, self.token)

    # ---- taller de la historia (taller.py)
    def temporada(self) -> bytes:
        return pagina(self.titulo(), "Temporada", taller.vista_temporada(self.raiz, ruta_segura, self._t()),
                      self.token)

    def hilos(self) -> bytes:
        return pagina(self.titulo(), "Hilos", taller.vista_hilos(self.raiz, ruta_segura, self._t()), self.token)

    def cachetadas(self) -> bytes:
        return pagina(self.titulo(), "Cachetadas", taller.vista_cachetadas(self.raiz, ruta_segura, self._t()),
                      self.token)

    def tarjetas(self, consulta: dict) -> bytes:
        datos = {k: (v[0] if v else "") for k, v in consulta.items() if k in ("pais", "tipo", "serie", "ver")}
        datos["t_raw"] = self.token
        return pagina(self.titulo(), "Tarjetas", taller.vista_tarjetas(self.raiz, ruta_segura, self._t(), datos),
                      self.token)

    # ---- personajes y lugares
    def fichas(self) -> bytes:
        ruta = os.path.join(self.raiz, "diseno-visual.md")
        if not os.path.isfile(ruta):
            cuerpo = '<h1>Personajes y lugares</h1><p class="tarjeta">Todavía no hay <code>diseno-visual.md</code>.</p>'
            return pagina(self.titulo(), "Personajes y lugares", cuerpo, self.token)
        dv = cl.leer_diseno_visual(ruta)
        partes = ['<h1>Personajes y lugares</h1><p class="sub">La «frase de continuidad» va copiada tal cual '
                  'en cada prompt para que la IA dibuje siempre igual a la misma persona o lugar.</p>']
        for tipo, nombre_tipo in (("personajes", "Personajes"), ("vestuarios", "Vestuarios"),
                                  ("lugares", "Lugares"), ("objetos", "Objetos"), ("otros", "Otras fichas")):
            fichas = dv.get(tipo) or {}
            if not fichas:
                continue
            tarjetas = []
            for nombre, f in fichas.items():
                filas = []
                if f.get("rasgos_fijos"):
                    filas.append("<dt>Cómo es</dt><dd>%s</dd>" % e(f["rasgos_fijos"]))
                if f.get("voz"):
                    filas.append("<dt>Voz</dt><dd>%s</dd>" % e(f["voz"]))
                if f.get("alias"):
                    filas.append("<dt>También le dicen</dt><dd>%s</dd>" % e(", ".join(f["alias"])))
                if f.get("frase_continuidad"):
                    filas.append('<dt>Frase de continuidad</dt><dd class="frase">%s</dd>' % e(f["frase_continuidad"]))
                else:
                    filas.append('<dt>Frase de continuidad</dt><dd class="mal">Falta</dd>')
                imgs = imagenes_de_ficha(self.raiz, nombre, f)
                galeria = ""
                if imgs:
                    galeria = '<div class="imgs">%s</div>' % "".join(
                        '<a href="/archivo/%s?t=%s"><img src="/archivo/%s?t=%s" alt="%s" loading="lazy"></a>' % (
                            quote(r), self._t(), quote(r), self._t(), e(nombre)) for r in imgs)
                tarjetas.append('<div class="tarjeta"><h3>%s</h3><dl>%s</dl>%s</div>' % (
                    e(nombre), "".join(filas), galeria))
            partes.append('<h2>%s</h2><div class="grilla">%s</div>' % (nombre_tipo, "".join(tarjetas)))
        return pagina(self.titulo(), "Personajes y lugares", "".join(partes), self.token)

    # ---- capítulo
    def capitulo(self, cap: str):
        if cap not in cl.listar_capitulos(self.raiz):
            return None
        r_g, r_s, r_p = (_ruta_cap(self.raiz, cap, n) for n in ("guion.md", "storyboard.md", "prompts.md"))
        partes = []
        guion = cl.leer_guion(r_g) if os.path.isfile(r_g) else None
        titulo = (guion or {}).get("titulo") or cap
        partes.append("<h1>%s</h1>" % e(titulo))
        if guion is not None:
            d = cl.estimar_duracion(guion, cl.cargar_serie(self.raiz))
            partes.append('<p class="sub">Duración estimada: %s s (buscada: %s a %s s) · %d escenas</p>' % (
                e(cl.formato_num(d["segundos"])), e(cl.formato_num(d["minimo"])), e(cl.formato_num(d["maximo"])),
                len(guion["escenas"])))

        # revisiones escritas (culebron-revision)
        partes.append("<h2>Revisiones</h2>")
        filas_rev = []
        for tipo, nombre in (("revision_guion", "Revisión del guion"),
                             ("revision", "Revisión final (storyboard y prompts)")):
            ruta = cl.ruta_revision(self.raiz, cap, tipo)
            if ruta:
                r = cl.leer_revision(ruta)
                filas_rev.append("<dt>%s</dt><dd>%s · %s <span class=\"sub\">(%s)</span></dd>" % (
                    e(nombre), e(r["puntaje"] or "sin puntaje"), e(r["veredicto"] or "sin veredicto"),
                    e(os.path.relpath(ruta, self.raiz))))
            else:
                filas_rev.append('<dt>%s</dt><dd class="no">Falta</dd>' % e(nombre))
        partes.append('<div class="tarjeta"><dl>%s</dl></div>' % "".join(filas_rev))

        # revisión automática
        hallazgos = rv.revisar(self.raiz, cap)
        errores = [h for h in hallazgos if h["nivel"] == rv.ERROR]
        avisos = [h for h in hallazgos if h["nivel"] != rv.ERROR]
        partes.append("<h2>Revisión automática</h2>")
        if not hallazgos:
            partes.append('<p class="tarjeta bien">Todo cuadra entre guion, storyboard, prompts y diseño visual.</p>')
        else:
            items = []
            for h, etiqueta, clase in [(h, "Hay que corregir", "mal") for h in errores] + \
                                      [(h, "Para revisar", "ojo") for h in avisos]:
                donde = h["archivo"] or ""
                if h["linea"]:
                    donde += ", línea %s" % h["linea"]
                items.append('<li class="hallazgo"><span class="etiqueta %s">%s</span>%s%s</li>' % (
                    clase, etiqueta, e(h["mensaje"]), (' <span class="sub">(%s)</span>' % e(donde)) if donde else ""))
            partes.append('<div class="tarjeta"><p>%d para corregir · %d para revisar</p><ul>%s</ul></div>' % (
                len(errores), len(avisos), "".join(items)))

        # guion
        partes.append("<h2>Guion</h2>")
        if guion is None:
            partes.append('<p class="tarjeta">Todavía no hay guion.</p>')
        else:
            esc_html = []
            for esc in guion["escenas"]:
                cab = " · ".join(x for x in (esc["int_ext"], esc["lugar"], esc["momento"]) if x)
                lineas = []
                for ln in esc["lineas"]:
                    if ln["tipo"] == "dialogo":
                        quien = ln["personaje"] or ""
                        extra = []
                        if ln.get("marca"):
                            extra.append(ln["marca"].lower())
                        if ln.get("acotacion"):
                            extra.append(ln["acotacion"])
                        lineas.append('<p class="linea dialogo"><span class="quien">%s</span>%s: %s</p>' % (
                            e(quien), (" <span class=\"marca\">(%s)</span>" % e(", ".join(extra))) if extra else "",
                            e(ln["texto"])))
                    elif ln["tipo"] == "marca":
                        lineas.append('<p class="linea marca">[%s] %s</p>' % (e(ln["marca"]), e(ln["texto"])))
                    else:
                        lineas.append('<p class="linea">%s</p>' % e(ln["texto"]))
                esc_html.append('<div class="escena"><h3>%s <span class="sub">%s</span></h3>%s</div>' % (
                    e(esc["id"]), e(cab), "".join(lineas)))
            partes.append('<div class="tarjeta">%s</div>' % "".join(esc_html))

        # planos y prompts
        partes.append("<h2>Planos y prompts</h2>")
        sb = cl.leer_storyboard(r_s) if os.path.isfile(r_s) else None
        pr = cl.leer_prompts(r_p) if os.path.isfile(r_p) else None
        if sb is None:
            partes.append('<p class="tarjeta">Todavía no hay storyboard.</p>')
        else:
            bloques = {b["id"]: b for b in (pr or {}).get("bloques", [])}
            generados = planos_generados(leer_registro(self.raiz), cap)
            for p in sb["planos"]:
                campos = [("Escena", p["escena"]), ("Duración", ("%s s" % cl.formato_num(p["duracion"]))
                                                     if p["duracion"] is not None else None),
                          ("Plano", p["tamano"]), ("Ángulo", p["angulo"]), ("Cámara", p["movimiento"]),
                          ("Qué pasa", p["accion"]), ("Luz", p["luz"]), ("Sonido", p["sonido"]),
                          ("En cuadro", ", ".join(p["personajes"]) or None), ("Continuidad", p["continuidad"])]
                izq = "".join("<dt>%s</dt><dd>%s</dd>" % (e(k), e(v)) for k, v in campos if v)
                b = bloques.get(p["id"])
                if b is None:
                    der = '<p class="mal">Este plano todavía no tiene prompts.</p>'
                else:
                    trozos = []
                    if b["modo"]:
                        trozos.append("<dt>Modo</dt><dd>%s</dd>" % e(b["modo"]))
                    for k, n in (("cuadro_inicial", "Cuadro inicial (imagen)"), ("video", "Video"),
                                 ("negativos", "Lo que no debe aparecer")):
                        if b[k]:
                            trozos.append('<dt>%s</dt><dd class="frase">%s</dd>' % (e(n), e(b[k])))
                    der = "<dl>%s</dl>" % "".join(trozos)
                hecho = ' <span class="si">✓ generado</span>' if p["id"] in generados else ""
                partes.append('<div class="tarjeta"><h3>%s%s%s</h3><div class="plano"><dl>%s</dl><div>%s</div>'
                              '</div></div>' % (e(p["id"]), (" · " + e(p["titulo"])) if p["titulo"] else "", hecho,
                                                izq, der))
        return pagina(self.titulo(), titulo, "".join(partes), self.token)

    # ---- costos
    def costos(self) -> bytes:
        reg = leer_registro(self.raiz)
        partes = ["<h1>Costos</h1>"]
        if not reg["existe"]:
            partes.append('<p class="tarjeta">Todavía no se ha generado nada: no existe '
                          '<code>produccion/registro.jsonl</code>.</p>')
            return pagina(self.titulo(), "Costos", "".join(partes), self.token)
        trabajos = reg["trabajos"]
        total = sum(t["costo"] for t in trabajos)
        rechazados = [t for t in trabajos if _rechazado(t)]
        gasto_rech = sum(t["costo"] for t in rechazados)
        partes.append('<div class="tarjeta"><p style="font-size:22px;margin:0">Total gastado: <strong>US$ %s</strong>'
                      '</p><p class="sub">%d trabajos · %d rechazados (US$ %s)</p></div>' % (
                          e(cl.formato_num(total, 2)), len(trabajos), len(rechazados),
                          e(cl.formato_num(gasto_rech, 2))))
        if reg["lineas_malas"]:
            partes.append('<p class="ojo">%d líneas del registro no se pudieron leer y no se cuentan.</p>'
                          % reg["lineas_malas"])

        def tabla(titulo, clave):
            grupos = {}
            for t in trabajos:
                g = grupos.setdefault(t[clave] or "(sin dato)", [0, 0.0])
                g[0] += 1
                g[1] += t["costo"]
            filas = "".join("<tr><td>%s</td><td class=\"c\">%d</td><td>US$ %s</td></tr>" % (
                e(k), v[0], e(cl.formato_num(v[1], 2))) for k, v in sorted(grupos.items(), key=lambda x: str(x[0])))
            return ('<h2>%s</h2><div class="tabla"><table><thead><tr><th></th><th>Trabajos</th><th>Gasto</th></tr>'
                    '</thead><tbody>%s</tbody></table></div>') % (e(titulo), filas)

        if trabajos:
            partes.append(tabla("Por capítulo", "capitulo"))
            partes.append(tabla("Por proveedor", "proveedor"))
        partes.append("<h2>Rechazados</h2>")
        if not rechazados:
            partes.append('<p class="tarjeta">No hay trabajos rechazados.</p>')
        else:
            filas = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>US$ %s</td><td>%s</td></tr>" % (
                e(t["capitulo"]), e(t["plano"]), e(t["proveedor"]), e(t["modelo"]),
                e(cl.formato_num(t["costo"], 2)), e(t["fecha"])) for t in rechazados)
            partes.append('<div class="tabla"><table><thead><tr><th>Capítulo</th><th>Plano</th><th>Proveedor</th>'
                          '<th>Modelo</th><th>Costo</th><th>Fecha</th></tr></thead><tbody>%s</tbody></table></div>'
                          % filas)
        return pagina(self.titulo(), "Costos", "".join(partes), self.token)


# ---------------------------------------------------------------- servidor

class Manejador(BaseHTTPRequestHandler):
    server_version = "PanelCulebron"
    sys_version = ""

    def log_message(self, formato, *args):  # silencioso: nada de rutas ni tokens en la terminal
        pass

    def _cabeceras_seguras(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; media-src 'self'; "
                         "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")

    def _responder(self, estado, cuerpo: bytes, tipo="text/html; charset=utf-8"):
        self.send_response(estado)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self._cabeceras_seguras()
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(cuerpo)

    def _mensaje(self, estado, texto):
        cuerpo = ('<!doctype html><meta charset="utf-8"><title>%d</title><p style="font-family:system-ui">%s</p>'
                  % (estado, e(texto))).encode("utf-8")
        self._responder(estado, cuerpo)

    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").lower()
        puerto = self.server.server_address[1]
        return host in ("127.0.0.1:%d" % puerto, "localhost:%d" % puerto)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        partes = urlsplit(self.path)
        if not self._host_ok():
            return self._mensaje(403, "Acceso no permitido.")
        token = (parse_qs(partes.query).get("t") or [""])[0]
        if not hmac.compare_digest(token.encode("utf-8", "surrogateescape"), self.server.panel.token.encode()):
            return self._mensaje(403, "Falta la llave de acceso. Abre el enlace completo que mostró la terminal.")
        ruta = partes.path
        panel = self.server.panel
        try:
            if ruta in ("/", "/index.html"):
                return self._responder(200, panel.portada())
            if ruta == "/fichas":
                return self._responder(200, panel.fichas())
            if ruta == "/costos":
                return self._responder(200, panel.costos())
            if ruta == "/temporada":
                return self._responder(200, panel.temporada())
            if ruta == "/hilos":
                return self._responder(200, panel.hilos())
            if ruta == "/cachetadas":
                return self._responder(200, panel.cachetadas())
            if ruta == "/tarjetas":
                return self._responder(200, panel.tarjetas(parse_qs(partes.query)))
            if ruta.startswith("/capitulo/"):
                cuerpo = panel.capitulo(unquote(ruta[len("/capitulo/"):]))
                if cuerpo is None:
                    return self._mensaje(404, "Ese capítulo no existe.")
                return self._responder(200, cuerpo)
            if ruta.startswith("/archivo/"):
                return self._archivo(ruta[len("/archivo/"):])
        except Exception:  # noqa: BLE001 - el panel nunca debe caerse por un archivo raro
            return self._mensaje(500, "No se pudo armar esta página. Revisa los archivos de la serie.")
        return self._mensaje(404, "Página no encontrada.")

    def _archivo(self, relativa: str):
        rel = unquote(relativa)
        if os.path.splitext(rel)[1].lower() not in EXT_PERMITIDAS:
            return self._mensaje(403, "Solo se muestran imágenes y videos de la serie.")
        real = ruta_segura(self.server.panel.raiz, rel)
        if real is None:
            return self._mensaje(404, "Archivo no encontrado dentro de la serie.")
        if os.path.getsize(real) > MAX_TAMANO:
            return self._mensaje(403, "Archivo demasiado grande para el panel.")
        with open(real, "rb") as f:
            datos = f.read()
        tipo = mimetypes.guess_type(real)[0] or "application/octet-stream"
        self._responder(200, datos, tipo)


def crear_servidor(raiz: str, puerto: int = 8765, token: str = None) -> ThreadingHTTPServer:
    servidor = ThreadingHTTPServer(("127.0.0.1", puerto), Manejador)
    servidor.daemon_threads = True
    servidor.panel = Panel(raiz, token or secrets.token_urlsafe(24))
    return servidor


def url_de(servidor) -> str:
    return "http://127.0.0.1:%d/?t=%s" % (servidor.server_address[1], quote(servidor.panel.token))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="panel.py", description="Panel web local (solo lectura) de una serie.")
    p.add_argument("raiz", help="carpeta de la serie (donde está serie.md)")
    p.add_argument("--puerto", type=int, default=8765, help="puerto local (por defecto 8765)")
    p.add_argument("--no-abrir", action="store_true", help="no abrir el navegador automáticamente")
    a = p.parse_args(argv)
    if not os.path.isdir(a.raiz):
        print("No existe la carpeta: %s" % a.raiz, file=sys.stderr)
        return 2
    try:
        servidor = crear_servidor(a.raiz, a.puerto)
    except OSError as err:
        print("No se pudo usar el puerto %d (%s). Prueba con --puerto 8766." % (a.puerto, err), file=sys.stderr)
        return 1
    url = url_de(servidor)
    print("Panel de la serie listo. Ábrelo en tu navegador:\n\n  %s\n\nPara cerrarlo: Ctrl+C." % url)
    if not a.no_abrir:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nPanel cerrado.")
    finally:
        servidor.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
