"""Taller de la historia para panel.py: temporada, hilos, cachetadas y tarjetas (solo lectura).

Todo se lee en cada pedido desde la carpeta de la serie y desde las tarjetas del skill
instalado (carpeta hermana culebron-desarrollo). Todo texto se escapa antes de ir al HTML.
Solo biblioteca estándar.
"""
from __future__ import annotations

import html
import os
import re
from urllib.parse import quote, urlencode

import culebron_lib as cl

AQUI = os.path.dirname(os.path.abspath(__file__))
DIR_DESARROLLO = os.path.realpath(os.path.join(AQUI, "..", "..", "culebron-desarrollo"))
CARPETAS_TARJETAS = (("tarjetas", "genero", "Género"), ("ambientes", "ambiente", "Ambiente"),
                     ("mitologia", "mitologia", "Mitología"), ("mecanica", "mecanica", "Mecánica"))
TIPOS = {clave: nombre for _, clave, nombre in CARPETAS_TARJETAS}
MAX_TARJETA = 512 * 1024
EXT_FOTO = (".jpg", ".jpeg", ".png", ".webp")

PAISES = {"chile": "Chile", "colombia": "Colombia", "mexico": "México", "venezuela": "Venezuela",
          "argentina": "Argentina", "peru": "Perú", "ecuador": "Ecuador", "bolivia": "Bolivia",
          "uruguay": "Uruguay", "paraguay": "Paraguay", "cuba": "Cuba", "espana": "España",
          "guatemala": "Guatemala", "honduras": "Honduras", "panama": "Panamá", "dominicana": "Rep. Dominicana",
          "puerto-rico": "Puerto Rico", "costa-rica": "Costa Rica", "el-salvador": "El Salvador",
          "nicaragua": "Nicaragua"}
REGIONES = {"chiloe": "chile", "caribe": None}  # palabras que delatan un país sin nombrarlo

CAMPOS = (("arranque", "Arranque"), ("quiere", "Quiere"), ("choca_con", "Choca con"), ("giro", "Giro"),
          ("subidon", "Subidón"), ("corte", "Corte"))


def e(x) -> str:
    return html.escape("" if x is None else str(x), quote=True)


def _norm(x) -> str:
    return cl.normalizar(x or "")


def _leer(ruta_segura, raiz, nombre) -> str:
    """Texto de un archivo de la serie (solo si está dentro de ella), o ''."""
    real = ruta_segura(raiz, nombre)
    if not real:
        return ""
    try:
        with open(real, "rb") as f:
            return f.read(4 * 1024 * 1024).decode("utf-8", errors="replace")
    except OSError:
        return ""


# ---------------------------------------------------------------- markdown mínimo y seguro

RE_LISTA = re.compile(r"^(\s*)([-*+]|\d{1,3}[.)])\s+(.*)$")


def inline(texto: str) -> str:
    """Escapa y luego aplica **negrita**, *cursiva*, `código` y enlaces (solo el texto, sin navegar)."""
    t = e((texto or "").replace("\x00", ""))
    guardados = []

    def guardar(m):
        guardados.append("<code>%s</code>" % m.group(1))
        return "\x00%d\x00" % (len(guardados) - 1)

    t = re.sub(r"`([^`]+)`", guardar, t)
    t = re.sub(r"!?\[([^\]]+)\]\([^)]*\)", r'<span class="enlace">\1</span>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w])__(.+?)__(?![\w])", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?![\s*])(.+?)(?<![\s*])\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"(?<![\w])_(?![\s_])(.+?)(?<![\s_])_(?![\w])", r"<em>\1</em>", t)
    return re.sub(r"\x00(\d+)\x00", lambda m: guardados[int(m.group(1))], t)


def _celdas(linea: str) -> list:
    return [c.strip() for c in linea.strip().strip("|").split("|")]


def _es_separador(linea: str) -> bool:
    s = linea.strip()
    return s.startswith("|") and all(re.fullmatch(r":?-{2,}:?", c) for c in _celdas(s) if c)


def tabla_html(encabezados, filas) -> str:
    cab = "".join("<th>%s</th>" % inline(c) for c in encabezados)
    cuerpo = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in f) for f in filas)
    return '<div class="tabla"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cab, cuerpo)


def _lista_html(items) -> str:
    salida, pila = [], []
    for sangria, tag, texto in items:
        while pila and sangria < pila[-1][0]:
            salida.append("</li></%s>" % pila.pop()[1])
        if pila and sangria == pila[-1][0]:
            if tag != pila[-1][1]:
                salida.append("</li></%s>" % pila.pop()[1])
            else:
                salida.append("</li>")
        if not pila or sangria > pila[-1][0]:
            salida.append("<%s>" % tag)
            pila.append([sangria, tag])
        salida.append("<li>" + inline(texto))
    while pila:
        salida.append("</li></%s>" % pila.pop()[1])
    return "".join(salida)


def md_a_html(texto: str, nivel_base: int = 3, _prof: int = 0) -> str:
    """Markdown simple a HTML escapado: títulos, listas, tablas, citas, código, negritas y cursivas."""
    lineas = (texto or "").replace("\r\n", "\n").replace("\r", "\n").replace("\t", "    ").split("\n")
    out, parrafo, i = [], [], 0

    def cerrar_parrafo():
        if parrafo:
            out.append("<p>%s</p>" % "<br>".join(inline(x) for x in parrafo))
            parrafo.clear()

    while i < len(lineas):
        linea = lineas[i]
        s = linea.strip()
        if s.startswith("<!--"):  # comentarios HTML: no se muestran
            while i < len(lineas) and "-->" not in lineas[i]:
                i += 1
            i += 1
            continue
        if s.startswith("```") or s.startswith("~~~"):
            cerrar_parrafo()
            cerca, bloque = s[:3], []
            i += 1
            while i < len(lineas) and not lineas[i].strip().startswith(cerca):
                bloque.append(lineas[i])
                i += 1
            out.append('<pre class="bloque">%s</pre>' % e("\n".join(bloque)))
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", s)
        if m:
            cerrar_parrafo()
            nivel = min(6, nivel_base + len(m.group(1)) - 1)
            out.append("<h%d>%s</h%d>" % (nivel, inline(m.group(2)), nivel))
            i += 1
            continue
        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", s):
            cerrar_parrafo()
            out.append("<hr>")
            i += 1
            continue
        if s.startswith("|") and i + 1 < len(lineas) and _es_separador(lineas[i + 1]):
            cerrar_parrafo()
            enc = _celdas(s)
            filas = []
            i += 2
            while i < len(lineas) and lineas[i].strip().startswith("|"):
                filas.append(_celdas(lineas[i]))
                i += 1
            out.append(tabla_html(enc, filas))
            continue
        if s.startswith(">"):
            cerrar_parrafo()
            cita = []
            while i < len(lineas) and lineas[i].strip().startswith(">"):
                cita.append(re.sub(r"^\s*>\s?", "", lineas[i]))
                i += 1
            interior = md_a_html("\n".join(cita), nivel_base, _prof + 1) if _prof < 3 else \
                "<p>%s</p>" % inline(" ".join(cita))
            out.append("<blockquote>%s</blockquote>" % interior)
            continue
        if RE_LISTA.match(linea):
            cerrar_parrafo()
            items = []
            while i < len(lineas):
                ml = RE_LISTA.match(lineas[i])
                if ml:
                    tag = "ul" if ml.group(2) in "-*+" else "ol"
                    items.append([len(ml.group(1)), tag, ml.group(3)])
                elif lineas[i].strip() and lineas[i].startswith("  ") and items:
                    items[-1][2] += " " + lineas[i].strip()
                else:
                    break
                i += 1
            out.append(_lista_html(items))
            continue
        if not s:
            cerrar_parrafo()
        else:
            parrafo.append(s)
        i += 1
    cerrar_parrafo()
    return "".join(out)


# ---------------------------------------------------------------- datos de la serie

def foto_capitulo(raiz, ruta_segura, numero: int):
    for nombre in ("ep%02d" % numero, "EP%02d" % numero, "ep%d" % numero):
        for ext in EXT_FOTO:
            for carpeta in ("imagenes", "imágenes"):
                rel = "%s/%s%s" % (carpeta, nombre, ext)
                if ruta_segura(raiz, rel):
                    return rel
    return None


def escaleta(raiz, ruta_segura) -> dict:
    real = ruta_segura(raiz, "escaleta.md")
    return cl.leer_escaleta(real) if real else cl.leer_escaleta(None)


def capitulos_temporada(raiz, ruta_segura):
    """Capítulos de la escaleta + los que solo existen como carpeta, con su estado de producción."""
    esc = escaleta(raiz, ruta_segura)
    est = {c["id"]: c for c in cl.estado_serie(raiz)["capitulos"]}
    caps = []
    for c in esc["capitulos"]:
        caps.append(dict(c, produccion=est.get(c["id"]), en_escaleta=True))
    ids = {c["id"] for c in caps}
    for cid, p in est.items():
        if cid not in ids:
            m = cl.RE_ID_CAPITULO.match(cid)
            caps.append({"numero": int(m.group(1)) if m else 0, "id": cid, "titulo": p.get("titulo") or "",
                         "campos": {}, "produccion": p, "en_escaleta": False})
    caps.sort(key=lambda c: c["numero"])
    return esc, caps


# ---------------------------------------------------------------- lectura automática de cachetadas

VERBOS_HUMILLAR = ("se burla", "burla", "humilla", "desprecia", "insulta", "ningunea", "remata", "le tira",
                   "lo tira", "la tira", "tira", "bota", "le quita", "encadena", "acusa", "amenaza", "se mofa",
                   "ridiculiza", "echa", "callar", "grita", "abofetea", "cachetea", "empuja", "le cierra",
                   "se rie de")
MARCAS_PUBLICO = ("delante", "frente a", "todos", "pueblo", "vecinos", "publico", "en voz alta", "junta",
                  "pescadores", "testigos", "la gente", "fiesta", "asamblea", "directorio", "reunion", "invitados",
                  "familia entera", "clientes", "oficina entera", "en vivo", "la feria", "el barrio")
MARCAS_REVANCHA = ("se rie de", "se rien de", "paso atras", "pierde", "borra", "se queda sin", "cachetada",
                   "rompe", "devuelve", "se da vuelta", "ridiculo", "cambia de bando", "silla", "se calla",
                   "queda en", "baja la mirada", "le gana", "gana", "aplauden", "callado", "sin aliados")


class Nombres:
    """Personajes de la biblia (o del diseño visual) y cómo se los encuentra en un texto."""

    COMUNES = {"el", "la", "los", "las", "don", "dona", "nino", "nina", "zorro", "senor", "senora", "viejo",
               "vieja", "padre", "madre", "hijo", "hija", "secundaria", "secundario"}

    def __init__(self, raiz, ruta_segura):
        nombres = cl.personajes_biblia(ruta_segura(raiz, "biblia.md"))
        if not nombres:
            real = ruta_segura(raiz, "diseno-visual.md")
            if real:
                nombres = list((cl.leer_diseno_visual(real).get("personajes") or {}).keys())
        self.lista = []
        for completo in nombres:
            corto = completo.split()[0] if completo.split() else completo
            if _norm(corto) in self.COMUNES or len(corto) < 3:
                continue
            if any(x[0] == corto for x in self.lista):
                continue
            patron = re.compile(r"(?<![\wÀ-ÿ])%s(?![\wÀ-ÿ])" % re.escape(corto))
            self.lista.append((corto, patron))
        self.protagonista = self.lista[0][0] if self.lista else None

    def en(self, texto):
        """[(posición, nombre)] ordenado por aparición."""
        hallados = []
        for corto, patron in self.lista:
            for m in patron.finditer(texto or ""):
                hallados.append((m.start(), corto))
        return sorted(hallados)


def _clausulas(texto: str) -> list:
    return [c.strip() for c in re.split(r"[.;:!?]\s+|\s+y\s+con\s+|\s+—\s+", texto or "") if c.strip()]


def _buscar_verbo(norm: str):
    mejor = None
    for v in VERBOS_HUMILLAR:
        m = re.search(r"(?<![a-z])%s(?![a-z])" % re.escape(v), norm)
        if m and (mejor is None or m.start() < mejor):
            mejor = m.start()
    return mejor


def _unicos(lista):
    vistos = []
    for x in lista:
        if x and x not in vistos:
            vistos.append(x)
    return vistos


def leer_cachetada(cap: dict, nombres: Nombres) -> dict:
    """Quién humilla, quién gana y si el Subidón es una revancha pública (heurística simple)."""
    c = cap.get("campos") or {}
    subidon = c.get("subidon") or ""
    prot = nombres.protagonista
    # 1) quien hace la acción de humillar (el nombre justo antes del verbo)
    humillan = []
    for campo in ("choca_con", "giro", "subidon", "arranque"):
        for cl_ in _clausulas(c.get(campo)):
            pos = _buscar_verbo(cl.normalizar_lineas(cl_))
            if pos is None:
                continue
            antes = [n for p, n in nombres.en(cl_) if p < pos and n != prot]
            if antes:
                humillan.append(antes[-1])
    humillan = _unicos(humillan)
    # 2) quién gana: el que abre una frase del Subidón
    gana = []
    for cl_ in _clausulas(subidon):
        en = nombres.en(cl_)
        if en and en[0][0] <= 2 and en[0][1] not in humillan:
            gana.append(en[0][1])
            resto = cl_[en[0][0]:]
            m = re.match(r"\w+\s+y\s+(\w+)", resto)
            if m and any(m.group(1) == n for n, _ in nombres.lista):
                gana.append(m.group(1))
            break
    nombrados = [n for _, n in nombres.en(subidon)]
    if not gana and prot in nombrados:
        gana = [prot]
    if not gana:
        gana = [n for n in nombrados if n not in humillan][:1]
    gana = _unicos(gana)
    # 3) si nadie humilla con verbo: los que reciben la revancha, o con quien choca
    if not humillan:
        humillan = _unicos([n for n in nombrados if n not in gana and n != prot])
    if not humillan:
        humillan = _unicos([n for _, n in nombres.en(c.get("choca_con")) if n != prot])[:1]
    norm = cl.normalizar(subidon)
    contexto = cl.normalizar(" ".join(c.get(k) or "" for k in ("arranque", "choca_con", "giro")))
    publico = any(m in norm for m in MARCAS_PUBLICO) or any(m in contexto for m in MARCAS_PUBLICO)
    revancha = any(m in norm for m in MARCAS_REVANCHA) or any(h in nombrados for h in humillan)
    if not subidon:
        veredicto = ("falta", "Falta el Subidón")
    elif publico and revancha:
        veredicto = ("si", "Sí, en público")
    elif revancha:
        veredicto = ("privado", "Revancha sin público")
    else:
        veredicto = ("no", "No se ve revancha")
    avisos = []
    if not subidon:
        avisos.append("Falta el Subidón: este capítulo no le paga nada al público.")
    if not c.get("corte"):
        avisos.append("Falta el Corte: no queda claro con qué cuadro termina.")
    return {"humilla": humillan, "gana": gana, "veredicto": veredicto, "avisos": avisos}


# ---------------------------------------------------------------- tarjetas del skill

def _slug(texto):
    return re.sub(r"[^a-z0-9]+", "-", _norm(texto)).strip("-")


def _pais_de(slug: str, titulo: str):
    texto = "-" + slug + "-" + _slug(titulo) + "-"
    for clave in PAISES:
        if "-" + clave + "-" in texto:
            return clave
    for region, pais in REGIONES.items():
        if pais and "-" + region + "-" in texto:
            return pais
    return None


def _primer_parrafo(texto: str) -> str:
    for bloque in re.split(r"\n\s*\n", texto):
        b = bloque.strip()
        if b and not b.startswith(("#", "|", "-", "*", ">", "```", "<!--")):
            return re.sub(r"\s+", " ", b)
    return ""


def catalogo_tarjetas() -> list:
    """Tarjetas instaladas del skill hermano culebron-desarrollo (sin seguir enlaces que salgan de ahí)."""
    res = []
    if not os.path.isdir(DIR_DESARROLLO):
        return res
    for carpeta, tipo, _ in CARPETAS_TARJETAS:
        dir_ = os.path.realpath(os.path.join(DIR_DESARROLLO, carpeta))
        if not dir_.startswith(DIR_DESARROLLO + os.sep) or not os.path.isdir(dir_):
            continue
        for nombre in sorted(os.listdir(dir_)):
            ruta = os.path.join(dir_, nombre)
            if not nombre.endswith(".md") or os.path.islink(ruta) or not os.path.isfile(ruta):
                continue
            if os.path.getsize(ruta) > MAX_TARJETA:
                continue
            try:
                with open(ruta, "rb") as f:
                    texto = f.read().decode("utf-8", errors="replace")
            except OSError:
                continue
            slug = nombre[:-3]
            m = re.search(r"^#\s+(.+)$", texto, re.M)
            titulo = m.group(1).strip() if m else slug.replace("-", " ").capitalize()
            res.append({"id": "%s-%s" % (carpeta, _slug(slug)), "carpeta": carpeta, "slug": slug,
                        "tipo": tipo, "titulo": titulo, "guia": nombre.lower() == "readme.md",
                        "pais": _pais_de(_slug(slug), titulo), "resumen": _primer_parrafo(texto),
                        "texto": texto})
    return res


def _palabras_lugar(t: dict) -> list:
    titulo = t["titulo"].split("·", 1)[1] if "·" in t["titulo"] else t["titulo"]
    return [w for w in re.findall(r"[a-z]+", _norm(titulo)) if len(w) >= 5 and w not in PAISES
            and w not in ("ciudad", "pueblo", "familia")]


def uso_de_tarjetas(raiz, ruta_segura, catalogo) -> dict:
    """{id: ("nombra"|"parece"|"base", explicación)} según serie.md, biblia.md y el README de la serie."""
    textos = {n: _leer(ruta_segura, raiz, n) for n in ("serie.md", "biblia.md", "README.md")}
    todo = _norm(" ".join(textos.values()))
    serie = cl.cargar_serie(raiz) if ruta_segura(raiz, "serie.md") else {}
    pais_serie = _pais_de(_slug(serie.get("pais") or ""), "") if isinstance(serie.get("pais"), str) else None
    lineas_lugar = " ".join(
        ln for n in ("serie.md", "biblia.md") for ln in textos[n].split("\n")
        if re.match(r"^\s*[-*]?\s*\**(pais|país|ciudad|lugar|ambiente|region|región|zona|logline|tono)",
                    ln.strip(), re.I))
    lugar = _norm(lineas_lugar)
    uso = {}
    for t in catalogo:
        if t["guia"]:
            continue
        nombre_t = _norm(t["titulo"].split("·")[-1]).strip(" ,.")
        if ("%s/%s" % (t["carpeta"], t["slug"])) in todo or re.search(
                r"(?<![a-z-])%s(?![a-z-])" % re.escape(t["slug"]), todo) or \
                (len(nombre_t) > 8 and nombre_t in todo and t["tipo"] == "genero"):
            uso[t["id"]] = ("nombra", "La serie la nombra")
        elif t["tipo"] == "mecanica":
            uso[t["id"]] = ("base", "Es la base de todas las series")
        elif t["tipo"] in ("ambiente", "mitologia") and t["pais"] and t["pais"] == pais_serie:
            palabras = [w for w in _palabras_lugar(t) if re.search(r"(?<![a-z])%s(?![a-z])" % w, lugar)]
            if palabras:
                uso[t["id"]] = ("parece", "Lectura automática: la serie habla de «%s»" % ", ".join(palabras))
    return uso


# ---------------------------------------------------------------- vistas

def _chip(clase, texto, titulo=None):
    return '<span class="chip %s"%s>%s</span>' % (clase, (' title="%s"' % e(titulo)) if titulo else "", e(texto))


def _estado_chips(p) -> str:
    if not p:
        return '<div class="prod">%s</div>' % _chip("gris", "Sin carpeta de capítulo todavía")
    a = p["archivos"]
    chips = []
    for k, n in (("guion", "Guion"), ("revision_guion", "Revisión del guion"), ("storyboard", "Storyboard"),
                 ("prompts", "Prompts"), ("revision", "Revisión final")):
        extra = ""
        if k.startswith("revision") and p.get(k) and p[k].get("puntaje"):
            extra = " " + p[k]["puntaje"]
        chips.append(_chip("ok" if a.get(k) else "falta", ("✓ " if a.get(k) else "· ") + n + extra,
                           "listo" if a.get(k) else "falta"))
    return '<div class="prod">%s</div>' % "".join(chips)


def _tarjeta_capitulo(c, raiz, ruta_segura, t) -> str:
    foto = foto_capitulo(raiz, ruta_segura, c["numero"])
    img = ""
    if foto:
        img = '<img class="foto" src="/archivo/%s?t=%s" alt="%s" loading="lazy">' % (
            quote(foto), t, e("Imagen del capítulo %d" % c["numero"]))
    filas = []
    for clave, nombre in CAMPOS:
        valor = c["campos"].get(clave)
        clase = ' class="clave"' if clave in ("subidon", "corte") else ""
        if valor:
            filas.append("<dt%s>%s</dt><dd%s>%s</dd>" % (clase, e(nombre), clase, inline(valor)))
        elif c["en_escaleta"]:
            filas.append('<dt>%s</dt><dd class="ojo">Falta en la escaleta</dd>' % e(nombre))
    if not c["en_escaleta"]:
        filas.append('<dd class="ojo">Este capítulo tiene carpeta, pero no está en la escaleta.</dd>')
    abrir = ""
    if c.get("produccion"):
        abrir = '<p class="abrir"><a href="/capitulo/%s?t=%s">Abrir el capítulo →</a></p>' % (quote(c["id"]), t)
    return ('<article class="cap" id="%s">%s<div class="cap-cuerpo"><p class="num">Capítulo %d</p>'
            '<h3>%s</h3><dl class="beats">%s</dl>%s%s</div></article>') % (
        e(c["id"].lower()), img, c["numero"], e(c["titulo"] or c["id"]), "".join(filas),
        _estado_chips(c.get("produccion")), abrir)


def vista_temporada(raiz, ruta_segura, t) -> str:
    esc, caps = capitulos_temporada(raiz, ruta_segura)
    partes = ['<h1>Temporada</h1><p class="sub">Todos los capítulos de la escaleta, en orden. Cada tarjeta '
              'cuenta cómo empieza, qué quiere el protagonista, con quién choca, el giro, el pago al público '
              '(Subidón) y el último cuadro (Corte). Abajo, en qué va la producción.</p>']
    if not esc["existe"]:
        partes.append('<p class="tarjeta">Todavía no hay <code>escaleta.md</code>. Cuando exista, aquí se ve la '
                      'temporada completa.</p>')
    if not caps:
        return "".join(partes)
    con_guion = sum(1 for c in caps if c.get("produccion") and c["produccion"]["archivos"]["guion"])
    sin_subidon = sum(1 for c in caps if c["en_escaleta"] and not c["campos"].get("subidon"))
    resumen = ['<span class="dato"><strong>%d</strong> capítulos</span>' % len(caps),
               '<span class="dato"><strong>%d</strong> con guion</span>' % con_guion]
    if esc["escalones"]:
        resumen.append('<span class="dato"><strong>%d</strong> escalones</span>' % len(esc["escalones"]))
    if sin_subidon:
        resumen.append('<span class="dato ojo"><strong>%d</strong> sin Subidón</span>' % sin_subidon)
    partes.append('<div class="resumen">%s</div>' % "".join(resumen))
    indice = "".join('<a href="#%s" title="%s">%d</a>' % (e(c["id"].lower()), e(c["titulo"]), c["numero"])
                     for c in caps)
    partes.append('<nav class="indice" aria-label="Ir a un capítulo">%s</nav>' % indice)
    grupos, usados = [], set()
    for n, esc_ in enumerate(esc["escalones"], 1):
        miembros = [c for c in caps if esc_["desde"] <= c["numero"] <= esc_["hasta"] and c["id"] not in usados]
        usados.update(c["id"] for c in miembros)
        rango = ("capítulo %d" % esc_["desde"]) if esc_["desde"] == esc_["hasta"] else \
            "capítulos %d a %d" % (esc_["desde"], esc_["hasta"])
        grupos.append(("Escalón %d · %s" % (n, rango), esc_["texto"], miembros))
    resto = [c for c in caps if c["id"] not in usados]
    if resto:
        grupos.append(("Otros capítulos" if grupos else "", "", resto))
    for titulo, texto, miembros in grupos:
        if not miembros:
            continue
        cab = ""
        if titulo:
            cab = '<div class="escalon"><h2>%s</h2>%s</div>' % (
                e(titulo), ('<p>%s</p>' % inline(texto[:1].upper() + texto[1:])) if texto else "")
        partes.append('<section>%s<div class="tablero">%s</div></section>' % (
            cab, "".join(_tarjeta_capitulo(c, raiz, ruta_segura, t) for c in miembros)))
    return "".join(partes)


def vista_hilos(raiz, ruta_segura, t) -> str:
    esc, caps = capitulos_temporada(raiz, ruta_segura)
    partes = ['<h1>Hilos</h1><p class="sub">Cada hilo es algo que se muestra antes (se <strong>siembra</strong>) '
              'para que pague después (se <strong>cosecha</strong>). La línea va del capítulo donde se siembra '
              'al último donde se cosecha.</p>']
    siembras = esc["siembras"]
    if not siembras:
        partes.append('<p class="tarjeta">La escaleta todavía no tiene la tabla de siembras y cosechas '
                      '(columnas «Cap. siembra» y «Cap. cosecha»).</p>')
    else:
        total = max([c["numero"] for c in caps] + [x for s in siembras for x in s["siembra"] + s["cosecha"]] + [1])
        titulos = {c["numero"]: c["titulo"] for c in caps}
        izq = lambda n: "%.3f%%" % ((n - 0.5) / total * 100)  # noqa: E731
        cab = "".join('<span title="%s">%d</span>' % (e(titulos.get(n, "")), n) for n in range(1, total + 1))
        filas = []
        for s in siembras:
            puntos = sorted(set(s["siembra"] + s["cosecha"]))
            avisos = []
            if not s["cosecha"]:
                avisos.append("sembrado y nunca cosechado")
            if s["siembra"] and s["cosecha"] and min(s["cosecha"]) < min(s["siembra"]):
                avisos.append("se cosecha antes de sembrarse")
            pista = []
            if puntos and len(puntos) > 1:
                a, b = min(puntos), max(puntos)
                pista.append('<span class="tramo" style="left:%s;width:%.3f%%"></span>' % (
                    izq(a), (b - a) / total * 100))
            for n in puntos:
                es_s, es_c = n in s["siembra"], n in s["cosecha"]
                clase = "ambos" if es_s and es_c else ("siembra" if es_s else "cosecha")
                que = "se siembra y se cosecha" if clase == "ambos" else (
                    "se siembra" if es_s else "se cosecha")
                pista.append('<span class="punto %s" style="left:%s" title="Capítulo %d: %s"></span>' % (
                    clase, izq(n), n, e(que)))
            detalle = "se siembra en el %s · se cosecha en el %s" % (
                ", ".join(str(x) for x in s["siembra"]) or "—", ", ".join(str(x) for x in s["cosecha"]) or "—")
            filas.append('<div class="hilo"><p><strong>%s</strong> %s <span class="sub">%s</span>%s</p>'
                         '<div class="pista" style="--n:%d">%s</div></div>' % (
                             e(s["id"]), inline(s["que"]), e(detalle),
                             "".join(' <span class="etiqueta ojo">%s</span>' % e(a) for a in avisos),
                             total, "".join(pista)))
        ancho = ' style="min-width:%dpx"' % (total * 26) if total > 14 else ""
        partes.append('<div class="leyenda"><span class="punto siembra"></span> se siembra '
                      '<span class="punto cosecha"></span> se cosecha '
                      '<span class="punto ambos"></span> las dos cosas en el mismo capítulo</div>'
                      '<div class="tarjeta desliza"><div class="linea-tiempo"%s><div class="eje" style="--n:%d">'
                      '%s</div>%s</div></div>' % (ancho, total, cab, "".join(filas)))
        if esc.get("tabla_siembras"):
            tb = esc["tabla_siembras"]
            partes.append('<details class="tarjeta"><summary>Ver la tabla completa de la escaleta</summary>%s'
                          '</details>' % tabla_html(tb["encabezados"], tb["filas"]))
    favores, origen = esc.get("favores"), "la escaleta"
    if not favores:
        favores, origen = cl.leer_favores_biblia(ruta_segura(raiz, "biblia.md")), "la biblia"
    partes.append("<h2>Ritmo de favores</h2>")
    if favores:
        partes.append('<p class="sub">%s (de %s).</p>%s' % (e(favores["titulo"] or "La cuenta que lleva el público"),
                                                             e(origen), tabla_html(favores["encabezados"],
                                                                                   favores["filas"])))
    else:
        partes.append('<p class="tarjeta">Ni la escaleta ni la biblia tienen una tabla de favores. '
                      'Solo hace falta si la serie tiene un pacto o una deuda que se paga por capítulo.</p>')
    return "".join(partes)


def vista_cachetadas(raiz, ruta_segura, t) -> str:
    esc, caps = capitulos_temporada(raiz, ruta_segura)
    caps = [c for c in caps if c["en_escaleta"]]
    partes = ['<h1>Cachetadas</h1><p class="aviso-lectura"><strong>Lectura automática.</strong> El panel lee el '
              'texto de la escaleta y adivina quién humilla, quién gana y si el Subidón es una revancha delante '
              'de otros. Sirve para mirar el ritmo de la temporada; no reemplaza tu lectura.</p>']
    if not caps:
        partes.append('<p class="tarjeta">Todavía no hay capítulos en <code>escaleta.md</code>.</p>')
        return "".join(partes)
    nombres = Nombres(raiz, ruta_segura)
    lecturas = [(c, leer_cachetada(c, nombres)) for c in caps]
    en_publico = sum(1 for _, l in lecturas if l["veredicto"][0] == "si")
    con_aviso = sum(1 for _, l in lecturas if l["avisos"])
    ritmo = "".join('<a class="cuadro %s" href="#cachetada-%s" title="Capítulo %d: %s">%d</a>' % (
        l["veredicto"][0], e(c["id"].lower()), c["numero"], e(l["veredicto"][1]), c["numero"]) for c, l in lecturas)
    partes.append('<div class="tarjeta"><p class="grande"><strong>%d de %d</strong> capítulos terminan con una '
                  'revancha en público.%s</p><div class="ritmo">%s</div><p class="leyenda">'
                  '<span class="cuadro si"></span> revancha en público <span class="cuadro privado"></span> sin '
                  'público <span class="cuadro no"></span> no se ve revancha <span class="cuadro falta"></span> '
                  'falta el Subidón</p></div>' % (
                      en_publico, len(lecturas),
                      (' <span class="ojo">%d con aviso.</span>' % con_aviso) if con_aviso else "", ritmo))
    if not nombres.lista:
        partes.append('<p class="ojo">No encontré los personajes en <code>biblia.md</code> (sección Personajes) '
                      'ni en <code>diseno-visual.md</code>: no puedo decir quién humilla ni quién gana.</p>')
    tarjetas = []
    for c, l in lecturas:
        avisos = "".join('<p class="aviso">⚠ %s</p>' % e(a) for a in l["avisos"])
        tarjetas.append(
            '<article class="tarjeta cachetada" id="cachetada-%s"><p class="num">Capítulo %d</p><h3>%s</h3>'
            '<dl><dt>Quién humilla</dt><dd>%s</dd><dt>Quién gana</dt><dd>%s</dd>'
            '<dt>¿Revancha en público?</dt><dd><span class="etiqueta %s">%s</span></dd></dl>%s%s</article>' % (
                e(c["id"].lower()), c["numero"], e(c["titulo"] or c["id"]),
                e(", ".join(l["humilla"]) or "no se nota"), e(" y ".join(l["gana"]) or "no se nota"),
                e(l["veredicto"][0]), e(l["veredicto"][1]),
                ('<blockquote>%s</blockquote>' % inline(c["campos"]["subidon"])) if c["campos"].get("subidon")
                else "", avisos))
    partes.append('<div class="grilla">%s</div>' % "".join(tarjetas))
    return "".join(partes)


def _url_tarjetas(t, **params) -> str:
    limpio = {k: v for k, v in params.items() if v}
    limpio["t"] = t
    return "/tarjetas?" + urlencode(limpio, safe="%")


def vista_tarjetas(raiz, ruta_segura, t, consulta: dict) -> str:
    catalogo = catalogo_tarjetas()
    partes = ['<h1>Tarjetas</h1><p class="sub">El material de trabajo del skill: las tarjetas de género '
              '(qué pasa), de ambiente (dónde y cómo se habla), de mitología y la mecánica que hace latir cada '
              'capítulo. Toca una tarjeta para leerla.</p>']
    if not catalogo:
        partes.append('<p class="tarjeta">No encontré las tarjetas del skill <code>culebron-desarrollo</code> '
                      'junto a este panel.</p>')
        return "".join(partes)
    uso = uso_de_tarjetas(raiz, ruta_segura, catalogo)
    t_raw = consulta.get("t_raw", "")
    pais = (consulta.get("pais") or "").strip()
    tipo = (consulta.get("tipo") or "").strip()
    solo_serie = consulta.get("serie") == "1"
    ver = consulta.get("ver") or ""
    paises = sorted({x["pais"] for x in catalogo if x["pais"]}, key=lambda p: PAISES[p])
    if pais not in paises and pais != "general":
        pais = ""
    if tipo not in TIPOS:
        tipo = ""
    ids = {x["id"] for x in catalogo}
    if ver not in ids:
        ver = ""

    def enlace(texto, activo, **cambios):
        params = {"pais": pais, "tipo": tipo, "serie": "1" if solo_serie else ""}
        params.update(cambios)
        return '<a class="filtro%s" href="%s"%s>%s</a>' % (
            " activo" if activo else "", e(_url_tarjetas(t_raw, **params)),
            ' aria-current="true"' if activo else "", e(texto))

    fil_pais = [enlace("Todos", not pais, pais="")] + [enlace(PAISES[p], pais == p, pais=p) for p in paises] + \
        [enlace("Sin país", pais == "general", pais="general")]
    fil_tipo = [enlace("Todas", not tipo, tipo="")] + [enlace(n, tipo == k, tipo=k) for k, n in TIPOS.items()]
    fil_serie = [enlace("Todas las tarjetas", not solo_serie, serie=""),
                 enlace("Solo las de esta serie", solo_serie, serie="1")]
    partes.append('<div class="filtros"><div><span class="sub">País</span>%s</div><div><span class="sub">Tipo'
                  '</span>%s</div><div><span class="sub">Mostrar</span>%s</div></div>' % (
                      "".join(fil_pais), "".join(fil_tipo), "".join(fil_serie)))
    elegidas = []
    for x in catalogo:
        if tipo and x["tipo"] != tipo:
            continue
        if pais == "general" and x["pais"]:
            continue
        if pais and pais != "general" and x["pais"] != pais:
            continue
        if solo_serie and x["id"] not in uso:
            continue
        if x["guia"] and (pais or solo_serie):
            continue
        elegidas.append(x)
    if not elegidas:
        partes.append('<p class="tarjeta">Ninguna tarjeta calza con ese filtro.</p>')
    for carpeta, clave, nombre in CARPETAS_TARJETAS:
        grupo = [x for x in elegidas if x["tipo"] == clave]
        if not grupo:
            continue
        items = []
        for x in sorted(grupo, key=lambda y: (not y["guia"], y["titulo"])):
            chips = [_chip("tipo", TIPOS[x["tipo"]])]
            if x["pais"]:
                chips.append(_chip("pais", PAISES[x["pais"]]))
            if x["guia"]:
                chips.append(_chip("gris", "Cómo se usan"))
            if x["id"] in uso:
                chips.append(_chip("serie " + uso[x["id"]][0], "★ " + uso[x["id"]][1]))
            titulo = "Cómo se usan: " + x["titulo"] if x["guia"] else x["titulo"]
            items.append('<details class="tarjeta ficha-t" id="tarjeta-%s"%s><summary><span class="t-tit">%s</span>'
                         '<span class="chips">%s</span><span class="t-res">%s</span></summary>'
                         '<div class="md">%s</div></details>' % (
                             e(x["id"]), " open" if x["id"] == ver else "", e(titulo), "".join(chips),
                             e(x["resumen"][:220] + ("…" if len(x["resumen"]) > 220 else "")),
                             md_a_html(re.sub(r"^#\s+.*\n", "", x["texto"], count=1))))
        partes.append('<h2>%s <span class="sub">(%d)</span></h2>%s' % (e(nombre), len(grupo), "".join(items)))
    return "".join(partes)


def bloque_portada(raiz, ruta_segura, t, t_raw) -> str:
    """Acceso principal a la Temporada y tarjetas que usa la serie, para la portada."""
    esc = escaleta(raiz, ruta_segura)
    n = len(esc["capitulos"])
    texto = ("%d capítulos de la escaleta, con su arranque, su giro, su subidón y su corte." % n) if n else \
        "Cuando exista la escaleta, aquí se ve la temporada completa."
    partes = ['<a class="principal" href="/temporada?t=%s"><span class="p-tit">Ver la temporada →</span>'
              '<span class="p-sub">%s</span></a>' % (t, e(texto)),
              '<p class="atajos"><a href="/hilos?t=%s">Hilos: siembras y cosechas</a> · '
              '<a href="/cachetadas?t=%s">Cachetadas: quién humilla y quién gana</a> · '
              '<a href="/tarjetas?t=%s">Tarjetas del taller</a></p>' % (t, t, t)]
    catalogo = catalogo_tarjetas()
    uso = uso_de_tarjetas(raiz, ruta_segura, catalogo) if catalogo else {}
    if uso:
        orden = {"nombra": 0, "parece": 1, "base": 2}
        items = []
        for x in sorted((x for x in catalogo if x["id"] in uso), key=lambda y: (orden[uso[y["id"]][0]], y["tipo"])):
            items.append('<a class="t-usada %s" href="%s#tarjeta-%s"><span class="sub">%s</span> %s '
                         '<span class="sub">· %s</span></a>' % (
                             e(uso[x["id"]][0]), e(_url_tarjetas(t_raw, ver=x["id"])), e(x["id"]),
                             e(TIPOS[x["tipo"]]), e(x["titulo"]), e(uso[x["id"]][1])))
        partes.append('<h2>Tarjetas que usa esta serie</h2><div class="usadas">%s</div>' % "".join(items))
    return "".join(partes)


CSS = """
.principal{display:block;text-decoration:none;color:inherit;background:linear-gradient(135deg,var(--calido),var(--tarjeta));
border:1px solid var(--linea);border-left:6px solid var(--acento);border-radius:14px;padding:18px 20px;margin:14px 0}
.principal:hover{border-color:var(--acento)}
.p-tit{display:block;font-size:22px;font-weight:700;color:var(--acento)}.p-sub{color:var(--suave)}
.atajos{margin:4px 0 8px}
.usadas{display:flex;flex-direction:column;gap:6px}
.t-usada{display:block;background:var(--tarjeta);border:1px solid var(--linea);border-radius:10px;padding:8px 12px;
text-decoration:none;color:var(--texto)}
.t-usada.nombra{border-left:5px solid var(--acento)}.t-usada.parece{border-left:5px solid var(--aviso)}
.t-usada.base{border-left:5px solid var(--linea)}
.resumen{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}
.dato{background:var(--tarjeta);border:1px solid var(--linea);border-radius:999px;padding:4px 12px}
.indice{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 4px}
.indice a{min-width:34px;text-align:center;padding:4px 8px;border-radius:8px;background:var(--tarjeta);
border:1px solid var(--linea);text-decoration:none}
.escalon{margin:26px 0 10px;padding:10px 14px;border-radius:10px;background:var(--calido)}
.escalon h2{margin:0;font-size:18px}.escalon p{margin:4px 0 0;color:var(--suave)}
.tablero{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:14px}
.cap{background:var(--tarjeta);border:1px solid var(--linea);border-radius:14px;overflow:hidden;
display:flex;flex-direction:column;scroll-margin-top:12px}
.cap .foto{width:100%;aspect-ratio:4/5;object-fit:cover;object-position:50% 25%;display:block;
border-bottom:1px solid var(--linea)}
.cap-cuerpo{padding:12px 16px 14px}
.num{margin:0;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--acento);font-weight:700}
.cap h3,.cachetada h3{margin:2px 0 8px;font-size:19px}
.beats dt{font-weight:700;color:var(--texto);font-size:14px;margin-top:8px}
.beats dd{font-size:15px}
.beats dt.clave{color:var(--acento)}
.beats dd.clave{background:var(--calido);border-radius:6px;padding:4px 8px;margin-top:2px}
.prod{display:flex;flex-wrap:wrap;gap:4px;margin-top:12px}
.chip{display:inline-block;font-size:12px;border-radius:999px;padding:2px 9px;border:1px solid var(--linea);
background:var(--fondo);color:var(--suave)}
.chip.ok{color:var(--ok);border-color:var(--ok)}.chip.falta{opacity:.75}
.chip.serie{color:var(--acento);border-color:var(--acento);font-weight:600}
.chip.tipo{color:var(--texto)}
.abrir{margin:10px 0 0;font-weight:600}
.leyenda{color:var(--suave);font-size:14px;display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin:8px 0}
.leyenda .punto{position:static;transform:none;display:inline-block}
.desliza{overflow-x:auto}
.linea-tiempo{position:relative}
.eje{display:grid;grid-template-columns:repeat(var(--n),1fr);text-align:center;font-size:13px;color:var(--suave);
border-bottom:1px solid var(--linea);padding-bottom:4px;margin-bottom:4px}
.hilo{padding:6px 0 10px;border-bottom:1px dashed var(--linea)}
.hilo p{margin:0 0 6px;font-size:15px}
.pista{position:relative;height:22px;background:repeating-linear-gradient(to right,transparent 0,
transparent calc(100% / var(--n) - 1px),var(--linea) calc(100% / var(--n) - 1px),var(--linea) calc(100% / var(--n)))}
.tramo{position:absolute;top:9px;height:4px;border-radius:2px;background:var(--acento);opacity:.55}
.punto{position:absolute;top:4px;width:14px;height:14px;border-radius:50%;transform:translateX(-50%);
box-sizing:border-box}
.punto.siembra{background:var(--tarjeta);border:3px solid var(--acento)}
.punto.cosecha{background:var(--acento);border:3px solid var(--acento)}
.punto.ambos{background:radial-gradient(circle,var(--acento) 35%,var(--tarjeta) 40%);border:3px solid var(--acento)}
.aviso-lectura{background:var(--calido);border-radius:10px;padding:10px 14px}
.grande{font-size:18px;margin:0 0 10px}
.ritmo{display:flex;flex-wrap:wrap;gap:4px}
.cuadro{display:inline-flex;align-items:center;justify-content:center;min-width:32px;height:32px;border-radius:6px;
font-size:13px;font-weight:700;text-decoration:none;color:var(--tarjeta)}
.leyenda .cuadro{min-width:14px;height:14px}
.cuadro.si{background:var(--ok)}.cuadro.privado{background:var(--aviso)}.cuadro.no{background:var(--suave)}
.cuadro.falta{background:var(--no)}
.etiqueta.si{color:var(--ok)}.etiqueta.privado{color:var(--aviso)}.etiqueta.no{color:var(--suave)}
.etiqueta.falta{color:var(--no)}
.cachetada blockquote{margin:10px 0 0;padding:6px 10px;border-left:3px solid var(--acento);color:var(--suave);
font-size:15px}
.aviso{color:var(--no);margin:8px 0 0;font-weight:600}
.filtros{display:flex;flex-direction:column;gap:6px;margin:10px 0 6px}
.filtros div{display:flex;flex-wrap:wrap;align-items:center;gap:6px}
.filtros .sub{min-width:64px;margin:0}
.filtro{padding:3px 11px;border-radius:999px;border:1px solid var(--linea);background:var(--tarjeta);
text-decoration:none;font-size:14px}
.filtro.activo{background:var(--acento);border-color:var(--acento);color:var(--tarjeta)}
.ficha-t summary{cursor:pointer;list-style:none;display:flex;flex-direction:column;gap:4px}
.ficha-t summary::-webkit-details-marker{display:none}
.t-tit{font-weight:700;font-size:17px}.t-tit::before{content:"▸ ";color:var(--acento)}
.ficha-t[open] .t-tit::before{content:"▾ "}
.chips{display:flex;flex-wrap:wrap;gap:4px}.t-res{color:var(--suave);font-size:14px}
.ficha-t[open] .t-res{display:none}
.md{margin-top:10px;border-top:1px solid var(--linea);padding-top:6px}
.md h3,.md h4,.md h5{margin:16px 0 6px}.md ul,.md ol{padding-left:22px}
.md blockquote{margin:8px 0;padding:4px 12px;border-left:3px solid var(--linea);color:var(--suave)}
.md code{background:var(--codigo);padding:1px 5px;border-radius:4px;font-size:.92em}
.md .bloque{background:var(--codigo);padding:10px;border-radius:8px;white-space:pre-wrap;font-size:14px}
.enlace{text-decoration:underline dotted}
nav a[aria-current]{font-weight:700;text-decoration:none}
"""
