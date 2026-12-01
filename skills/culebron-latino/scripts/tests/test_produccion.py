"""Pruebas de produccion.py: sin red real ni llaves reales (transporte falso)."""
import base64
import contextlib
import hashlib
import hmac
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
import urllib.error
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))

import produccion as pr  # noqa: E402

EJEMPLO = os.path.join(AQUI, "ejemplo")
LLAVE_ARK = "ark-LLAVE-FALSA-123456"
AK, SK = "AK-FALSA-abcdef", "SK-FALSA-ghijkl"


class _Resp:
    def __init__(self, cuerpo: bytes):
        self._b = io.BytesIO(cuerpo)

    def read(self, n=-1):
        return self._b.read(n)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Falso:
    """Reemplaza produccion._abrir. Guarda cada pedido y responde según la ruta."""

    def __init__(self, respuestas):
        self.respuestas = respuestas  # lista de funciones (req) -> (status, cuerpo) o None
        self.pedidos = []

    def __call__(self, req, redirecciones, timeout):
        self.pedidos.append(req)
        for f in self.respuestas:
            r = f(req)
            if r is not None:
                status, cuerpo = r
                datos = cuerpo if isinstance(cuerpo, bytes) else json.dumps(cuerpo).encode()
                if status >= 400:
                    raise urllib.error.HTTPError(req.full_url, status, "x", {}, io.BytesIO(datos))
                return _Resp(datos)
        raise AssertionError("pedido inesperado: %s %s" % (req.get_method(), req.full_url))


def _correr(argv):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(io.StringIO()):
        codigo = pr.main(argv)
    return codigo, salida.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="culebron-prod-")
        self.raiz = os.path.join(self.tmp, "serie")
        shutil.copytree(EJEMPLO, self.raiz)
        cuadros = os.path.join(self.raiz, "produccion", "EP01", "cuadros")
        os.makedirs(cuadros)
        for plano in ("P01-01", "P01-02", "P01-03"):
            with open(os.path.join(cuadros, plano + ".png"), "wb") as f:
                f.write(b"\x89PNG falso " + plano.encode())
        self.env = mock.patch.dict(os.environ, {"BYTEPLUS_ARK_API_KEY": LLAVE_ARK,
                                                "KLING_ACCESS_KEY": AK, "KLING_SECRET_KEY": SK})
        self.env.start()
        self.t = [0.0]
        self.parches = [mock.patch.object(pr, "_reloj", lambda: self.t[0]),
                        mock.patch.object(pr, "_dormir", self._avanzar)]
        for p in self.parches:
            p.start()
        pr._SECRETOS.clear()

    def _avanzar(self, s):
        self.t[0] += 31

    def tearDown(self):
        for p in self.parches:
            p.stop()
        self.env.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def plan(self, *extra):
        codigo, out = _correr(["plan", self.raiz, "--capitulo", "EP01", "--planos", "P01-01,P01-02,P01-03"] + list(extra))
        self.assertEqual(codigo, 0, out)
        return out.split("CONFIRMO ")[1].split()[0], out

    def ejecutar(self, h, falso, confirmo=None, *extra):
        with mock.patch.object(pr, "_abrir", falso):
            return _correr(["ejecutar", self.raiz, "--plan", h, "--confirmo", confirmo or h,
                            "--intervalo", "0"] + list(extra))

    def registro(self):
        return pr.leer_registro(self.raiz)

    def todo_el_texto(self):
        partes = []
        for carpeta, _, archivos in os.walk(os.path.join(self.raiz, "produccion")):
            for a in archivos:
                if not a.endswith(".png"):
                    with open(os.path.join(carpeta, a), "rb") as f:
                        partes.append(f.read().decode("utf-8", "replace"))
        return "\n".join(partes)


def seedance_ok(video_url="https://ark-content.bytepluses.com/v/video.mp4", consultas_en_curso=1):
    estado = {"n": 0}

    def post(req):
        if req.get_method() == "POST" and req.full_url.endswith("/contents/generations/tasks"):
            estado["n"] += 1
            return 200, {"id": "cgt-%d" % estado["n"]}

    def get(req):
        if req.get_method() == "GET" and "/contents/generations/tasks/" in req.full_url:
            estado.setdefault("g", 0)
            estado["g"] += 1
            if estado["g"] % (consultas_en_curso + 1):
                return 200, {"status": "running"}
            return 200, {"status": "succeeded", "content": {"video_url": video_url},
                         "usage": {"completion_tokens": 108000, "total_tokens": 108000}}

    def bajar(req):
        if req.full_url == video_url:
            return 200, b"MP4FALSO"
    return [post, get, bajar]


class TestPlan(Base):
    def test_plan_hash_estable_y_archivo(self):
        h, out = self.plan("--proveedor", "seedance")
        self.assertRegex(h, r"^[0-9a-f]{10}$")
        self.assertIn("ESTIMACIÓN", out)
        self.assertIn("Total estimado", out)
        ruta = os.path.join(self.raiz, "produccion", "plan-%s.json" % h)
        with open(ruta, encoding="utf-8") as f:
            plan = json.load(f)
        self.assertEqual([t["plano"] for t in plan["trabajos"]], ["P01-01", "P01-02", "P01-03"])
        self.assertEqual(plan["trabajos"][0]["imagenes"][0]["rol"], "first_frame")
        self.assertEqual(plan["trabajos"][0]["duracion_cobrada"], 3)  # 2 s → mínimo 3 s
        h2, _ = self.plan("--proveedor", "seedance")
        self.assertEqual(h, h2)
        h3, _ = self.plan("--proveedor", "kling-api")
        self.assertNotEqual(h, h3)

    def test_falta_cuadro_se_lista_y_se_cotiza(self):
        codigo, out = _correr(["plan", self.raiz, "--capitulo", "EP01"])
        self.assertEqual(codigo, 0, out)
        self.assertIn("P01-04  imagen a video", out)
        self.assertIn("[FALTA EL CUADRO INICIAL]", out)
        self.assertIn("falta el cuadro inicial de 3 planos (P01-04, P01-05, P01-06)", out)
        self.assertIn("Total estimado: US$ 2,85 (6 videos, 19 s cobrados)", out)
        self.assertIn("Segundos cobrados vs. segundos útiles: 19 s cobrados, 17 s útiles (2 s se pierden", out)
        self.assertNotIn("CONFIRMO", out)
        self.assertNotIn("OMITIDO", out)

    def test_precio_de_serie_md(self):
        with open(os.path.join(self.raiz, "serie.md"), "a", encoding="utf-8") as f:
            f.write("- Precio seedance: 0,05 USD/s\n- Producción: seedance\n")
        _, out = self.plan()
        self.assertIn("US$ 0,05 por segundo (serie.md)", out)


class TestConfirmacion(Base):
    def test_confirmacion_incorrecta_no_ejecuta(self):
        h, _ = self.plan("--proveedor", "seedance")
        falso = Falso(seedance_ok())
        codigo, out = self.ejecutar(h, falso, confirmo="0000000000")
        self.assertEqual(codigo, 1)
        self.assertIn("no coincide", out)
        self.assertEqual(falso.pedidos, [])
        self.assertEqual(self.registro(), [])

    def test_plan_cambiado_no_ejecuta(self):
        h, _ = self.plan("--proveedor", "seedance")
        with open(os.path.join(self.raiz, "produccion", "EP01", "cuadros", "P01-02.png"), "ab") as f:
            f.write(b"otro")
        falso = Falso(seedance_ok())
        codigo, out = self.ejecutar(h, falso)
        self.assertEqual(codigo, 1)
        self.assertIn("cambió", out)
        self.assertEqual(falso.pedidos, [])


class TestSeedance(Base):
    def test_flujo_completo_y_latido(self):
        h, _ = self.plan("--proveedor", "seedance")
        falso = Falso(seedance_ok(consultas_en_curso=2))
        codigo, out = self.ejecutar(h, falso)
        self.assertEqual(codigo, 0, out)
        self.assertIn("sigue en proceso", out)
        filas = self.registro()
        self.assertEqual([r["estado"] for r in filas], ["ok", "ok", "ok"])
        for campo in ("id", "capitulo", "plano", "proveedor", "modelo", "estado", "motivo", "costo_usd",
                      "tokens", "archivo", "fecha"):
            self.assertIn(campo, filas[0])
        self.assertEqual(filas[0]["archivo"], os.path.join("produccion", "EP01", "P01-01-1.mp4"))
        self.assertTrue(os.path.isfile(os.path.join(self.raiz, filas[0]["archivo"])))
        self.assertEqual(filas[0]["tokens"], 108000)
        cuerpo = json.loads(falso.pedidos[0].data)
        self.assertEqual(cuerpo["content"][1]["role"], "first_frame")
        self.assertTrue(cuerpo["content"][1]["image_url"]["url"].startswith("data:image/png;base64,"))
        self.assertNotIn("ratio", cuerpo)
        self.assertFalse(cuerpo["generate_audio"])
        # segunda corrida: no reenvía lo que ya está ok
        falso2 = Falso(seedance_ok())
        self.ejecutar(h, falso2)
        self.assertEqual(falso2.pedidos, [])
        codigo, out = _correr(["estado", self.raiz])
        self.assertIn("3 videos ok", out)

    def test_rechazo_privacy_se_registra(self):
        h, _ = self.plan("--proveedor", "seedance")

        def post(req):
            if req.get_method() == "POST":
                return 400, {"error": {"code": "InputImageSensitiveContentDetected.PrivacyInformation",
                                       "message": "The request failed because the input image may contain real person."}}
        falso = Falso([post])
        codigo, out = self.ejecutar(h, falso)
        self.assertEqual(codigo, 2)
        filas = self.registro()
        self.assertEqual({r["estado"] for r in filas}, {"rechazado"})
        self.assertIn("cara real", filas[0]["motivo"])
        self.assertIn("Kling", filas[0]["motivo"])
        self.assertEqual(filas[0]["costo_usd"], 0.0)
        # rechazado no se reenvía
        falso2 = Falso([post])
        self.ejecutar(h, falso2)
        self.assertEqual(falso2.pedidos, [])

    def test_error_de_cobro_detiene_y_no_reintenta(self):
        h, _ = self.plan("--proveedor", "seedance")

        def post(req):
            if req.get_method() == "POST":
                return 403, {"error": {"code": "AccountOverdueError", "message": "overdue"}}
        falso = Falso([post])
        codigo, out = self.ejecutar(h, falso)
        self.assertEqual(len(falso.pedidos), 1)
        self.assertIn("Se detiene", out)
        falso2 = Falso([post])
        self.ejecutar(h, falso2)
        self.assertEqual(falso2.pedidos, [])

    def test_sin_respuesta_se_reconsulta_sin_reenviar(self):
        h, _ = self.plan("--proveedor", "seedance", "--planos", "P01-01")

        def post(req):
            if req.get_method() == "POST":
                return 200, {"id": "cgt-9"}

        def corriendo(req):
            if req.get_method() == "GET":
                return 200, {"status": "running"}
        with mock.patch.object(pr, "_abrir", Falso([post, corriendo])):
            _correr(["ejecutar", self.raiz, "--plan", h, "--confirmo", h, "--intervalo", "0", "--espera-max", "60"])
        self.assertTrue(self.registro()[-1]["reconsultar"])
        falso = Falso(seedance_ok(consultas_en_curso=0))
        codigo, out = self.ejecutar(h, falso)
        self.assertEqual(codigo, 0, out)
        self.assertEqual([r.get_method() for r in falso.pedidos if "tasks" in r.full_url], ["GET"])
        self.assertIn("cgt-9", falso.pedidos[0].full_url)


class TestSeguridad(Base):
    def test_llaves_no_aparecen(self):
        h, _ = self.plan("--proveedor", "seedance")

        def eco(req):  # el proveedor devuelve la cabecera en el mensaje de error
            if req.get_method() == "POST":
                return 500, {"error": {"code": "Raro", "message": req.get_header("Authorization")}}
        falso = Falso([eco])
        codigo, out = self.ejecutar(h, falso)
        self.assertEqual(falso.pedidos[0].get_header("Authorization"), "Bearer " + LLAVE_ARK)
        self.assertNotIn(LLAVE_ARK, out)
        self.assertNotIn(LLAVE_ARK, self.todo_el_texto())
        self.assertIn("***", self.todo_el_texto())

    def test_kling_jwt_y_llaves_no_aparecen(self):
        h, _ = self.plan("--proveedor", "kling-api")
        url = "https://p2-kling.klingai.com/kcdn/v.mp4"
        tokens = []

        def post(req):
            if req.get_method() == "POST":
                tokens.append(req.get_header("Authorization")[7:])
                self.assertIn("/image-to-video/kling-2.6", req.full_url)
                return 200, {"code": 0, "data": {"id": "k-1", "status": "submitted"}}

        def get(req):
            if req.get_method() == "GET" and "/tasks?task_ids=" in req.full_url:
                return 200, {"code": 0, "data": [{"id": "k-1", "status": "succeeded",
                                                  "outputs": [{"type": "video", "url": url}],
                                                  "billing": [{"amount": "0.21", "currency": "USD"}]}]}

        def bajar(req):
            if req.full_url == url:
                return 200, b"MP4"
        codigo, out = self.ejecutar(h, Falso([post, get, bajar]))
        self.assertEqual(codigo, 0, out)
        cab, carga, firma = tokens[0].split(".")
        relleno = lambda s: s + "=" * (-len(s) % 4)  # noqa: E731
        self.assertEqual(json.loads(base64.urlsafe_b64decode(relleno(carga)))["iss"], AK)
        esperada = base64.urlsafe_b64encode(hmac.new(SK.encode(), ("%s.%s" % (cab, carga)).encode(),
                                                     hashlib.sha256).digest()).rstrip(b"=").decode()
        self.assertEqual(firma, esperada)
        texto = out + self.todo_el_texto()
        for secreto in (AK, SK, tokens[0]):
            self.assertNotIn(secreto, texto)
        self.assertAlmostEqual(self.registro()[0]["costo_usd"], 0.21)

    def test_dominios_fuera_de_lista(self):
        permitidos = pr.HOSTS_API["seedance"]
        for mala in ("http://ark.ap-southeast.bytepluses.com/api/v3", "https://evil.com/x",
                     "https://ark.ap-southeast.bytepluses.com.evil.com/x", "https://u:p@ark.ap-southeast.bytepluses.com/",
                     "https://ark.ap-southeast.bytepluses.com:8443/", "file:///etc/passwd"):
            with self.assertRaises(pr.ErrorUso):
                pr.validar_url(mala, permitidos)
        pr.validar_url("https://ark.ap-southeast.bytepluses.com/api/v3/x", permitidos)

    def test_video_en_dominio_ajeno_no_se_descarga(self):
        h, _ = self.plan("--proveedor", "seedance", "--planos", "P01-01")
        falso = Falso(seedance_ok(video_url="https://evil.example.com/v.mp4", consultas_en_curso=0))
        codigo, out = self.ejecutar(h, falso)
        self.assertEqual(codigo, 2)
        self.assertFalse(any("evil" in r.full_url for r in falso.pedidos))
        self.assertEqual(self.registro()[0]["estado"], "error")
        self.assertIn("lista blanca", self.registro()[0]["motivo"])
        self.assertFalse(os.path.exists(os.path.join(self.raiz, "produccion", "EP01", "P01-01-1.mp4")))

    def test_descarga_fuera_de_produccion(self):
        with self.assertRaises(pr.ErrorUso):
            pr.descargar("https://x.bytepluses.com/v.mp4", pr.HOSTS_DESCARGA["seedance"],
                         os.path.join(self.raiz, "..", "fuera.mp4"), os.path.join(self.raiz, "produccion"))

    def test_kling_mcp_no_ejecuta(self):
        h, out = self.plan("--proveedor", "kling-mcp")
        self.assertIn("kling-mcp.md", out)
        falso = Falso([])
        codigo, out = self.ejecutar(h, falso)
        self.assertEqual(codigo, 1)
        self.assertEqual(falso.pedidos, [])

    def test_registrar_mcp(self):
        os.makedirs(os.path.join(self.raiz, "produccion", "EP01"), exist_ok=True)
        codigo, _ = _correr(["registrar", self.raiz, "--capitulo", "EP01", "--plano", "P01-04", "--estado", "ok",
                             "--archivo", "produccion/EP01/P01-04-1.mp4", "--costo", "0.3", "--modelo", "kling-2.6"])
        self.assertEqual(codigo, 0)
        self.assertEqual(self.registro()[0]["proveedor"], "kling-mcp")
        codigo, _ = _correr(["registrar", self.raiz, "--capitulo", "EP01", "--plano", "P01-04", "--estado", "ok",
                             "--archivo", "../fuera.mp4"])
        self.assertEqual(codigo, 1)


class TestSinCuadros(Base):
    """1: plan no falla sin cuadros, --sin-guardar no escribe y ejecutar se niega."""

    def setUp(self):
        super().setUp()
        shutil.rmtree(os.path.join(self.raiz, "produccion"))

    def test_plan_sin_ningun_cuadro(self):
        codigo, out = _correr(["plan", self.raiz, "--capitulo", "EP01"])
        self.assertEqual(codigo, 0, out)
        for plano in ("P01-01", "P01-06"):
            self.assertIn(plano, out)
        self.assertIn("falta el cuadro inicial de 6 planos", out)
        self.assertIn("Total estimado", out)

    def test_sin_guardar_no_escribe_nada(self):
        antes = sorted(os.listdir(self.raiz))
        codigo, out = _correr(["plan", self.raiz, "--capitulo", "EP01", "--sin-guardar"])
        self.assertEqual(codigo, 0, out)
        self.assertIn("No se guardó nada", out)
        self.assertIn("Total estimado", out)
        self.assertEqual(sorted(os.listdir(self.raiz)), antes)
        self.assertFalse(os.path.exists(os.path.join(self.raiz, "produccion")))

    def test_ejecutar_se_niega_sin_cuadros(self):
        codigo, out = _correr(["plan", self.raiz, "--capitulo", "EP01"])
        h = [f for f in os.listdir(os.path.join(self.raiz, "produccion"))][0][5:15]
        falso = Falso(seedance_ok())
        codigo, out = self.ejecutar(h, falso)
        self.assertEqual(codigo, 1)
        self.assertIn("Falta el cuadro inicial", out)
        self.assertEqual(falso.pedidos, [])
        self.assertEqual(self.registro(), [])


class TestProveedorPorPlano(Base):
    """2: «- Proveedor:» de prompts.md manda sobre serie.md; --proveedor fuerza todo."""

    def poner(self, plano, *lineas):
        ruta = os.path.join(self.raiz, "capitulos", "EP01", "prompts.md")
        with open(ruta, encoding="utf-8") as f:
            texto = f.read()
        marca = "## %s · " % plano
        i = texto.index(marca)
        fin = texto.index("\n", texto.index("- Duración:", i))
        texto = texto[:fin + 1] + "".join(l + "\n" for l in lineas) + texto[fin + 1:]
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto)

    def leer_plan(self, h):
        with open(os.path.join(self.raiz, "produccion", "plan-%s.json" % h), encoding="utf-8") as f:
            return json.load(f)

    def test_agrupa_por_proveedor(self):
        with open(os.path.join(self.raiz, "serie.md"), "a", encoding="utf-8") as f:
            f.write("- Producción: seedance\n")
        self.poner("P01-02", "- Proveedor: kling-api")
        h, out = self.plan()
        plan = self.leer_plan(h)
        self.assertEqual([t["proveedor"] for t in plan["trabajos"]], ["seedance", "kling-api", "seedance"])
        self.assertEqual(list(plan["proveedores"]), ["seedance", "kling-api"])
        self.assertIn("Subtotal seedance", out)
        self.assertIn("Subtotal kling-api: US$ 0,50 (1 video, 5 s cobrados)", out)
        self.assertLess(out.index("Proveedor: seedance"), out.index("Proveedor: kling-api"))
        # --proveedor fuerza todo el plan
        h2, _ = self.plan("--proveedor", "seedance")
        self.assertEqual({t["proveedor"] for t in self.leer_plan(h2)["trabajos"]}, {"seedance"})

    def test_modelo_por_plano(self):
        self.poner("P01-03", "- Proveedor: Kling API", "- Modelo: kling-2.1-master")
        h, _ = self.plan()
        t = self.leer_plan(h)["trabajos"][2]
        self.assertEqual((t["proveedor"], t["modelo"]), ("kling-api", "kling-2.1-master"))

    def test_proveedor_desconocido(self):
        self.poner("P01-01", "- Proveedor: sora")
        codigo, out = _correr(["plan", self.raiz, "--capitulo", "EP01", "--planos", "P01-01"])
        self.assertEqual(codigo, 1)
        self.assertIn("proveedor «sora» desconocido", out)

    def test_ejecutar_mixto(self):
        self.poner("P01-02", "- Proveedor: kling-api")
        self.poner("P01-03", "- Proveedor: kling-mcp")
        h, out = self.plan()
        url = "https://p2-kling.klingai.com/kcdn/v.mp4"

        def k_post(req):
            if req.get_method() == "POST" and "klingai.com" in req.full_url:
                return 200, {"code": 0, "data": {"id": "k-1"}}

        def k_get(req):
            if req.get_method() == "GET" and "/tasks?task_ids=" in req.full_url:
                return 200, {"code": 0, "data": [{"id": "k-1", "status": "succeeded",
                                                  "outputs": [{"type": "video", "url": url}]}]}

        def k_bajar(req):
            if req.full_url == url:
                return 200, b"MP4"
        falso = Falso([k_post, k_get, k_bajar] + seedance_ok(consultas_en_curso=0))
        codigo, out = self.ejecutar(h, falso)
        self.assertEqual(codigo, 0, out)
        self.assertIn("P01-03", out.split("kling-mcp")[1])
        filas = self.registro()
        self.assertEqual([(r["plano"], r["proveedor"]) for r in filas],
                         [("P01-01", "seedance"), ("P01-02", "kling-api")])


if __name__ == "__main__":
    unittest.main()
