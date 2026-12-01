#!/usr/bin/env python3
"""Genera los videos de un capítulo con Seedance (BytePlus) o la API de Kling, con plan y confirmación.

    produccion.py plan <serie> --capitulo EP01 [--planos P01-03,P01-04] [--proveedor seedance|kling-api|kling-mcp]
                       [--sin-guardar]
    produccion.py ejecutar <serie> --plan <hash> --confirmo <hash> [--reintentar]
    produccion.py estado <serie>
    produccion.py registrar <serie> --capitulo EP01 --plano P01-03 --estado ok ...   (para kling-mcp)

Nada se envía sin un plan guardado y la frase «CONFIRMO <hash>». Solo biblioteca estándar,
sin subprocesos. Dominios fijos por proveedor, solo HTTPS, llaves solo desde variables de entorno
y nunca impresas ni guardadas. Diseño inspirado en zenstory-ai/drama-skills (MIT).
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import culebron_lib as cl  # noqa: E402

PROVEEDORES = cl.PROVEEDORES  # ("seedance", "kling-api", "kling-mcp")
# Dólares por segundo de video cobrado. Valores conservadores (por arriba) para no quedarse corto;
# el precio real lo fija cada proveedor y cambia seguido.
# Seedance cobra por tokens: medido el 1-dic-2026, 5 s a 720p = 108.900 tokens ≈ US$ 0,76 (≈ US$ 7 por millón).
SEEDANCE_USD_POR_MILLON_TOKENS = 7.0
PRECIOS_POR_DEFECTO = {"seedance": 0.15, "kling-api": 0.10, "kling-mcp": 0.10}
MODELOS_POR_DEFECTO = {"seedance": "dreamina-seedance-2-5-flash-261115",  # VERIFICAR: ID vigente en ModelArk
                       "kling-api": "kling-2.6", "kling-mcp": "kling-2.6"}
# Duración que acepta y cobra cada proveedor (s). Kling: 5 o 10. Seedance: entero entre 3 y 12;
# un plano más corto se cobra igual como 3 s (mínimo por video). VERIFICAR rango Seedance.
SEEDANCE_MINIMO_S = 3
DURACIONES = {"seedance": (SEEDANCE_MINIMO_S, 12), "kling-api": (5, 10), "kling-mcp": (5, 10)}

# Lista blanca fija: no se acepta ninguna base por variable de entorno.
BASES_API = {"seedance": "https://ark.ap-southeast.bytepluses.com/api/v3",
             "kling-api": "https://api-singapore.klingai.com"}
HOSTS_API = {"seedance": ("ark.ap-southeast.bytepluses.com",), "kling-api": ("api-singapore.klingai.com",)}
# Hosts desde donde se descarga el video terminado. Un punto inicial acepta subdominios.
HOSTS_DESCARGA = {"seedance": (".bytepluses.com", ".byteplus.com", ".volces.com"),  # VERIFICAR CDN de BytePlus
                  "kling-api": (".klingai.com", ".kling.ai")}  # VERIFICAR CDN de Kling

LATIDO = 30            # segundos entre avisos de «sigue en proceso»
MAX_DESCARGA = 500 * 1024 * 1024
EXT_IMAGEN = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
RE_HASH = re.compile(r"^[0-9a-f]{10}$")
RE_MODELO = cl.RE_MODELO

_reloj = time.monotonic   # reemplazables en pruebas
_dormir = time.sleep
_SECRETOS: set = set()


class ErrorUso(Exception):
    pass


class ErrorHttp(Exception):
    def __init__(self, status, cuerpo):
        super().__init__("HTTP %s" % status)
        self.status, self.cuerpo = status, cuerpo


# ---------------------------------------------------------------- salida sin secretos

def limpio(texto) -> str:
    texto = str(texto)
    for s in _SECRETOS:
        if s:
            texto = texto.replace(s, "***")
    return texto


def decir(*partes):
    print(limpio(" ".join(str(p) for p in partes)), flush=True)


def _llave(nombre: str) -> str:
    valor = (os.environ.get(nombre) or "").strip()
    if valor:
        _SECRETOS.add(valor)
    return valor


def usd(x) -> str:
    return "US$ " + ("%.2f" % (x or 0)).replace(".", ",")


# ---------------------------------------------------------------- HTTP con lista blanca

def validar_url(url: str, permitidos) -> str:
    p = urllib.parse.urlsplit(url or "")
    host = (p.hostname or "").lower()
    if p.scheme != "https":
        raise ErrorUso("Solo se aceptan direcciones HTTPS: %s" % (url or "")[:80])
    if p.username or p.password or (p.port not in (None, 443)):
        raise ErrorUso("Dirección no permitida: %s" % host)
    for d in permitidos:
        if host == d or (d.startswith(".") and host.endswith(d)):
            return url
    raise ErrorUso("Dominio fuera de la lista blanca: %s" % host)


class _Redirecciones(urllib.request.HTTPRedirectHandler):
    def __init__(self, permitidos):
        super().__init__()
        self.permitidos = permitidos

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not self.permitidos:
            raise ErrorUso("El proveedor redirigió a otra dirección; no se sigue.")
        validar_url(newurl, self.permitidos)
        nuevo = super().redirect_request(req, fp, code, msg, headers, newurl)
        if nuevo is not None:
            nuevo.remove_header("Authorization")
        return nuevo


def _abrir(req, redirecciones, timeout):
    """Único punto de red (las pruebas lo reemplazan)."""
    opener = urllib.request.build_opener(_Redirecciones(redirecciones))
    return opener.open(req, timeout=timeout)


def pedir_json(metodo, url, permitidos, token, cuerpo=None, timeout=60):
    validar_url(url, permitidos)
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    req = urllib.request.Request(url, data=datos, method=metodo)
    req.add_header("Content-Type", "application/json")
    req.add_header("Authorization", "Bearer " + token)
    try:
        with _abrir(req, (), timeout) as r:
            texto = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        texto = e.read().decode("utf-8", "replace") if e.fp else ""
        try:
            raise ErrorHttp(e.code, json.loads(texto)) from None
        except ValueError:
            raise ErrorHttp(e.code, texto[:300]) from None
    try:
        return json.loads(texto)
    except ValueError:
        raise ErrorHttp(200, texto[:300]) from None


def descargar(url, permitidos, destino, base_permitida):
    validar_url(url, permitidos)
    real = os.path.realpath(destino)
    base = os.path.realpath(base_permitida)
    if os.path.commonpath([real, base]) != base:
        raise ErrorUso("Descarga fuera de produccion/: %s" % destino)
    os.makedirs(os.path.dirname(real), exist_ok=True)
    tmp = real + ".parcial"
    total = 0
    with _abrir(urllib.request.Request(url), permitidos, 120) as r, open(tmp, "wb") as f:
        while True:
            trozo = r.read(1 << 16)
            if not trozo:
                break
            total += len(trozo)
            if total > MAX_DESCARGA:
                f.close()
                os.remove(tmp)
                raise ErrorUso("El video pesa más de 500 MB; se descarta.")
            f.write(trozo)
    os.replace(tmp, real)
    return real


# ---------------------------------------------------------------- clasificación de fallas

def clasificar(codigo, mensaje, status=None):
    """('rechazado'|'cobro'|'error', motivo en español)."""
    c, m = str(codigo or ""), str(mensaje or "")
    t = (c + " " + m).lower()
    if "privacyinformation" in t:
        return "rechazado", ("Seedance rechazó la imagen porque parece una cara real (%s). "
                             "Haz este plano con Kling (--proveedor kling-api o kling-mcp)." % c)
    if any(k in t for k in ("sensitive", "risk", "policy", "moderation", "inappropriate")):  # VERIFICAR códigos Kling
        return "rechazado", "El proveedor rechazó el contenido por sus reglas (%s: %s)." % (c, m[:160])
    if status in (402,) or any(k in t for k in ("overdue", "balance", "quota", "insufficient", "arrear",
                                                "billing", "payment", "1102")):  # VERIFICAR códigos de saldo
        return "cobro", "Error de cobro o saldo (%s: %s). No se reintenta solo; revisa la cuenta." % (c, m[:160])
    return "error", "%s %s" % (c, m[:200])


def _error_de(cuerpo):
    if isinstance(cuerpo, dict):
        e = cuerpo.get("error")
        if isinstance(e, dict):
            return e.get("code"), e.get("message")
        return cuerpo.get("code"), cuerpo.get("message")
    return None, cuerpo


# ---------------------------------------------------------------- proveedores

def _data_url(ruta):
    with open(ruta, "rb") as f:
        datos = f.read()
    tipo = EXT_IMAGEN.get(os.path.splitext(ruta)[1].lower(), "image/png")
    return "data:%s;base64,%s" % (tipo, base64.b64encode(datos).decode())


class Seedance:
    nombre = "seedance"

    def __init__(self):
        self.token = _llave("BYTEPLUS_ARK_API_KEY")
        if not self.token:
            raise ErrorUso("Falta la variable de entorno BYTEPLUS_ARK_API_KEY.")
        self.base = BASES_API["seedance"]

    def enviar(self, t, imagen):
        contenido = [{"type": "text", "text": t["prompt"]}]
        tiene_cuadro = False
        for img in t["imagenes"]:
            if img["rol"] == "reference_image" and any(i["rol"] == "first_frame" for i in t["imagenes"]):
                continue  # VERIFICAR si el modelo acepta cuadro inicial + referencias juntos
            tiene_cuadro |= img["rol"] == "first_frame"
            contenido.append({"type": "image_url", "image_url": {"url": imagen(img)}, "role": img["rol"]})
        cuerpo = {"model": t["modelo"], "content": contenido, "resolution": t["resolucion"],
                  "duration": t["duracion_cobrada"], "generate_audio": False, "watermark": False}
        if not tiene_cuadro:
            cuerpo["ratio"] = t["ratio"]
        r = pedir_json("POST", self.base + "/contents/generations/tasks", HOSTS_API["seedance"], self.token, cuerpo)
        return r["id"]

    def consultar(self, ident):
        r = pedir_json("GET", self.base + "/contents/generations/tasks/" + urllib.parse.quote(ident, safe=""),
                       HOSTS_API["seedance"], self.token)
        estado = r.get("status")
        uso = r.get("usage") or {}
        res = {"estado_crudo": estado, "tokens": uso.get("total_tokens") or uso.get("completion_tokens")}
        if estado == "succeeded" and res["tokens"]:
            # costo real a partir de los tokens que informa BytePlus
            res["costo"] = round(float(res["tokens"]) / 1e6 * SEEDANCE_USD_POR_MILLON_TOKENS, 4)
        if estado == "succeeded":
            res.update(fase="ok", url=(r.get("content") or {}).get("video_url"))
        elif estado in ("failed", "cancelled", "expired"):
            codigo, mensaje = _error_de(r)
            res.update(fase="falla", codigo=codigo or estado, mensaje=mensaje)
        else:
            res["fase"] = "en_curso"
        return res


def jwt_kling(ak, sk, ahora=None):
    def b64(b):
        return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
    t = int(ahora if ahora is not None else time.time())
    cab = b64(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    carga = b64(json.dumps({"iss": ak, "exp": t + 1800, "nbf": t - 5}, separators=(",", ":")).encode())
    firma = b64(hmac.new(sk.encode(), ("%s.%s" % (cab, carga)).encode(), hashlib.sha256).digest())
    return "%s.%s.%s" % (cab, carga, firma)


class KlingApi:
    """API oficial de Kling, formato con modelo en la ruta (POST /image-to-video/<modelo>, GET /tasks)."""
    nombre = "kling-api"

    def __init__(self):
        self.ak, self.sk = _llave("KLING_ACCESS_KEY"), _llave("KLING_SECRET_KEY")
        if not (self.ak and self.sk):
            raise ErrorUso("Faltan las variables de entorno KLING_ACCESS_KEY y KLING_SECRET_KEY.")
        self.base = BASES_API["kling-api"]

    def _token(self):
        # VERIFICAR: la doc actual dice que Access/Secret Key es del formato antiguo y que las rutas
        # nuevas usan «API Key»; si da 401, hay que pedir una API Key en la consola de Kling.
        tok = jwt_kling(self.ak, self.sk)
        _SECRETOS.add(tok)
        return tok

    def enviar(self, t, imagen):
        contenido = [{"type": "prompt", "text": t["prompt"]}]
        cuadro = [i for i in t["imagenes"] if i["rol"] == "first_frame"]
        if cuadro:
            # VERIFICAR: la doc acepta «URL o Base64»; se manda base64 sin prefijo data:.
            img = imagen(cuadro[0])
            contenido.append({"type": "first_frame", "url": img.split(",", 1)[1] if img.startswith("data:") else img})
        ruta = ("/image-to-video/" if cuadro else "/text-to-video/") + t["modelo"]
        cuerpo = {"contents": contenido,
                  "settings": {"audio": "off", "resolution": t["resolucion"], "duration": t["duracion_cobrada"]},
                  "options": {"watermark_info": {"enabled": False}}}
        if not cuadro:
            cuerpo["settings"]["aspect_ratio"] = t["ratio"]  # VERIFICAR nombre del campo en text-to-video
        r = pedir_json("POST", self.base + ruta, HOSTS_API["kling-api"], self._token(), cuerpo)
        if r.get("code") not in (0, None):
            raise ErrorHttp(200, r)
        return str((r.get("data") or {}).get("id"))

    def consultar(self, ident):
        r = pedir_json("GET", self.base + "/tasks?task_ids=" + urllib.parse.quote(ident, safe=""),
                       HOSTS_API["kling-api"], self._token())
        tareas = r.get("data") or []
        d = tareas[0] if tareas else {}
        estado = d.get("status")
        res = {"estado_crudo": estado, "tokens": None}
        costo = sum(float(b.get("amount") or 0) for b in d.get("billing") or [] if b.get("currency") == "USD")
        if costo:
            res["costo"] = costo
        if estado == "succeeded":
            urls = [o.get("url") for o in d.get("outputs") or [] if o.get("type") == "video"]
            res.update(fase="ok", url=urls[0] if urls else None)
        elif estado == "failed":
            res.update(fase="falla", codigo="failed", mensaje=d.get("message"))
        else:
            res["fase"] = "en_curso"
        return res


def crear_proveedor(nombre):
    if nombre == "seedance":
        return Seedance()
    if nombre == "kling-api":
        return KlingApi()
    raise ErrorUso("kling-mcp no se ejecuta con este script: lo hace Claude con el conector MCP de Kling "
                   "(ver culebron-prompts/referencias/kling-mcp.md).")


# ---------------------------------------------------------------- plan

def _capitulo(texto):
    m = re.match(r"^(?:EP)?0*(\d+)$", (texto or "").strip(), re.I)
    if not m:
        raise ErrorUso("Capítulo no válido: %s (usa EP01)." % texto)
    return "EP%02d" % int(m.group(1))


def _planos(texto):
    if not texto:
        return []
    salida = []
    for crudo in texto.split(","):
        m = re.match(r"^\s*P\s*(\d+)\s*[-_.]\s*(\d+)\s*$", crudo, re.I)
        if not m:
            raise ErrorUso("ID de plano no válido: %s" % crudo.strip())
        salida.append("P%02d-%02d" % (int(m.group(1)), int(m.group(2))))
    return salida


def _dentro(raiz, ruta):
    real, base = os.path.realpath(ruta), os.path.realpath(raiz)
    return os.path.commonpath([real, base]) == base


def _sha(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for trozo in iter(lambda: f.read(1 << 16), b""):
            h.update(trozo)
    return h.hexdigest()


def _buscar_imagen(raiz, carpetas, nombre):
    for carpeta in carpetas:
        for ext in EXT_IMAGEN:
            ruta = os.path.join(raiz, carpeta, nombre + ext)
            if os.path.isfile(ruta) and _dentro(raiz, ruta):
                return ruta
    return None


def configuracion(raiz, serie, proveedor):
    precio, fuente = PRECIOS_POR_DEFECTO[proveedor], "valor por defecto conservador"
    familia = "seedance" if proveedor == "seedance" else "kling"
    for clave in ("precio_" + proveedor.replace("-", "_"), "precio_" + familia):
        if isinstance(serie.get(clave), str) and cl.numero(serie[clave]) is not None:
            precio, fuente = cl.numero(serie[clave]), "serie.md"
            break
    ruta = os.path.join(raiz, "produccion", "precios.json")
    if os.path.isfile(ruta):
        try:
            with open(ruta, encoding="utf-8") as f:
                v = json.load(f).get(proveedor)
            v = v.get("usd_por_segundo") if isinstance(v, dict) else v
            if isinstance(v, (int, float)) and v >= 0:
                precio, fuente = float(v), "produccion/precios.json"
        except (ValueError, OSError, AttributeError):
            pass
    modelo = serie.get("modelo_" + familia) or serie.get("modelo_" + proveedor.replace("-", "_")) \
        or MODELOS_POR_DEFECTO[proveedor]
    if not isinstance(modelo, str) or not RE_MODELO.match(modelo.strip()):
        raise ErrorUso("Modelo no válido en serie.md: %s" % modelo)
    resol = serie.get("resolucion_de_video") or serie.get("resolucion") or "720p"
    resol = resol.strip().lower() if isinstance(resol, str) and re.match(r"^\d{3,4}p$", resol.strip(), re.I) else "720p"
    ratio = "16:9" if "16:9" in str(serie.get("formato") or "") else "9:16"
    return {"modelo": modelo.strip(), "precio": precio, "fuente_precio": fuente, "resolucion": resol, "ratio": ratio}


def _duracion_cobrada(proveedor, segundos):
    mn, mx = DURACIONES[proveedor]
    if proveedor == "seedance":
        return max(mn, min(mx, int(-(-segundos // 1))))
    return mn if segundos <= mn else mx


def proveedor_por_defecto(serie):
    elegido = cl.normalizar(str(serie.get("produccion") or ""))
    return elegido if elegido in PROVEEDORES else "seedance"


def construir_plan(raiz, capitulo, planos, proveedor=None):
    """Arma la cola. El proveedor de cada plano sale, en este orden, de: «--proveedor» (fuerza todo
    el plan), «- Proveedor:» del bloque en prompts.md, «Producción:» de serie.md y, si no hay nada,
    seedance. Los planos sin cuadro inicial se listan y se cotizan igual, marcados con falta_cuadro."""
    if proveedor is not None and proveedor not in PROVEEDORES:
        raise ErrorUso("Proveedor desconocido: %s (usa seedance, kling-api o kling-mcp)." % proveedor)
    cap = _capitulo(capitulo)
    ruta = os.path.join(raiz, "capitulos", cap, "prompts.md")
    if not os.path.isfile(ruta):
        raise ErrorUso("No existe %s." % os.path.relpath(ruta, raiz))
    serie = cl.cargar_serie(raiz)
    defecto = proveedor_por_defecto(serie)
    confs = {}
    bloques = cl.leer_prompts(ruta)["bloques"]
    if planos:
        faltan = [p for p in planos if p not in {b["id"] for b in bloques}]
        if faltan:
            raise ErrorUso("Estos planos no están en prompts.md: %s" % ", ".join(faltan))
        bloques = [b for b in bloques if b["id"] in planos]
    trabajos, omitidos = [], []
    for b in bloques:
        if proveedor:
            prov = proveedor
        elif b["proveedor"]:
            prov = b["proveedor"]
            if prov not in PROVEEDORES:
                raise ErrorUso("%s: proveedor «%s» desconocido en prompts.md (usa seedance, kling-api o kling-mcp)."
                               % (b["id"], b["proveedor_original"]))
        else:
            prov = defecto
        if prov not in confs:
            confs[prov] = configuracion(raiz, serie, prov)
        conf = confs[prov]
        modelo = conf["modelo"]
        if b["modelo"]:
            if not RE_MODELO.match(b["modelo"]):
                raise ErrorUso("%s: «Modelo: %s» no es un ID de modelo válido." % (b["id"], b["modelo"]))
            modelo = b["modelo"]
        modo = cl.normalizar(b["modo"] or "")
        refs = b["referencias"]
        con_cuadro = "imagen" in modo or "image" in modo or any(cl.normalizar(r).startswith("cuadro") for r in refs)
        imagenes, notas = [], []
        falta_cuadro = False
        if con_cuadro:
            img = _buscar_imagen(raiz, [os.path.join("produccion", cap, "cuadros"),
                                        os.path.join("capitulos", cap, "cuadros")], b["id"])
            if img:
                imagenes.append({"rol": "first_frame", "ruta": os.path.relpath(img, raiz), "sha256": _sha(img)})
            else:
                falta_cuadro = True
                notas.append("falta el cuadro inicial: produccion/%s/cuadros/%s.png (o .jpg/.webp)" % (cap, b["id"]))
        for r in refs:
            if cl.normalizar(r).startswith("cuadro"):
                continue
            if r.lower().startswith("https://"):
                imagenes.append({"rol": "reference_image", "url": r})
                continue
            nombre = re.sub(r"[^a-z0-9]+", "-", cl.normalizar(r)).strip("-")
            img = _buscar_imagen(raiz, ["referencias-visuales"], nombre)
            if img:
                imagenes.append({"rol": "reference_image", "ruta": os.path.relpath(img, raiz), "sha256": _sha(img)})
            else:
                notas.append("referencia «%s» sin archivo (referencias-visuales/%s.png); no se envía" % (r, nombre))
        if con_cuadro and len(imagenes) > 1:
            notas.append("con cuadro inicial no se envían las demás referencias")
        prompt = b["video"] if con_cuadro else "\n\n".join(x for x in (b["cuadro_inicial"], b["video"]) if x)
        if not prompt:
            omitidos.append({"plano": b["id"], "motivo": "no tiene prompt de video"})
            continue
        dur = b["duracion"] or 5.0
        cobrada = _duracion_cobrada(prov, dur)
        if cobrada > dur + 0.05:
            notas.append("se genera de %d s y se recorta en edición" % cobrada)
        trabajos.append({"plano": b["id"], "proveedor": prov, "modo": "imagen a video" if con_cuadro else "texto a video",
                         "prompt": prompt, "imagenes": imagenes, "falta_cuadro": falta_cuadro,
                         "duracion_plano": dur, "duracion_cobrada": cobrada,
                         "modelo": modelo, "resolucion": conf["resolucion"], "ratio": conf["ratio"],
                         "precio_usd_s": conf["precio"], "costo_estimado": round(cobrada * conf["precio"], 4),
                         "notas": notas})
    nucleo = {"capitulo": cap, "proveedor_forzado": proveedor, "planos_pedidos": planos, "trabajos": trabajos}
    h = hashlib.sha256(json.dumps(nucleo, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]
    usados = sorted({t["proveedor"] for t in trabajos}, key=PROVEEDORES.index)
    return dict(nucleo, hash=h, titulo=serie.get("titulo"), omitidos=omitidos,
                proveedores={p: {"modelo": confs[p]["modelo"], "precio_usd_s": confs[p]["precio"],
                                 "fuente_precio": confs[p]["fuente_precio"], "resolucion": confs[p]["resolucion"]}
                             for p in usados},
                faltan_cuadros=[t["plano"] for t in trabajos if t["falta_cuadro"]],
                total_estimado=round(sum(t["costo_estimado"] for t in trabajos), 2))


def _videos(n):
    return "%d %s" % (n, "video" if n == 1 else "videos")


def cmd_plan(a):
    plan = construir_plan(a.serie, a.capitulo, _planos(a.planos), a.proveedor)
    decir("Plan de producción · %s · %s" % (plan["titulo"] or "serie", plan["capitulo"]))
    for prov, info in plan["proveedores"].items():
        grupo = [t for t in plan["trabajos"] if t["proveedor"] == prov]
        decir("Proveedor: %s · modelo %s · %s · %s por segundo (%s)" % (
            prov, info["modelo"], info["resolucion"], usd(info["precio_usd_s"]), info["fuente_precio"]))
        for t in grupo:
            decir("  %s  %-15s %4.1f s → se cobran %d s  %s%s%s" % (
                t["plano"], t["modo"], t["duracion_plano"], t["duracion_cobrada"], usd(t["costo_estimado"]),
                "  [FALTA EL CUADRO INICIAL]" if t["falta_cuadro"] else "",
                ("  (" + "; ".join(n for n in t["notas"] if not n.startswith("falta el cuadro")) + ")")
                if any(not n.startswith("falta el cuadro") for n in t["notas"]) else ""))
        decir("  Subtotal %s: %s (%s, %d s cobrados)" % (
            prov, usd(sum(t["costo_estimado"] for t in grupo)), _videos(len(grupo)),
            sum(t["duracion_cobrada"] for t in grupo)))
    for o in plan["omitidos"]:
        decir("  %s  OMITIDO: %s" % (o["plano"], o["motivo"]))
    if not plan["trabajos"]:
        decir("No hay nada que generar.")
        return 1
    decir("Total estimado: %s (%s, %d s cobrados)." % (
        usd(plan["total_estimado"]), _videos(len(plan["trabajos"])),
        sum(t["duracion_cobrada"] for t in plan["trabajos"])))
    cobrados = sum(t["duracion_cobrada"] for t in plan["trabajos"])
    utiles = sum(t["duracion_plano"] for t in plan["trabajos"])
    decir("Segundos cobrados vs. segundos útiles: %d s cobrados, %s s útiles (%s s se pierden por los mínimos "
          "de cada proveedor; ver «Reglas de ahorro» en culebron-prompts/referencias/modelos.md)." % (
              cobrados, cl.formato_num(utiles), cl.formato_num(max(0.0, cobrados - utiles))))
    decir("Es una ESTIMACIÓN: el cobro real lo fija el proveedor. Seedance cobra mínimo %d s por video. "
          "Ajusta los precios en serie.md («Precio seedance: 0,15») o en produccion/precios.json." % SEEDANCE_MINIMO_S)
    if plan["faltan_cuadros"]:
        decir("Aviso: falta el cuadro inicial de %d %s (%s). Ponlos en produccion/%s/cuadros/<plano>.png; "
              "mientras falten, «ejecutar» no genera nada." % (
                  len(plan["faltan_cuadros"]), "plano" if len(plan["faltan_cuadros"]) == 1 else "planos",
                  ", ".join(plan["faltan_cuadros"]), plan["capitulo"]))
    if a.sin_guardar:
        decir("No se guardó nada (--sin-guardar).")
        return 0
    os.makedirs(os.path.join(a.serie, "produccion"), exist_ok=True)
    ruta = os.path.join(a.serie, "produccion", "plan-%s.json" % plan["hash"])
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
    decir("Plan guardado en produccion/plan-%s.json" % plan["hash"])
    if "kling-mcp" in plan["proveedores"]:
        decir("Kling por MCP: Claude genera esos planos con el conector siguiendo "
              "culebron-prompts/referencias/kling-mcp.md.")
    if plan["faltan_cuadros"]:
        decir("Cuando estén los cuadros, vuelve a correr «plan» para obtener la frase de confirmación.")
        return 0
    decir("Para generar, escribe exactamente:  CONFIRMO %s" % plan["hash"])
    return 0


# ---------------------------------------------------------------- registro

def ruta_registro(raiz):
    return os.path.join(raiz, "produccion", "registro.jsonl")


def leer_registro(raiz):
    salida = []
    try:
        with open(ruta_registro(raiz), encoding="utf-8") as f:
            for linea in f:
                try:
                    salida.append(json.loads(linea))
                except ValueError:
                    continue
    except OSError:
        pass
    return salida


def registrar(raiz, **campos):
    linea = {"id": None, "capitulo": None, "plano": None, "proveedor": None, "modelo": None, "estado": None,
             "motivo": None, "costo_usd": 0.0, "tokens": None, "archivo": None,
             "fecha": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")}
    linea.update(campos)
    os.makedirs(os.path.dirname(ruta_registro(raiz)), exist_ok=True)
    with open(ruta_registro(raiz), "a", encoding="utf-8") as f:
        f.write(limpio(json.dumps(linea, ensure_ascii=False)) + "\n")
    return linea


# ---------------------------------------------------------------- ejecutar

def _siguiente_archivo(raiz, cap, plano):
    carpeta = os.path.join(raiz, "produccion", cap)
    n = 1
    while os.path.exists(os.path.join(carpeta, "%s-%d.mp4" % (plano, n))):
        n += 1
    return os.path.join(carpeta, "%s-%d.mp4" % (plano, n))


def _esperar(prov, ident, plano, intervalo, espera_max):
    inicio = ultimo = _reloj()
    fallos = 0
    while True:
        try:
            r = prov.consultar(ident)
            fallos = 0
            if r["fase"] != "en_curso":
                return r
        except (ErrorHttp, urllib.error.URLError, socket.timeout, OSError, ValueError, KeyError) as e:
            fallos += 1  # se reconsulta: consultar no cobra
            if fallos > 5:
                return {"fase": "sin_respuesta", "mensaje": limpio(e)}
            r = {"estado_crudo": "sin respuesta"}
        ahora = _reloj()
        if ahora - inicio > espera_max:
            return {"fase": "sin_respuesta", "mensaje": "sigue en proceso tras %d s" % (ahora - inicio)}
        if ahora - ultimo >= LATIDO:
            decir("  … %s sigue en proceso (%s, %d s)" % (plano, r.get("estado_crudo"), ahora - inicio))
            ultimo = ahora
        _dormir(intervalo)


def cmd_ejecutar(a):
    if not RE_HASH.match(a.plan or ""):
        raise ErrorUso("Hash de plan no válido.")
    if (a.confirmo or "").strip().lower() != a.plan:
        decir("La confirmación no coincide con el plan %s. No se ejecuta nada." % a.plan)
        return 1
    ruta = os.path.join(a.serie, "produccion", "plan-%s.json" % a.plan)
    if not os.path.isfile(ruta):
        raise ErrorUso("No existe produccion/plan-%s.json; corre «plan» primero." % a.plan)
    with open(ruta, encoding="utf-8") as f:
        plan = json.load(f)
    actual = construir_plan(a.serie, plan["capitulo"], plan.get("planos_pedidos") or [],
                            plan.get("proveedor_forzado"))
    if actual["hash"] != a.plan:
        decir("El plan cambió desde que se confirmó (prompts, imágenes, proveedor, precio o modelo): ahora sería %s. "
              "No se ejecuta nada; vuelve a correr «plan» y confirma de nuevo." % actual["hash"])
        return 1
    if actual["faltan_cuadros"]:
        decir("Falta el cuadro inicial de: %s. No se genera nada; pon las imágenes en produccion/%s/cuadros/ "
              "y vuelve a correr «plan»." % (", ".join(actual["faltan_cuadros"]), plan["capitulo"]))
        return 1
    por_api = [t for t in plan["trabajos"] if t["proveedor"] != "kling-mcp"]
    por_mcp = [t["plano"] for t in plan["trabajos"] if t["proveedor"] == "kling-mcp"]
    if por_mcp:
        decir("Estos planos van por kling-mcp y no los envía este script: %s (los genera Claude con el conector; "
              "ver culebron-prompts/referencias/kling-mcp.md)." % ", ".join(por_mcp))
    if not por_api:
        decir("No hay planos para enviar por API en este plan.")
        return 1
    # se crean antes de enviar nada: si falta una llave, no se gasta en ningún proveedor
    provs = {}
    for t in por_api:
        if t["proveedor"] not in provs:
            provs[t["proveedor"]] = crear_proveedor(t["proveedor"])
    cap, base_prod = plan["capitulo"], os.path.join(a.serie, "produccion")
    previos = {}
    for r in leer_registro(a.serie):
        if r.get("plan") == a.plan:
            previos[r.get("plano")] = r

    def imagen(img):
        if img.get("url"):
            return img["url"]
        ruta_img = os.path.join(a.serie, img["ruta"])
        if not _dentro(a.serie, ruta_img):
            raise ErrorUso("Imagen fuera de la serie: %s" % img["ruta"])
        return _data_url(ruta_img)

    cobro = [r for r in previos.values() if r.get("cobro")]
    if cobro and not a.reintentar:
        decir("Este plan se detuvo por un error de cobro (%s). No se reintenta solo; revisa el saldo y usa "
              "--reintentar para seguir." % cobro[0].get("motivo"))
        return 1
    problemas = 0
    for t in por_api:
        plano = t["plano"]
        prov = provs[t["proveedor"]]
        base = {"capitulo": cap, "plano": plano, "proveedor": prov.nombre, "modelo": t["modelo"], "plan": a.plan}
        prev = previos.get(plano)
        if prev and prev.get("estado") in ("ok", "rechazado"):
            decir("  %s ya está %s en este plan; se salta." % (plano, prev["estado"]))
            continue
        if prev and prev.get("reconsultar") and prev.get("id"):
            ident = prev["id"]
            decir("  %s: reconsultando el trabajo %s (no se vuelve a enviar)." % (plano, ident))
        elif prev and not a.reintentar:
            decir("  %s falló antes (%s). No se reintenta solo; usa --reintentar si quieres volver a enviarlo."
                  % (plano, prev.get("motivo")))
            problemas += 1
            continue
        else:
            try:
                ident = prov.enviar(t, imagen)
            except ErrorHttp as e:
                codigo, mensaje = _error_de(e.cuerpo)
                estado, motivo = clasificar(codigo, mensaje, e.status)
                registrar(a.serie, estado="rechazado" if estado == "rechazado" else "error", motivo=motivo,
                          cobro=estado == "cobro", **base)
                decir("  %s: %s" % (plano, motivo))
                problemas += 1
                if estado == "cobro":
                    decir("Se detiene la cola por error de cobro. Nada se reintenta automáticamente.")
                    break
                continue
            except (urllib.error.URLError, socket.timeout, OSError) as e:
                registrar(a.serie, estado="error", motivo="Falla de red al enviar; no se sabe si el proveedor "
                          "lo recibió. Revisa la consola antes de reintentar (%s)." % limpio(e), **base)
                decir("  %s: falla de red al enviar; no se reintenta." % plano)
                problemas += 1
                continue
            decir("  %s enviado (trabajo %s)." % (plano, ident))
        r = _esperar(prov, ident, plano, a.intervalo, a.espera_max)
        if r["fase"] == "ok" and r.get("url"):
            try:
                destino = descargar(r["url"], HOSTS_DESCARGA[prov.nombre], _siguiente_archivo(a.serie, cap, plano),
                                    base_prod)
            except (ErrorUso, ErrorHttp, urllib.error.URLError, OSError) as e:
                registrar(a.serie, id=ident, estado="error", motivo="Video listo pero no se pudo descargar: %s; "
                          "corre ejecutar otra vez para reconsultar." % limpio(e), reconsultar=True,
                          costo_usd=r.get("costo", t["costo_estimado"]), tokens=r.get("tokens"), **base)
                decir("  %s: no se pudo descargar (%s)." % (plano, limpio(e)))
                problemas += 1
                continue
            rel = os.path.relpath(destino, os.path.realpath(a.serie))
            registrar(a.serie, id=ident, estado="ok", costo_usd=r.get("costo", t["costo_estimado"]),
                      costo_estimado="costo" not in r, tokens=r.get("tokens"), archivo=rel, **base)
            decir("  %s listo → %s" % (plano, rel))
        elif r["fase"] == "sin_respuesta":
            registrar(a.serie, id=ident, estado="error", reconsultar=True, motivo="Sin respuesta final (%s); "
                      "corre ejecutar otra vez para reconsultar, no se vuelve a cobrar." % r.get("mensaje"), **base)
            decir("  %s: sin respuesta final; queda para reconsultar." % plano)
            problemas += 1
        else:
            estado, motivo = clasificar(r.get("codigo"), r.get("mensaje"))
            registrar(a.serie, id=ident, estado="rechazado" if estado == "rechazado" else "error", motivo=motivo,
                      tokens=r.get("tokens"), **base)
            decir("  %s: %s" % (plano, motivo))
            problemas += 1
    decir("Listo. Revisa el resumen con: produccion.py estado %s" % a.serie)
    return 2 if problemas else 0


# ---------------------------------------------------------------- estado y registrar

def cmd_estado(a):
    filas = leer_registro(a.serie)
    if not filas:
        decir("Aún no hay trabajos en produccion/registro.jsonl.")
        return 0
    cuenta, costo = {}, 0.0
    for r in filas:
        cuenta[r.get("estado")] = cuenta.get(r.get("estado"), 0) + 1
        costo += float(r.get("costo_usd") or 0)
    decir("Registro: %d líneas · %s · gasto registrado %s" % (
        len(filas), ", ".join("%s %d" % (k, v) for k, v in sorted(cuenta.items(), key=lambda x: str(x[0]))),
        usd(costo)))
    for cap in sorted({r.get("capitulo") or "?" for r in filas}):
        de_cap = [r for r in filas if (r.get("capitulo") or "?") == cap]
        ok = sorted({r["plano"] for r in de_cap if r.get("estado") == "ok"})
        decir("%s: %d videos ok (%s)" % (cap, len([r for r in de_cap if r.get("estado") == "ok"]), ", ".join(ok)))
        for r in de_cap:
            if r.get("estado") != "ok" and not any(x.get("plano") == r.get("plano") and x.get("estado") == "ok"
                                                    for x in de_cap):
                decir("  %s %s (%s): %s" % (r.get("plano"), r.get("estado"), r.get("proveedor"), r.get("motivo")))
    return 0


def cmd_registrar(a):
    archivo = None
    if a.archivo:
        ruta = os.path.join(a.serie, a.archivo) if not os.path.isabs(a.archivo) else a.archivo
        if not _dentro(os.path.join(a.serie, "produccion"), ruta):
            raise ErrorUso("El archivo tiene que estar dentro de <serie>/produccion/.")
        archivo = os.path.relpath(os.path.realpath(ruta), os.path.realpath(a.serie))
    planos = _planos(a.plano)
    if len(planos) != 1:
        raise ErrorUso("Indica un solo plano.")
    linea = registrar(a.serie, id=a.id, capitulo=_capitulo(a.capitulo), plano=planos[0], proveedor=a.proveedor,
                      modelo=a.modelo, estado=a.estado, motivo=a.motivo, costo_usd=a.costo, tokens=None,
                      archivo=archivo, plan=a.plan)
    decir("Registrado: %s %s %s" % (linea["plano"], linea["estado"], usd(linea["costo_usd"])))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="produccion.py", description="Genera los videos de una serie con plan y confirmación.")
    sub = p.add_subparsers(dest="orden", required=True)
    s = sub.add_parser("plan", help="arma la cola y el costo estimado")
    s.add_argument("serie")
    s.add_argument("--capitulo", required=True)
    s.add_argument("--planos")
    s.add_argument("--proveedor", choices=PROVEEDORES,
                   help="fuerza este proveedor en todos los planos (si no, manda «Proveedor:» de prompts.md)")
    s.add_argument("--sin-guardar", action="store_true", dest="sin_guardar",
                   help="solo muestra la lista y el costo; no escribe nada en la serie")
    s = sub.add_parser("ejecutar", help="genera un plan confirmado")
    s.add_argument("serie")
    s.add_argument("--plan", required=True)
    s.add_argument("--confirmo", required=True)
    s.add_argument("--reintentar", action="store_true", help="vuelve a enviar planos que fallaron en este plan")
    s.add_argument("--intervalo", type=float, default=10.0, help="segundos entre consultas (10)")
    s.add_argument("--espera-max", type=float, default=900.0, dest="espera_max", help="segundos máximos por video")
    s = sub.add_parser("estado", help="resumen de produccion/registro.jsonl")
    s.add_argument("serie")
    s = sub.add_parser("registrar", help="agrega una línea al registro (kling-mcp)")
    s.add_argument("serie")
    s.add_argument("--capitulo", required=True)
    s.add_argument("--plano", required=True)
    s.add_argument("--estado", required=True, choices=("ok", "rechazado", "error"))
    s.add_argument("--proveedor", default="kling-mcp", choices=PROVEEDORES)
    s.add_argument("--modelo")
    s.add_argument("--motivo")
    s.add_argument("--costo", type=float, default=0.0)
    s.add_argument("--id")
    s.add_argument("--archivo")
    s.add_argument("--plan")
    a = p.parse_args(argv)
    if not os.path.isdir(a.serie):
        decir("No existe la carpeta de la serie: %s" % a.serie)
        return 1
    try:
        return {"plan": cmd_plan, "ejecutar": cmd_ejecutar, "estado": cmd_estado, "registrar": cmd_registrar}[a.orden](a)
    except ErrorUso as e:
        decir("Error: %s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
