"""Biblioteca de lectura de proyectos Culebrón Latino.

Parsers tolerantes: nunca se caen por formato imperfecto; lo que no
entienden lo devuelven como advertencias {'linea', 'mensaje'}.
Solo biblioteca estándar, sin red ni subprocesos. Python 3.9+.
El formato canónico está en ../referencias/formatos.md.
"""
from __future__ import annotations

import os
import re
import unicodedata

# Valores por defecto
VELOCIDAD_HABLA = 2.5        # palabras por segundo
SEGUNDOS_POR_ACCION = 2.0    # segundos por párrafo de acción
DURACION_OBJETIVO = 75.0     # segundos por capítulo
DURACION_MIN = 60.0
DURACION_MAX = 90.0
TOLERANCIA = 0.15            # margen cuando el objetivo es un solo número
PLANO_MIN = 1.5
PLANO_MAX = 5.0

MARCAS_CONOCIDAS = (
    "VOZ EN OFF", "FUERA DE CUADRO", "SONIDO",
    "TEXTO EN PANTALLA", "CONTINUIDAD", "TRANSICIÓN",
)
MARCAS_DE_VOZ = ("VOZ EN OFF", "FUERA DE CUADRO")
# variantes frecuentes que se aceptan con advertencia
_ALIAS_MARCAS = {
    "vo": "VOZ EN OFF", "v.o.": "VOZ EN OFF", "v.o": "VOZ EN OFF", "off": "VOZ EN OFF",
    "voz off": "VOZ EN OFF", "voz en off": "VOZ EN OFF",
    "os": "FUERA DE CUADRO", "o.s.": "FUERA DE CUADRO", "fuera de campo": "FUERA DE CUADRO",
    "fuera de cuadro": "FUERA DE CUADRO", "sonido": "SONIDO", "texto en pantalla": "TEXTO EN PANTALLA",
    "texto": "TEXTO EN PANTALLA", "continuidad": "CONTINUIDAD", "transicion": "TRANSICIÓN",
}

RE_ID_ESCENA = re.compile(r"^EP(\d{2,})-E(\d{2,})$")
RE_ID_PLANO = re.compile(r"^P(\d{2,})-(\d{2,})$")
RE_ID_CAPITULO = re.compile(r"^EP(\d+)$", re.I)
RE_MODELO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,80}$")   # ID de modelo de un proveedor


# ---------------------------------------------------------------- utilidades

def normalizar(texto: str) -> str:
    """Minúsculas, sin tildes y con espacios simples."""
    texto = unicodedata.normalize("NFKD", texto or "")
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", texto).strip().lower()


def _clave(texto: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", normalizar(texto)).strip("_")


def _adv(lista: list, linea, mensaje: str) -> None:
    lista.append({"linea": linea, "mensaje": mensaje})


def _leer_texto(ruta: str, advertencias: list):
    """Devuelve el texto del archivo o None (con advertencia) si no se puede leer."""
    if not ruta or not os.path.isfile(ruta):
        _adv(advertencias, None, "No existe el archivo %s." % ruta)
        return None
    try:
        with open(ruta, "rb") as f:
            datos = f.read()
    except OSError as e:
        _adv(advertencias, None, "No se pudo leer %s: %s." % (ruta, e))
        return None
    texto = datos.decode("utf-8", errors="replace")
    if "�" in texto:
        _adv(advertencias, None, "El archivo tiene caracteres que no son UTF-8; se reemplazaron.")
    return texto.lstrip("﻿").replace("\r\n", "\n").replace("\r", "\n")


def _sin_comentarios(texto: str):
    """Lista de (n° de línea, texto) sin comentarios HTML, conservando la numeración."""
    salida, dentro = [], False
    for n, linea in enumerate(texto.split("\n"), 1):
        resultado = ""
        resto = linea
        while resto:
            if dentro:
                fin = resto.find("-->")
                if fin < 0:
                    resto = ""
                else:
                    resto = resto[fin + 3:]
                    dentro = False
            else:
                ini = resto.find("<!--")
                if ini < 0:
                    resultado += resto
                    resto = ""
                else:
                    resultado += resto[:ini]
                    resto = resto[ini + 4:]
                    dentro = True
        salida.append((n, resultado.rstrip()))
    return salida


def _es_cerca(linea: str):
    m = re.match(r"^\s*(`{3,}|~{3,})", linea)
    return m.group(1) if m else None


def numero(texto):
    """Primer número del texto ('1,5 s' -> 1.5) o None."""
    m = re.search(r"\d+(?:[.,]\d+)?", texto or "")
    return float(m.group(0).replace(",", ".")) if m else None


def contar_palabras(texto: str) -> int:
    return len(re.findall(r"[^\W_]+(?:['’-][^\W_]+)*", texto or ""))


def _segmentos(valor: str):
    """Divide 'A: x · B: y' en segmentos por el separador ' · '."""
    return [s.strip() for s in re.split(r"\s+·\s+", valor) if s.strip()]


def _campo(segmento: str):
    m = re.match(r"^\*{0,2}([^:*`]{1,40}?)\*{0,2}\s*:\s*(.*)$", segmento)
    if not m:
        return None, segmento
    return _clave(m.group(1)), m.group(2).strip()


def _limpiar_frase(valor: str) -> str:
    valor = (valor or "").strip()
    m = re.match(r"^`+(.*?)`+\.?$", valor)
    if m:
        valor = m.group(1)
    return valor.strip().strip("«»\"“”").strip()


def _ruta(raiz: str, *partes) -> str:
    return os.path.join(raiz, *partes)


# ---------------------------------------------------------------- serie.md

_ALIAS_SERIE = {
    "titulo": "titulo", "nombre": "titulo", "nombre_de_la_serie": "titulo",
    "formato": "formato", "pais": "pais", "tono": "tono", "epoca": "epoca",
    "modelo_de_video": "modelo_video", "modelo_video": "modelo_video",
    "modelo_de_imagen": "modelo_imagen", "modelo_imagen": "modelo_imagen",
    "velocidad_de_habla": "velocidad_habla", "velocidad_habla": "velocidad_habla",
    "palabras_por_segundo": "velocidad_habla",
    "duracion_objetivo": "duracion_objetivo", "duracion": "duracion_objetivo",
    "duracion_del_capitulo": "duracion_objetivo", "duracion_por_capitulo": "duracion_objetivo",
    "duracion_de_capitulo": "duracion_objetivo",
    "segundos_por_accion": "segundos_por_accion", "segundos_por_parrafo_de_accion": "segundos_por_accion",
    "reglas_propias": "reglas", "reglas": "reglas", "reglas_del_proyecto": "reglas",
}


def _ruta_serie(raiz: str) -> str:
    if os.path.isdir(raiz):
        return _ruta(raiz, "serie.md")
    return raiz


def cargar_serie(raiz) -> dict:
    """Lee serie.md (raiz puede ser la carpeta de la serie o la ruta del archivo)."""
    ruta = _ruta_serie(str(raiz))
    adv: list = []
    serie = {
        "ruta": ruta, "existe": os.path.isfile(ruta), "titulo": None,
        "velocidad_habla": VELOCIDAD_HABLA, "duracion_objetivo": DURACION_OBJETIVO,
        "duracion_min": DURACION_MIN, "duracion_max": DURACION_MAX,
        "segundos_por_accion": SEGUNDOS_POR_ACCION, "advertencias": adv,
    }
    if not serie["existe"]:
        _adv(adv, None, "No hay serie.md; se usan valores por defecto.")
        return serie
    texto = _leer_texto(ruta, adv)
    if texto is None:
        return serie
    lista_actual = None
    for n, linea in _sin_comentarios(texto):
        if not linea.strip():
            continue
        m = re.match(r"^#\s+(.+)$", linea)
        if m and serie["titulo"] is None:
            serie["titulo"] = m.group(1).strip()
            continue
        mh = re.match(r"^#{2,6}\s+(.+)$", linea.strip())
        if mh:
            # «## Reglas propias» abre una lista
            lista_actual = _ALIAS_SERIE.get(_clave(mh.group(1)), _clave(mh.group(1)))
            if not isinstance(serie.get(lista_actual), list):
                serie[lista_actual] = []
            continue
        sangria = len(linea) - len(linea.lstrip())
        cuerpo = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", linea)
        es_item = cuerpo != linea
        clave, valor = _campo(cuerpo)
        if clave and (sangria == 0 or lista_actual is None):
            clave = _ALIAS_SERIE.get(clave, clave)
            if valor:
                serie[clave] = valor
                lista_actual = None
            else:
                serie[clave] = []
                lista_actual = clave
            continue
        if lista_actual and es_item:
            serie[lista_actual].append(cuerpo.strip())
        elif lista_actual and isinstance(serie.get(lista_actual), list):
            serie[lista_actual].append(cuerpo.strip())
        else:
            _adv(adv, n, "Línea de serie.md sin formato «Clave: valor»: «%s»." % linea.strip()[:60])

    # velocidad de habla
    v = serie.get("velocidad_habla")
    if isinstance(v, str):
        num = numero(v)
        if num is None or not (0.5 <= num <= 6):
            _adv(adv, None, "Velocidad de habla «%s» no válida; se usa %s palabras/s." % (v, VELOCIDAD_HABLA))
            num = VELOCIDAD_HABLA
        serie["velocidad_habla"] = num
    s = serie.get("segundos_por_accion")
    if isinstance(s, str):
        num = numero(s)
        if num is None or not (0 <= num <= 15):
            _adv(adv, None, "Segundos por acción «%s» no válidos; se usa %s." % (s, SEGUNDOS_POR_ACCION))
            num = SEGUNDOS_POR_ACCION
        serie["segundos_por_accion"] = num
    d = serie.get("duracion_objetivo")
    if isinstance(d, str):
        nums = [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", d)]
        if "min" in normalizar(d) and "seg" not in normalizar(d) and nums:
            nums = [x * 60 for x in nums]
        if len(nums) >= 2 and nums[0] < nums[1]:
            serie["duracion_min"], serie["duracion_max"] = nums[0], nums[1]
            serie["duracion_objetivo"] = (nums[0] + nums[1]) / 2
        elif nums and nums[0] > 0:
            serie["duracion_objetivo"] = nums[0]
            serie["duracion_min"] = round(nums[0] * (1 - TOLERANCIA), 1)
            serie["duracion_max"] = round(nums[0] * (1 + TOLERANCIA), 1)
        else:
            _adv(adv, None, "Duración objetivo «%s» no válida; se usa %s s." % (d, DURACION_OBJETIVO))
            serie["duracion_objetivo"] = DURACION_OBJETIVO
    elif isinstance(d, list):
        serie["duracion_objetivo"] = DURACION_OBJETIVO
    return serie


def rango_objetivo(serie: dict = None, objetivo=None):
    """(mínimo, máximo, objetivo) en segundos. --objetivo manda sobre serie.md."""
    if objetivo:
        o = float(objetivo)
        return round(o * (1 - TOLERANCIA), 1), round(o * (1 + TOLERANCIA), 1), o
    if serie:
        return serie.get("duracion_min", DURACION_MIN), serie.get("duracion_max", DURACION_MAX), \
            serie.get("duracion_objetivo", DURACION_OBJETIVO)
    return DURACION_MIN, DURACION_MAX, DURACION_OBJETIVO


def listar_capitulos(raiz) -> list:
    carpeta = _ruta(str(raiz), "capitulos")
    if not os.path.isdir(carpeta):
        return []
    caps = [d for d in os.listdir(carpeta)
            if RE_ID_CAPITULO.match(d) and os.path.isdir(_ruta(carpeta, d))]
    return sorted(caps, key=lambda d: (int(RE_ID_CAPITULO.match(d).group(1)), d))


# ---------------------------------------------------------------- guion.md

_RE_ENCABEZADO = re.compile(r"^(#{1,6})\s+(.*)$")
_RE_ID_ESCENA_LAXO = re.compile(r"^(?:EP(\d+)[-_ ]?)?(?:E|ESC)\s*(\d+)$", re.I)
_RE_INT_EXT = re.compile(r"^(INT\.?\s*/\s*EXT\.?|EXT\.?\s*/\s*INT\.?|INT\.?|EXT\.?)(?=\s|·|$)", re.I)
_RE_DIALOGO = re.compile(
    r"^(?P<nombre>[^\W\d_][^:()\[\]]{0,39}?)\s*(?:\((?P<acot>[^)]*)\))?\s*:\s*(?P<texto>.*\S.*)$")
_RE_MARCA = re.compile(r"^\[(?P<marca>[^\]]+)\]\s*(?P<resto>.*)$")


def _dialogo(texto: str):
    limpio = texto.replace("**", "").replace("__", "").strip()
    m = _RE_DIALOGO.match(limpio)
    if not m:
        return None
    nombre = m.group("nombre").strip()
    if nombre != nombre.upper() or not re.search(r"[^\W\d_]", nombre):
        return None
    return nombre, (m.group("acot") or "").strip() or None, m.group("texto").strip()


def canonizar_marca(marca: str):
    """(marca canónica, conocida?, era_alias?)"""
    m = re.sub(r"\s+", " ", marca.strip()).upper()
    if m in MARCAS_CONOCIDAS:
        return m, True, False
    alias = _ALIAS_MARCAS.get(normalizar(marca))
    if alias:
        return alias, True, True
    return m, False, False


def _id_escena(crudo: str, ep_por_defecto=None):
    """Normaliza 'EP01-E03', 'ESC03', 'E3' a 'EP01-E03'. Devuelve (id, canonico?)."""
    crudo = crudo.strip().rstrip(".:")
    if RE_ID_ESCENA.match(crudo):
        return crudo, True
    m = _RE_ID_ESCENA_LAXO.match(crudo)
    if not m:
        return None, False
    ep = m.group(1) or ep_por_defecto
    if ep is None:
        return "E%02d" % int(m.group(2)), False
    return "EP%02d-E%02d" % (int(ep), int(m.group(2))), False


def leer_guion(ruta) -> dict:
    adv: list = []
    res = {"ruta": str(ruta), "titulo": None, "id_capitulo": None, "escenas": [], "advertencias": adv}
    texto = _leer_texto(str(ruta), adv)
    if texto is None:
        return res
    escena = None
    cerca = None
    previa_accion = None
    ep = None
    m_ep = re.search(r"EP(\d+)", os.path.basename(os.path.dirname(os.path.abspath(str(ruta)))), re.I)
    if m_ep:
        ep = m_ep.group(1)
    for n, linea in _sin_comentarios(texto):
        if cerca:
            if linea.strip().startswith(cerca):
                cerca = None
            continue
        c = _es_cerca(linea)
        if c:
            cerca = c
            _adv(adv, n, "Bloque de código dentro del guion; no se cuenta.")
            continue
        t = linea.strip()
        if not t:
            previa_accion = None
            continue
        h = _RE_ENCABEZADO.match(t)
        if h:
            previa_accion = None
            nivel, contenido = len(h.group(1)), h.group(2).strip()
            if nivel == 1:
                if res["titulo"] is None:
                    res["titulo"] = contenido
                    m = re.match(r"^(EP\d+)\b\s*[·:\-—]?\s*(.*)$", contenido, re.I)
                    if m:
                        res["id_capitulo"] = m.group(1).upper()
                        ep = ep or m.group(1)[2:]
                else:
                    _adv(adv, n, "Hay más de un título «# …»; se usa el primero.")
                continue
            if nivel == 2:
                partes = contenido.split(None, 1)
                crudo = partes[0] if partes else ""
                ident, canonico = _id_escena(crudo, ep)
                if ident is None:
                    _adv(adv, n, "Encabezado «%s» no parece una escena (se espera «## EP01-E01 INT. · Lugar · Momento»)." % contenido[:60])
                    continue
                if not canonico:
                    _adv(adv, n, "ID de escena «%s» no canónico; se lee como %s." % (crudo, ident))
                resto = partes[1].strip() if len(partes) > 1 else ""
                resto = resto.lstrip("·").strip()
                int_ext = None
                mi = _RE_INT_EXT.match(resto)
                if mi:
                    int_ext = re.sub(r"\s+", "", mi.group(1)).upper()
                    if not int_ext.endswith("."):
                        int_ext += "."
                    int_ext = int_ext.replace("INT/", "INT./").replace("EXT/", "EXT./").replace("..", ".")
                    resto = resto[mi.end():].strip()
                trozos = [p.strip() for p in resto.split("·") if p.strip()]
                lugar = trozos[0] if trozos else None
                momento = " · ".join(trozos[1:]) if len(trozos) > 1 else None
                if int_ext is None:
                    _adv(adv, n, "Escena %s sin INT./EXT." % ident)
                if not lugar:
                    _adv(adv, n, "Escena %s sin lugar." % ident)
                if not momento:
                    _adv(adv, n, "Escena %s sin momento (Día, Noche…)." % ident)
                escena = {"id": ident, "id_original": crudo, "int_ext": int_ext, "lugar": lugar,
                          "momento": momento, "linea": n, "lineas": []}
                res["escenas"].append(escena)
                continue
            _adv(adv, n, "Subtítulo «%s» ignorado." % contenido[:60])
            continue
        if escena is None:
            _adv(adv, n, "Texto fuera de una escena: «%s»." % t[:60])
            continue
        mm = _RE_MARCA.match(t)
        if mm:
            previa_accion = None
            marca, conocida, alias = canonizar_marca(mm.group("marca"))
            resto = mm.group("resto").strip()
            if alias:
                _adv(adv, n, "Marca «[%s]» se lee como [%s]." % (mm.group("marca"), marca))
            if not conocida:
                _adv(adv, n, "Marca desconocida «[%s]»." % mm.group("marca"))
            if conocida and marca in MARCAS_DE_VOZ:
                d = _dialogo(resto)
                if d:
                    escena["lineas"].append({"tipo": "dialogo", "personaje": d[0], "acotacion": d[1],
                                             "texto": d[2], "marca": marca, "linea": n})
                else:
                    _adv(adv, n, "[%s] sin «PERSONAJE: texto»." % marca)
                    escena["lineas"].append({"tipo": "dialogo", "personaje": None, "acotacion": None,
                                             "texto": resto, "marca": marca, "linea": n})
                continue
            escena["lineas"].append({"tipo": "marca", "personaje": None, "acotacion": None,
                                     "texto": resto, "marca": marca, "linea": n,
                                     "desconocida": not conocida})
            continue
        d = _dialogo(t)
        if d:
            previa_accion = None
            escena["lineas"].append({"tipo": "dialogo", "personaje": d[0], "acotacion": d[1],
                                     "texto": d[2], "marca": None, "linea": n})
            continue
        if previa_accion is not None:
            previa_accion["texto"] += " " + t
            continue
        previa_accion = {"tipo": "accion", "personaje": None, "acotacion": None,
                         "texto": t, "marca": None, "linea": n}
        escena["lineas"].append(previa_accion)
    if cerca:
        _adv(adv, None, "Bloque de código sin cerrar.")
    if not res["escenas"]:
        _adv(adv, None, "El guion no tiene escenas «## EPxx-Eyy …».")
    return res


# ---------------------------------------------------------------- bloques por plano

_CAMPOS_PLANO = {
    "escena": "escena", "duracion": "duracion", "tamano": "tamano", "tamano_de_plano": "tamano",
    "tamano_del_plano": "tamano", "plano": "tamano", "angulo": "angulo", "movimiento": "movimiento",
    "camara": "movimiento", "accion": "accion", "accion_con_fin": "accion", "luz": "luz",
    "continuidad": "continuidad", "sonido": "sonido", "personajes": "personajes",
    "personaje": "personajes", "en_cuadro": "en_cuadro", "lugar": "lugar",
}
_CAMPOS_PROMPT = {
    "modo": "modo", "duracion": "duracion", "audio": "audio", "modelo": "modelo",
    "referencias": "referencias", "referencia": "referencias", "negativos": "negativos",
    "negativo": "negativos", "prompt_negativo": "negativos", "proveedor": "proveedor",
}
_RE_ID_PLANO_LAXO = re.compile(r"^P\s*(\d+)\s*[-_.]\s*(\d+)$", re.I)


def _id_plano(crudo: str):
    crudo = crudo.strip().rstrip(".:")
    if RE_ID_PLANO.match(crudo):
        return crudo
    m = _RE_ID_PLANO_LAXO.match(crudo)
    return "P%02d-%02d" % (int(m.group(1)), int(m.group(2))) if m else None


def _bloques(texto: str, campos: dict, adv: list, con_secciones: bool):
    """Recorre bloques «## ID · Título» con viñetas «- Campo: valor» (y secciones ### con cercas)."""
    bloques = []
    actual = None
    ultimo = None
    seccion = None
    cerca = None
    for n, linea in _sin_comentarios(texto):
        if cerca is not None:
            if linea.strip().startswith(cerca[0]):
                if actual is not None and cerca[1]:
                    actual["_secciones"].setdefault(cerca[1], []).append("\n".join(cerca[2]).strip())
                cerca = None
            else:
                cerca[2].append(linea)
            continue
        c = _es_cerca(linea)
        if c:
            cerca = (c, seccion if actual is not None else None, [])
            continue
        t = linea.strip()
        if not t:
            continue
        h = _RE_ENCABEZADO.match(t)
        if h:
            nivel, contenido = len(h.group(1)), h.group(2).strip()
            if nivel <= 2:
                seccion = None
                ultimo = None
                partes = re.split(r"\s+·\s+|\s+[-—]\s+", contenido, maxsplit=1)
                crudo = partes[0].strip()
                ident = _id_plano(crudo) if nivel == 2 else None
                if ident is None:
                    actual = None  # sección ajena (título, cierre, dudas…)
                    continue
                actual = {"id": crudo if RE_ID_PLANO.match(crudo) else ident, "id_original": crudo,
                          "titulo": partes[1].strip() if len(partes) > 1 else None, "linea": n,
                          "_campos": {}, "_lineas": {}, "_secciones": {}, "otros": {}}
                if crudo != ident:
                    _adv(adv, n, "ID de plano «%s» no canónico; se lee como %s." % (crudo, ident))
                    actual["id"] = ident
                bloques.append(actual)
                continue
            if actual is not None and con_secciones:
                seccion = normalizar(contenido)
                ultimo = None
            continue
        if actual is None:
            continue
        if con_secciones and seccion is not None and not re.match(r"^[-*+]\s", t):
            actual["_secciones"].setdefault(seccion, []).append(t)
            continue
        cuerpo = re.sub(r"^[-*+]\s+", "", t)
        es_item = cuerpo != t
        if not es_item:
            if ultimo:
                actual["_campos"][ultimo] += " " + t
            continue
        for i, seg in enumerate(_segmentos(cuerpo)):
            clave, valor = _campo(seg)
            nombre = campos.get(clave) if clave else None
            if nombre:
                if nombre in actual["_campos"]:
                    _adv(adv, n, "Campo «%s» repetido en %s; se usa el último." % (nombre, actual["id"]))
                actual["_campos"][nombre] = valor
                actual["_lineas"][nombre] = n
                ultimo = nombre
            elif i > 0 and ultimo:
                actual["_campos"][ultimo] += " · " + seg
            elif clave:
                actual["otros"][clave] = valor
                ultimo = None
            else:
                actual["otros"].setdefault("notas", []).append(seg)
    if cerca is not None:
        _adv(adv, None, "Bloque de código sin cerrar.")
    return bloques


_RE_PERSONA = re.compile(r"[A-ZÁÉÍÓÚÑÜ][\wáéíóúñü'’.-]*(?:\s+[A-ZÁÉÍÓÚÑÜ][\wáéíóúñü'’.-]*)*")


def _nombres(texto: str) -> list:
    nombres = []
    for parte in re.split(r",|;|\+|\s+y\s+|\s+e\s+", texto or ""):
        m = _RE_PERSONA.match(parte.strip())
        if m:
            nombre = m.group(0).strip().rstrip(".")
            if nombre and nombre not in nombres:
                nombres.append(nombre)
    return nombres


_NINGUNO = ("", "ninguno", "ninguna", "nadie", "-", "—")
_RE_SOLO = re.compile(r"\(\s*solo\s+([^)]*)\)", re.I)
_RE_PARTE = re.compile(r"^(?P<parte>[a-záéíóúñü][^,;]*?)\s+(?:de\s+la|del|de)\s+(?P<nombres>.+)$")


def _anotar_parte(partes: list, parte: str, nombre: str) -> None:
    item = {"personaje": nombre, "parte": parte}
    if nombre and item not in partes:
        partes.append(item)


def _leer_personajes(valor: str):
    """'Elías, Aurora (solo manos)' -> (['Elías'], [{'personaje': 'Aurora', 'parte': 'manos'}])."""
    completos, partes = [], []
    for trozo in re.split(r",|;|\+", valor or ""):
        trozo = trozo.strip().rstrip(".")
        if normalizar(trozo) in _NINGUNO:
            continue
        m = _RE_SOLO.search(trozo)
        if m:
            for nombre in _nombres(trozo[:m.start()]):
                _anotar_parte(partes, m.group(1).strip(), nombre)
            continue
        for nombre in _nombres(trozo):
            if nombre not in completos:
                completos.append(nombre)
    return completos, partes


def _leer_en_cuadro(valor: str):
    """'manos de Elías, mano del niño, Aurora' -> personajes con cara y partes del cuerpo."""
    completos, partes = [], []
    for trozo in re.split(r",|;|\+", valor or ""):
        trozo = trozo.strip().rstrip(".")
        if normalizar(trozo) in _NINGUNO:
            continue
        m = _RE_PARTE.match(trozo)
        if m and not _RE_SOLO.search(trozo):
            for nombre in re.split(r"\s+y\s+|\s+e\s+", m.group("nombres")):
                nombre = re.sub(r"^(?:el|la|los|las)\s+", "", nombre.strip(), flags=re.I)
                _anotar_parte(partes, m.group("parte").strip(), nombre)
            continue
        c, p = _leer_personajes(trozo)
        completos += [x for x in c if x not in completos]
        for x in p:
            _anotar_parte(partes, x["parte"], x["personaje"])
    return completos, partes


def leer_storyboard(ruta) -> dict:
    adv: list = []
    res = {"ruta": str(ruta), "planos": [], "advertencias": adv}
    texto = _leer_texto(str(ruta), adv)
    if texto is None:
        return res
    for b in _bloques(texto, _CAMPOS_PLANO, adv, con_secciones=False):
        c = b["_campos"]
        mp = RE_ID_PLANO.match(b["id"])
        ep = mp.group(1) if mp else None
        plano = {"id": b["id"], "id_original": b["id_original"], "titulo": b["titulo"], "linea": b["linea"],
                 "escena": None, "escena_original": None, "duracion": None, "tamano": c.get("tamano"),
                 "angulo": c.get("angulo"), "movimiento": c.get("movimiento"), "accion": c.get("accion"),
                 "luz": c.get("luz"), "continuidad": c.get("continuidad"), "sonido": c.get("sonido"),
                 "personajes": [], "partes": [], "personajes_fuente": None, "lugar": c.get("lugar"),
                 "lineas_campos": b["_lineas"], "otros": b["otros"]}
        esc = c.get("escena")
        if esc:
            trozos = [p.strip() for p in esc.split("·")]
            primera = trozos[0].split(None, 1)
            ident, canonico = _id_escena(primera[0] if primera else "", ep)
            if ident:
                plano["escena"] = ident
                plano["escena_original"] = primera[0]
                resto = " · ".join(([primera[1]] if len(primera) > 1 else []) + trozos[1:]).strip()
                if not plano["lugar"] and resto:
                    plano["lugar"] = resto
            else:
                _adv(adv, b["_lineas"].get("escena", b["linea"]),
                     "En %s no se reconoce la escena «%s»." % (b["id"], esc[:40]))
        else:
            _adv(adv, b["linea"], "%s no tiene «Escena:»." % b["id"])
        if c.get("duracion"):
            plano["duracion"] = numero(c["duracion"])
            if plano["duracion"] is None:
                _adv(adv, b["_lineas"].get("duracion"), "Duración ilegible en %s: «%s»." % (b["id"], c["duracion"]))
        else:
            _adv(adv, b["linea"], "%s no tiene «Duración:»." % b["id"])
        if c.get("personajes") is not None or c.get("en_cuadro") is not None:
            completos, partes = _leer_personajes(c.get("personajes") or "")
            ec_completos, ec_partes = _leer_en_cuadro(c.get("en_cuadro") or "")
            plano["personajes"] = completos + [x for x in ec_completos if x not in completos]
            for x in partes + ec_partes:
                _anotar_parte(plano["partes"], x["parte"], x["personaje"])
            plano["personajes_fuente"] = "campo"
        elif c.get("continuidad"):
            nombres = []
            for m in re.finditer(r"\bPersonajes?\b\s*:?\s*([^+;.\n]+)", c["continuidad"]):
                for nombre in _nombres(m.group(1)):
                    if nombre not in nombres:
                        nombres.append(nombre)
            plano["personajes"] = nombres
            plano["personajes_fuente"] = "continuidad"
        res["planos"].append(plano)
    if not res["planos"]:
        _adv(adv, None, "El storyboard no tiene planos «## P01-01 · Título».")
    return res


def _seccion(secciones: dict, *prefijos):
    for nombre, textos in secciones.items():
        if any(nombre.startswith(p) for p in prefijos):
            return "\n".join(x for x in textos if x).strip() or None
    return None


PROVEEDORES = ("seedance", "kling-api", "kling-mcp")


def _proveedor(valor):
    """'Kling API' -> 'kling-api'; None si no hay valor; el texto tal cual si no se reconoce."""
    if not valor or not valor.strip():
        return None
    v = re.sub(r"[\s_]+", "-", normalizar(valor).strip("`. "))
    return {"kling": "kling-api", "kling-por-api": "kling-api", "kling-por-mcp": "kling-mcp",
            "byteplus": "seedance"}.get(v, v)


def leer_prompts(ruta) -> dict:
    adv: list = []
    res = {"ruta": str(ruta), "bloques": [], "advertencias": adv}
    texto = _leer_texto(str(ruta), adv)
    if texto is None:
        return res
    for b in _bloques(texto, _CAMPOS_PROMPT, adv, con_secciones=True):
        c = b["_campos"]
        modo = c.get("modo")
        refs = []
        if modo:
            m = re.search(r"\((.*)\)", modo)
            if m:
                interior = re.sub(r"^\s*referencias?\s*:\s*", "", m.group(1), flags=re.I)
                refs = [r.strip() for r in interior.split(",") if r.strip()]
                modo = modo[:m.start()].strip()
        if c.get("referencias"):
            refs += [r.strip() for r in c["referencias"].split(",") if r.strip()]
        s = b["_secciones"]
        bloque = {"id": b["id"], "id_original": b["id_original"], "titulo": b["titulo"], "linea": b["linea"],
                  "modo": modo, "referencias": refs,
                  "cuadro_inicial": _seccion(s, "cuadro", "imagen", "primer", "prompt de imagen", "frame"),
                  "video": _seccion(s, "video", "prompt de video", "movimiento"),
                  "negativos": _seccion(s, "negativ") or c.get("negativos"),
                  "duracion": numero(c.get("duracion")) if c.get("duracion") else None,
                  "audio": c.get("audio"), "modelo": (c.get("modelo") or "").strip() or None,
                  "proveedor": _proveedor(c.get("proveedor")), "proveedor_original": c.get("proveedor"),
                  "otros": b["otros"]}
        if not bloque["cuadro_inicial"] and not bloque["video"]:
            _adv(adv, b["linea"], "%s no tiene «### Cuadro inicial» ni «### Video»." % b["id"])
        res["bloques"].append(bloque)
    if not res["bloques"]:
        _adv(adv, None, "prompts.md no tiene bloques «## P01-01 · Título».")
    return res


# ---------------------------------------------------------------- diseno-visual.md

_TIPOS_FICHA = {"personaje": "personajes", "personajes": "personajes", "vestuario": "vestuarios",
                "vestuarios": "vestuarios", "lugar": "lugares", "lugares": "lugares",
                "objeto": "objetos", "objetos": "objetos"}


def leer_diseno_visual(ruta) -> dict:
    adv: list = []
    res = {"ruta": str(ruta), "general": {}, "personajes": {}, "vestuarios": {}, "lugares": {},
           "objetos": {}, "otros": {}, "advertencias": adv}
    texto = _leer_texto(str(ruta), adv)
    if texto is None:
        return res
    ficha = None
    esperando_frase = False
    cerca = None
    for n, linea in _sin_comentarios(texto):
        if cerca is not None:
            if linea.strip().startswith(cerca[0]):
                if esperando_frase and ficha is not None:
                    ficha[esperando_frase] = " ".join(x.strip() for x in cerca[1] if x.strip())
                    esperando_frase = False
                cerca = None
            else:
                cerca[1].append(linea)
            continue
        c = _es_cerca(linea)
        if c:
            cerca = (c, [])
            continue
        t = linea.strip()
        if not t:
            continue
        h = _RE_ENCABEZADO.match(t)
        if h:
            esperando_frase = False
            if len(h.group(1)) != 2:
                ficha = None if len(h.group(1)) == 1 else ficha
                continue
            contenido = h.group(2).strip()
            partes = re.split(r"\s*·\s*|\s*:\s*", contenido, maxsplit=1)
            tipo = _TIPOS_FICHA.get(_clave(partes[0])) if len(partes) == 2 else None
            nombre = partes[1].strip() if len(partes) == 2 else contenido
            ficha = {"nombre": nombre, "linea": n, "frase_continuidad": None, "frase_manos": None,
                     "rasgos_fijos": None, "voz": None, "alias": [], "campos": {}}
            if tipo is None:
                _adv(adv, n, "Ficha «%s» sin tipo reconocido (Personaje, Vestuario, Lugar, Objeto)." % contenido[:60])
                res["otros"][nombre] = ficha
            else:
                if nombre in res[tipo]:
                    _adv(adv, n, "Ficha repetida: %s · %s." % (partes[0], nombre))
                res[tipo][nombre] = ficha
            continue
        cuerpo = re.sub(r"^[-*+]\s+", "", t)
        clave, valor = _campo(cuerpo)
        if ficha is None:
            if clave:
                res["general"][clave] = valor
            continue
        if esperando_frase and not clave:
            ficha[esperando_frase] = _limpiar_frase(cuerpo)
            esperando_frase = False
            continue
        if not clave:
            continue
        ficha["campos"][clave] = valor
        if clave.startswith("frase_de_continuidad") or clave in ("frase", "candado", "frase_continuidad"):
            ficha["frase_continuidad"] = _limpiar_frase(valor) or None
            esperando_frase = False if valor else "frase_continuidad"
        elif clave.startswith("frase_de_manos") or clave in ("frase_manos", "manos"):
            ficha["frase_manos"] = _limpiar_frase(valor) or None
            esperando_frase = False if valor else "frase_manos"
        elif clave == "rasgos_fijos":
            ficha["rasgos_fijos"] = valor
        elif clave == "voz":
            ficha["voz"] = valor
        elif clave in ("alias", "tambien", "apodo", "apodos"):
            ficha["alias"] = [a.strip() for a in re.split(r",|;", valor) if a.strip()]
    if not any(res[k] for k in ("personajes", "vestuarios", "lugares", "objetos")):
        _adv(adv, None, "diseno-visual.md no tiene fichas «## Personaje · Nombre».")
    for nombre, f in res["personajes"].items():
        if not f["frase_continuidad"]:
            _adv(adv, f["linea"], "Personaje %s sin frase de continuidad." % nombre)
    return res


def candidatos_personaje(nombre: str, personajes: dict) -> list:
    """Fichas que pueden ser 'nombre', en orden de prioridad.

    1. Coincidencia exacta con el nombre de la ficha o con un alias: gana sola.
    2. Si no hay exacta, coincidencia parcial («Valentina» -> «Valentina Rojas») contra el nombre
       y los alias. Si queda más de una ficha, el nombre es ambiguo.
    """
    buscado = normalizar(nombre)
    if not buscado:
        return []
    exactas, parciales = [], []
    tokens_b = set(buscado.split())
    for clave, ficha in personajes.items():
        nombres = [normalizar(n) for n in [clave] + list(ficha.get("alias") or [])]
        if buscado in nombres:
            exactas.append(clave)
        elif any(nn.startswith(buscado + " ") or tokens_b <= set(nn.split()) for nn in nombres):
            parciales.append(clave)
    return exactas or parciales


def resolver_personaje(nombre: str, personajes: dict):
    """Clave de la ficha que corresponde a 'nombre' (VALENTINA -> 'Valentina Rojas') o None (sin ficha o ambiguo)."""
    c = candidatos_personaje(nombre, personajes)
    return c[0] if len(c) == 1 else None


def _sin_signos(texto: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", normalizar(texto)).strip()


def vestuarios_citados(texto: str, vestuarios: dict) -> list:
    """Fichas de vestuario citadas en un texto como «Vestuario Elías ropa de taller»."""
    salida = []
    for m in re.finditer(r"\bVestuarios?\b\s*:?\s*([^+;.(\n]+)", texto or "", re.I):
        citado = _sin_signos(m.group(1))
        if not citado:
            continue
        completas = [k for k in vestuarios if citado.startswith(_sin_signos(k)) or _sin_signos(k).startswith(citado)]
        if not completas:
            duenos = [k for k in vestuarios
                      if citado.startswith(_sin_signos(re.split(r"\s+[—–-]\s+", k)[0]))]
            completas = duenos if len(duenos) == 1 else []
        for k in completas[:1]:
            if k not in salida:
                salida.append(k)
    return salida


# ---------------------------------------------------------------- revisión y duración

def leer_revision(ruta) -> dict:
    adv: list = []
    res = {"ruta": str(ruta), "puntaje": None, "puntaje_num": None, "maximo": None, "veredicto": None,
           "advertencias": adv}
    texto = _leer_texto(str(ruta), adv)
    if texto is None:
        return res
    m = re.search(r"Puntaje(?:\s+total)?\**\s*:?\s*\**\s*(\d+(?:[.,]\d+)?)\s*/\s*(\d+)", texto, re.I) or \
        re.search(r"Total\**\s*\|\s*\**\s*(\d+(?:[.,]\d+)?)\s*/\s*(\d+)", texto, re.I)
    if m:
        res["puntaje_num"] = float(m.group(1).replace(",", "."))
        res["maximo"] = int(m.group(2))
        res["puntaje"] = "%s/%s" % (m.group(1), m.group(2))
    v = re.search(r"Veredicto\**\s*:\s*\**\s*([^\n*]+)", texto, re.I)
    if v:
        res["veredicto"] = v.group(1).strip()
    return res


def estimar_duracion(guion: dict, serie: dict = None, objetivo=None) -> dict:
    """Estimación de segundos de un guion ya leído con leer_guion."""
    serie = serie or {}
    vel = serie.get("velocidad_habla") or VELOCIDAD_HABLA
    spa = serie.get("segundos_por_accion")
    spa = SEGUNDOS_POR_ACCION if spa is None else spa
    minimo, maximo, obj = rango_objetivo(serie if serie else None, objetivo)
    palabras = vo = parrafos = 0
    sin_tiempo: dict = {}
    por_escena = []
    for esc in guion.get("escenas", []):
        p_esc = a_esc = 0
        for ln in esc["lineas"]:
            if ln["tipo"] == "dialogo":
                w = contar_palabras(ln["texto"])
                p_esc += w
                if ln.get("marca") == "VOZ EN OFF":
                    vo += w
            elif ln["tipo"] == "accion":
                a_esc += 1
            else:
                sin_tiempo[ln["marca"]] = sin_tiempo.get(ln["marca"], 0) + 1
        palabras += p_esc
        parrafos += a_esc
        por_escena.append({"id": esc["id"], "palabras": p_esc, "parrafos_accion": a_esc,
                           "segundos": round(p_esc / vel + a_esc * spa, 1)})
    habla = palabras / vel
    accion = parrafos * spa
    total = habla + accion
    estado = "dentro"
    if total > maximo:
        estado = "se_pasa"
    elif total < minimo:
        estado = "falta"
    return {
        "segundos": round(total, 1), "segundos_habla": round(habla, 1), "segundos_accion": round(accion, 1),
        "palabras": palabras, "palabras_voz_en_off": vo,
        "porcentaje_voz_en_off": round(100.0 * vo / palabras, 1) if palabras else 0.0,
        "porcentaje_habla": round(100.0 * habla / total, 1) if total else 0.0,
        "parrafos_accion": parrafos, "marcas_sin_tiempo": sin_tiempo,
        "velocidad_habla": vel, "segundos_por_accion": spa,
        "objetivo": obj, "minimo": minimo, "maximo": maximo, "estado": estado,
        "diferencia": round(total - obj, 1), "por_escena": por_escena,
    }


REVISIONES = {
    # clave: (archivo en capitulos/EPxx/, alternativa en revision/)
    "revision_guion": ("revision-guion.md", "%s-revision-guion.md"),
    "revision": ("revision.md", "%s-revision.md"),
}


def ruta_revision(raiz: str, cap: str, tipo: str = "revision"):
    """Ruta de la revisión del guion ('revision_guion') o de la final ('revision'), o None."""
    archivo, alternativa = REVISIONES[tipo]
    for r in (_ruta(raiz, "capitulos", cap, archivo), _ruta(raiz, "revision", alternativa % cap)):
        if os.path.isfile(r):
            return r
    return None


_ruta_revision = ruta_revision  # nombre antiguo


def siguiente_paso(archivos: dict) -> str:
    """Siguiente etapa de un capítulo según los archivos que tiene."""
    if not archivos.get("guion"):
        return "escribir el guion (culebron-guion)"
    if not archivos.get("storyboard"):
        if not archivos.get("revision_guion"):
            return "revisión del guion (culebron-revision)"
        return "storyboard (culebron-storyboard)"
    if not archivos.get("prompts"):
        return "prompts (culebron-prompts)"
    if not archivos.get("revision"):
        return "revisión final de storyboard y prompts (culebron-revision)"
    return "generación"


def estado_serie(raiz) -> dict:
    """Resumen por capítulo para el panel web y para «¿en qué va la serie?»."""
    raiz = str(raiz)
    serie = cargar_serie(raiz)
    res = {"raiz": os.path.abspath(raiz), "titulo": serie.get("titulo"),
           "archivos": {n.replace("-", "_").replace(".md", ""): os.path.isfile(_ruta(raiz, n))
                        for n in ("serie.md", "biblia.md", "escaleta.md", "diseno-visual.md")},
           "objetivo": {"minimo": serie["duracion_min"], "maximo": serie["duracion_max"],
                        "objetivo": serie["duracion_objetivo"]},
           "capitulos": []}
    for cap in listar_capitulos(raiz):
        base = _ruta(raiz, "capitulos", cap)
        rutas = {k: _ruta(base, k + ".md") for k in ("guion", "storyboard", "prompts")}
        item = {"id": cap, "archivos": {k: os.path.isfile(v) for k, v in rutas.items()},
                "titulo": None, "escenas": 0, "planos": 0, "prompts": 0,
                "duracion_estimada": None, "estado_duracion": None, "duracion_planos": None,
                "revision_guion": None, "revision": None, "advertencias": 0}
        for tipo in REVISIONES:
            rev = ruta_revision(raiz, cap, tipo)
            item["archivos"][tipo] = rev is not None
            if rev:
                r = leer_revision(rev)
                item[tipo] = {k: r[k] for k in ("puntaje", "puntaje_num", "maximo", "veredicto")}
                item[tipo]["ruta"] = os.path.relpath(rev, raiz)
        if item["archivos"]["guion"]:
            g = leer_guion(rutas["guion"])
            item["titulo"] = g["titulo"]
            item["escenas"] = len(g["escenas"])
            d = estimar_duracion(g, serie)
            item["duracion_estimada"] = d["segundos"]
            item["estado_duracion"] = d["estado"]
            item["advertencias"] += len(g["advertencias"])
        if item["archivos"]["storyboard"]:
            s = leer_storyboard(rutas["storyboard"])
            item["planos"] = len(s["planos"])
            item["duracion_planos"] = round(sum(p["duracion"] or 0 for p in s["planos"]), 1)
            item["advertencias"] += len(s["advertencias"])
        if item["archivos"]["prompts"]:
            p = leer_prompts(rutas["prompts"])
            item["prompts"] = len(p["bloques"])
            item["advertencias"] += len(p["advertencias"])
        item["siguiente"] = siguiente_paso(item["archivos"])
        res["capitulos"].append(item)
    caps = res["capitulos"]
    res["resumen"] = {k: sum(1 for c in caps if c["archivos"][k])
                      for k in ("guion", "revision_guion", "storyboard", "prompts", "revision")}
    res["resumen"]["capitulos"] = len(caps)
    return res


# ---------------------------------------------------------------- escaleta.md

RE_CAP_ESCALETA = re.compile(r"^(?:cap(?:[íi]tulo)?|ep(?:isodio)?)\.?\s*0*(\d{1,3})\b\s*[·:.\-—–]?\s*(.*)$", re.I)
RE_CAMPO_ESCALETA = re.compile(r"^([^:()]{2,40}?)\s*(?:\([^)]*\))?\s*:\s*(.*)$")
_CAMPOS_ESCALETA = (("arranque", "arranque"), ("quiere", "quiere"), ("choca", "choca_con"), ("giro", "giro"),
                    ("subidon", "subidon"), ("corte", "corte"), ("queda_asi", "queda_asi"),
                    ("siembra", "siembra_cosecha"), ("cosecha", "siembra_cosecha"), ("pago", "pago"))


def leer_tablas_md(texto: str) -> list:
    """Tablas markdown de un texto: [{"titulo", "encabezados", "filas", "linea"}] (titulo = último ## antes)."""
    tablas, titulo, actual = [], "", None
    for n, linea in enumerate((texto or "").split("\n"), 1):
        s = linea.strip()
        if s.startswith("#"):
            titulo = s.lstrip("#").strip()
        if s.startswith("|") and s.count("|") >= 2:
            celdas = [c.strip() for c in s.strip("|").split("|")]
            if actual is None:
                actual = {"titulo": titulo, "encabezados": celdas, "filas": [], "linea": n}
                tablas.append(actual)
            elif all(re.fullmatch(r":?-{2,}:?", c) for c in celdas if c):
                continue
            else:
                actual["filas"].append(celdas)
        else:
            actual = None
    return tablas


def _numeros_cap(texto: str) -> list:
    return [int(x) for x in re.findall(r"\d+", texto or "")]


def _leer_escalones(texto: str) -> list:
    """«Escalones de temporada: EP01–EP03, ...; EP04–EP06, ...» (en un párrafo o bajo un título)."""
    m = re.search(r"escalones de (?:la )?temporada", normalizar_lineas(texto))
    if not m:
        return []
    resto = texto[m.end():]
    inicio_linea = texto.rfind("\n", 0, m.start()) + 1
    if texto[inicio_linea:m.start()].lstrip().startswith("#"):  # «## Escalones de temporada» + lista
        bloque = re.split(r"\n\s*#", resto, maxsplit=1)[0]
    else:
        bloque = re.split(r"\n\s*\n", resto, maxsplit=1)[0]
    escalones = []
    for trozo in re.split(r";|\n", bloque):
        mm = re.search(r"EP\s*0*(\d{1,3})\s*(?:(?:[–\-—]|a|al)\s*(?:EP\s*)?0*(\d{1,3}))?\s*[,:.)]?\s*(.*)$",
                       trozo.strip(" -*:"), re.I)
        if not mm:
            continue
        desde = int(mm.group(1))
        hasta = int(mm.group(2) or desde)
        texto_esc = mm.group(3).strip().rstrip(".").strip()
        escalones.append({"desde": min(desde, hasta), "hasta": max(desde, hasta), "texto": texto_esc})
    return escalones


def normalizar_lineas(texto: str) -> str:
    """Como normalizar(), pero conserva la cantidad de caracteres (para usar posiciones en el texto original)."""
    salida = []
    for c in texto or "":
        d = unicodedata.normalize("NFKD", c)
        base = "".join(x for x in d if not unicodedata.combining(x)) or c
        salida.append(base[0].lower() if base else c)
    return "".join(salida)


def leer_escaleta(ruta) -> dict:
    """Lee escaleta.md: capítulos (CAP 01 · «Título» + campos), escalones, siembras y ritmo de favores."""
    adv = []
    res = {"ruta": ruta, "existe": bool(ruta) and os.path.isfile(ruta), "capitulos": [], "escalones": [],
           "siembras": [], "favores": None, "advertencias": adv}
    texto = _leer_texto(ruta, adv) if res["existe"] else None
    if texto is None:
        return res
    actual, ultimo = None, None
    for n, linea in _sin_comentarios(texto):
        s = linea.strip()
        if not s or s.startswith("```") or s.startswith("|"):
            if s.startswith("|"):
                actual = None
            continue
        limpia = s.lstrip("#").strip().strip("*").strip()
        m = RE_CAP_ESCALETA.match(limpia)
        if m:
            titulo = re.sub(r"[«»\"“”*]", "", m.group(2)).strip(" ·:-")
            actual = {"numero": int(m.group(1)), "id": "EP%02d" % int(m.group(1)), "titulo": titulo,
                      "campos": {}, "linea": n}
            res["capitulos"].append(actual)
            ultimo = None
            continue
        if s.startswith("#"):
            actual = None
            continue
        if actual is None:
            continue
        sin_vineta = re.sub(r"^[-*+]\s+", "", s)
        mb = re.match(r"^\*\*([^*]+?)\*\*\s*(.*)$", sin_vineta)  # **Quiere:** ... o **Quiere**: ...
        if mb:
            sin_vineta = mb.group(1) + (" " if mb.group(1).endswith(":") else "") + mb.group(2)
        mc = RE_CAMPO_ESCALETA.match(sin_vineta)
        clave = None
        if mc:
            k = _clave(mc.group(1))
            for prefijo, destino in _CAMPOS_ESCALETA:
                if k.startswith(prefijo):
                    clave = destino
                    break
        if clave:
            valor = mc.group(2).strip()
            previo = actual["campos"].get(clave)
            actual["campos"][clave] = (previo + " " + valor) if previo else valor
            ultimo = clave
        elif ultimo:
            actual["campos"][ultimo] += " " + sin_vineta
    vistos = {}
    for c in res["capitulos"]:
        if c["id"] in vistos:
            _adv(adv, c["linea"], "El capítulo %s aparece dos veces en la escaleta." % c["id"])
        vistos[c["id"]] = True
    res["escalones"] = _leer_escalones(texto)
    for t in leer_tablas_md(texto):
        enc = [_clave(x) for x in t["encabezados"]]
        tit = _clave(t["titulo"])
        if any("siembra" in x for x in enc) and any("cosecha" in x for x in enc):
            i_s = next(i for i, x in enumerate(enc) if "siembra" in x and "cap" in x) \
                if any("siembra" in x and "cap" in x for x in enc) else None
            i_c = next(i for i, x in enumerate(enc) if "cosecha" in x and "cap" in x) \
                if any("cosecha" in x and "cap" in x for x in enc) else None
            i_q = next((i for i, x in enumerate(enc) if x.startswith("que") or "siembra" == x), 1)
            for f in t["filas"]:
                if not f or not re.match(r"^S-?\d+", f[0].strip(), re.I):
                    continue
                def col(i):
                    return f[i] if i is not None and i < len(f) else ""
                res["siembras"].append({"id": f[0].strip(), "que": col(i_q), "fila": f,
                                        "siembra": _numeros_cap(col(i_s)), "cosecha": _numeros_cap(col(i_c))})
            res["tabla_siembras"] = t
        elif "favor" in tit or any("favor" in x for x in enc):
            res["favores"] = t
    return res


def leer_favores_biblia(ruta):
    """Tabla del ritmo de favores en biblia.md (si la escaleta no la trae)."""
    texto = _leer_texto(ruta, []) if ruta and os.path.isfile(ruta) else None
    for t in leer_tablas_md(texto or ""):
        if "favor" in _clave(t["titulo"]) or any("favor" in _clave(x) for x in t["encabezados"]):
            return t
    return None


def personajes_biblia(ruta) -> list:
    """Nombres de los personajes según los «### Nombre · ...» de la sección Personajes de biblia.md."""
    texto = _leer_texto(ruta, []) if ruta and os.path.isfile(ruta) else None
    nombres, dentro = [], False
    for linea in (texto or "").split("\n"):
        s = linea.strip()
        if s.startswith("## ") and not s.startswith("###"):
            dentro = "personaje" in normalizar(s)
            continue
        if dentro and s.startswith("###"):
            partes = [p.strip() for p in re.split(r"[·|]", s.lstrip("#")) if p.strip()]
            partes = [p for p in partes if normalizar(p) not in ("secundaria", "secundario", "protagonista",
                                                                 "antagonista", "principal")]
            if partes:
                nombre = partes[0].split(",")[0].strip()
                if nombre and nombre not in nombres:
                    nombres.append(nombre)
    return nombres


def formato_num(x, decimales: int = 1) -> str:
    """Número con coma decimal: 16.8 -> '16,8'."""
    if x is None:
        return "—"
    s = ("%." + str(decimales) + "f") % x
    if decimales and s.endswith("0" * decimales):
        s = s[: -(decimales + 1)]
    return s.replace(".", ",")
