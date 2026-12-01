"""Pruebas de panel.py: servidor local, token, rutas seguras y vistas (unittest, sin dependencias)."""
import http.client
import json
import os
import shutil
import sys
import tempfile
import threading
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))

import panel  # noqa: E402

EJEMPLO = os.path.join(AQUI, "ejemplo")
PNG = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4"
       b"\x89\x00\x00\x00\rIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82")


class ConServidor(unittest.TestCase):
    """Copia el ejemplo a una carpeta temporal y levanta el panel en un hilo (puerto 0)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.raiz = os.path.join(self.tmp, "serie")
        shutil.copytree(EJEMPLO, self.raiz)
        # secreto fuera de la serie, para probar que no se puede leer
        self.secreto = os.path.join(self.tmp, "secreto.png")
        with open(self.secreto, "wb") as f:
            f.write(PNG)
        self.preparar()
        self.srv = panel.crear_servidor(self.raiz, 0, token="llave-de-prueba")
        self.puerto = self.srv.server_address[1]
        self.hilo = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.hilo.start()

    def preparar(self):
        pass

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def get(self, ruta, token="llave-de-prueba", host=None):
        c = http.client.HTTPConnection("127.0.0.1", self.puerto, timeout=10)
        if token is not None:
            ruta += ("&" if "?" in ruta else "?") + "t=" + token
        c.putrequest("GET", ruta, skip_host=True)
        c.putheader("Host", host or "127.0.0.1:%d" % self.puerto)
        c.endheaders()
        r = c.getresponse()
        cuerpo = r.read()
        c.close()
        return r.status, cuerpo.decode("utf-8", errors="replace"), r

    def snapshot(self):
        estado = {}
        for actual, _, archivos in os.walk(self.raiz):
            for a in archivos:
                p = os.path.join(actual, a)
                with open(p, "rb") as f:
                    estado[p] = f.read()
        return estado


class TestSeguridad(ConServidor):
    def test_sin_token_403(self):
        self.assertEqual(self.get("/", token=None)[0], 403)

    def test_token_invalido_403(self):
        self.assertEqual(self.get("/", token="otra")[0], 403)
        self.assertEqual(self.get("/costos", token="")[0], 403)

    def test_host_ajeno_403(self):
        self.assertEqual(self.get("/", host="evil.example:%d" % self.puerto)[0], 403)

    def test_path_traversal(self):
        for ruta in ("/archivo/../secreto.png", "/archivo/%2e%2e/secreto.png", "/archivo/..%2fsecreto.png",
                     "/archivo/capitulos/../../secreto.png", "/archivo//etc/passwd",
                     "/archivo/" + self.secreto.replace("/", "%2f")):
            estado = self.get(ruta)[0]
            self.assertIn(estado, (403, 404), ruta)

    def test_extension_no_permitida(self):
        self.assertEqual(self.get("/archivo/serie.md")[0], 403)

    def test_symlink_fuera_bloqueado(self):
        os.makedirs(os.path.join(self.raiz, "referencias"), exist_ok=True)
        enlace = os.path.join(self.raiz, "referencias", "fuga.png")
        try:
            os.symlink(self.secreto, enlace)
        except (OSError, NotImplementedError):
            self.skipTest("el sistema no permite symlinks")
        self.assertEqual(self.get("/archivo/referencias/fuga.png")[0], 404)

    def test_cabeceras_seguras(self):
        _, _, r = self.get("/")
        self.assertIn("default-src 'none'", r.getheader("Content-Security-Policy"))
        self.assertEqual(r.getheader("X-Frame-Options"), "DENY")

    def test_solo_escucha_en_localhost(self):
        self.assertEqual(self.srv.server_address[0], "127.0.0.1")


class TestVistas(ConServidor):
    def preparar(self):
        os.makedirs(os.path.join(self.raiz, "referencias"))
        with open(os.path.join(self.raiz, "referencias", "camila-soto-frente.png"), "wb") as f:
            f.write(PNG)

    def test_portada(self):
        antes = self.snapshot()
        estado, html, _ = self.get("/")
        self.assertEqual(estado, 200)
        self.assertIn("La llave del taller", html)
        self.assertIn("/capitulo/EP01", html)
        self.assertIn("Siguiente paso", html)
        self.assertIn("Revisión del guion", html)
        self.assertIn("Revisión final", html)
        self.assertIn("30/40", html)  # revision-guion.md
        self.assertIn("26/30", html)  # revision.md
        self.assertNotIn("http://", html.replace("http://127.0.0.1", ""))  # nada externo
        self.assertEqual(antes, self.snapshot(), "el panel no debe escribir en la serie")

    def test_fichas_con_imagen(self):
        estado, html, _ = self.get("/fichas")
        self.assertEqual(estado, 200)
        self.assertIn("Camila Soto", html)
        self.assertIn("thin scar on her chin", html)
        self.assertIn("/archivo/referencias/camila-soto-frente.png", html)
        estado, cuerpo, r = self.get("/archivo/referencias/camila-soto-frente.png")
        self.assertEqual(estado, 200)
        self.assertEqual(r.getheader("Content-Type"), "image/png")

    def test_capitulo(self):
        estado, html, _ = self.get("/capitulo/EP01")
        self.assertEqual(estado, 200)
        self.assertIn("P01-01", html)
        self.assertIn("Revisión automática", html)
        self.assertIn("Revisión del guion", html)
        self.assertIn("capitulos/EP01/revision-guion.md", html)
        self.assertIn("Revisión final (storyboard y prompts)", html)
        self.assertIn("Tu papá me dejó esto", html)
        self.assertEqual(self.get("/capitulo/EP99")[0], 404)
        self.assertEqual(self.get("/capitulo/..%2f..")[0], 404)

    def test_costos_sin_registro(self):
        estado, html, _ = self.get("/costos")
        self.assertEqual(estado, 200)
        self.assertIn("registro.jsonl", html)

    def test_costos_con_registro(self):
        os.makedirs(os.path.join(self.raiz, "produccion"))
        lineas = [
            {"id": "1", "capitulo": "EP01", "plano": "P01-01", "proveedor": "kling", "modelo": "v2",
             "estado": "aprobado", "costo_usd": 0.5, "archivo": "x.mp4", "fecha": "2026-12-01"},
            {"id": "2", "capitulo": "EP01", "plano": "P01-02", "proveedor": "<b>raro</b>", "modelo": "m",
             "estado": "rechazado", "costo_usd": 0.25, "archivo": None, "fecha": "2026-12-01"},
        ]
        with open(os.path.join(self.raiz, "produccion", "registro.jsonl"), "w", encoding="utf-8") as f:
            f.write("\n".join(json.dumps(x) for x in lineas) + "\nesto no es json\n")
        estado, html, _ = self.get("/costos")
        self.assertEqual(estado, 200)
        self.assertIn("0,75", html)
        self.assertIn("&lt;b&gt;raro&lt;/b&gt;", html)
        self.assertNotIn("<b>raro</b>", html)
        self.assertIn("1 líneas del registro", html)
        self.assertIn("1 de", self.get("/")[1])  # un plano generado en la portada


class TestEscape(ConServidor):
    def preparar(self):
        ruta = os.path.join(self.raiz, "serie.md")
        with open(ruta, encoding="utf-8") as f:
            texto = f.read()
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto.replace("# La llave del taller", "# La llave <script>alert(1)</script>", 1))

    def test_titulo_escapado(self):
        estado, html, _ = self.get("/")
        self.assertEqual(estado, 200)
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)


ARRAYAN = os.path.normpath(os.path.join(AQUI, "..", "..", "..", "..", "ejemplos", "la-deuda-del-arrayan"))


class TestTallerArrayan(ConServidor):
    """Vistas del taller con la serie de ejemplo completa (10 capítulos en la escaleta)."""

    def setUp(self):
        global EJEMPLO
        self._ejemplo, EJEMPLO = EJEMPLO, ARRAYAN
        try:
            super().setUp()
        finally:
            EJEMPLO = self._ejemplo

    def test_temporada_diez_capitulos(self):
        antes = self.snapshot()
        estado, html, _ = self.get("/temporada")
        self.assertEqual(estado, 200)
        for n in range(1, 11):
            self.assertIn('id="ep%02d"' % n, html)
            self.assertIn("Capítulo %d<" % n, html)
        for titulo in ("El cuchillo del arrayanal", "Lo que se debe"):
            self.assertIn(titulo, html)
        for campo in ("Arranque", "Quiere", "Choca con", "Giro", "Subidón", "Corte"):
            self.assertIn(campo, html)
        self.assertIn("Escalón 1 · capítulos 1 a 3", html)
        self.assertIn("Escalón 4 · capítulos 9 a 10", html)
        self.assertIn("/archivo/imagenes/ep01.jpg", html)
        self.assertIn("/capitulo/EP01", html)
        self.assertIn("Revisión del guion", html)
        self.assertEqual(self.get("/archivo/imagenes/ep10.jpg")[0], 200)
        self.assertNotIn("http://", html.replace("http://127.0.0.1", ""))
        self.assertEqual(antes, self.snapshot(), "el panel no debe escribir en la serie")

    def test_portada_enlaza_temporada_y_tarjetas(self):
        estado, html, _ = self.get("/")
        self.assertEqual(estado, 200)
        self.assertIn('href="/temporada?t=llave-de-prueba"', html)
        self.assertIn("Tarjetas que usa esta serie", html)
        self.assertIn("Cachetada y revancha", html)
        self.assertIn("Chiloé, la isla", html)

    def test_hilos(self):
        estado, html, _ = self.get("/hilos")
        self.assertEqual(estado, 200)
        for n in range(1, 10):
            self.assertIn("S-%02d" % n, html)
        self.assertIn('class="punto ambos"', html)  # S-01: se siembra y se cosecha en el 1
        self.assertIn("Ritmo de favores", html)
        self.assertIn("La marea temprana", html)
        self.assertNotIn("<script", html)

    def test_cachetadas(self):
        estado, html, _ = self.get("/cachetadas")
        self.assertEqual(estado, 200)
        self.assertIn("Lectura automática", html)
        for n in range(1, 11):
            self.assertIn('id="cachetada-ep%02d"' % n, html)
        self.assertIn("Rodrigo", html)
        self.assertIn("Sí, en público", html)

    def test_tarjetas_y_filtros(self):
        estado, html, _ = self.get("/tarjetas")
        self.assertEqual(estado, 200)
        self.assertIn("Ambiente", html)
        self.assertIn("tarjeta-ambientes-chile-chiloe-isla", html)
        self.assertIn("tarjeta-ambientes-mexico-hacienda-y-rancho", html)
        self.assertIn("tarjeta-tarjetas-cachetada-y-revancha", html)
        self.assertIn("La serie la nombra", html)
        self.assertIn("<table>", html)  # markdown con tablas renderizado
        estado, html, _ = self.get("/tarjetas?pais=chile&tipo=ambiente")
        self.assertEqual(estado, 200)
        self.assertIn("tarjeta-ambientes-chile-chiloe-isla", html)
        self.assertNotIn("tarjeta-ambientes-mexico-hacienda-y-rancho", html)
        self.assertNotIn("tarjeta-tarjetas-cachetada-y-revancha", html)
        estado, html, _ = self.get("/tarjetas?serie=1")
        self.assertIn("tarjeta-tarjetas-cachetada-y-revancha", html)
        self.assertNotIn("tarjeta-tarjetas-la-villana", html)
        # valores raros en los filtros se ignoran y se escapan
        estado, html, _ = self.get("/tarjetas?pais=%3Cscript%3E&tipo=..%2F..&ver=..%2F..%2Fsecreto")
        self.assertEqual(estado, 200)
        self.assertNotIn("<script>", html)
        self.assertNotIn("..%2F..%2Fsecreto", html)
        self.assertNotIn("../../secreto", html)
        self.assertNotIn(" open>", html)

    def test_traversal_sigue_bloqueado(self):
        for ruta in ("/archivo/../secreto.png", "/archivo/%2e%2e/secreto.png", "/archivo/imagenes/..%2f..%2fsecreto.png",
                     "/archivo/..%2f..%2fculebron-desarrollo%2ftarjetas%2fla-villana.md",
                     "/tarjetas/../../secreto.png", "/temporada/../secreto.png"):
            self.assertIn(self.get(ruta)[0], (403, 404), ruta)
        self.assertEqual(self.get("/temporada", token=None)[0], 403)
        self.assertEqual(self.get("/tarjetas", token="otra")[0], 403)


class TestTallerSerieDePrueba(ConServidor):
    """La serie mínima de pruebas no tiene escaleta ni biblia: las vistas igual responden."""

    def test_vistas_sin_escaleta(self):
        for ruta, texto in (("/temporada", "escaleta.md"), ("/hilos", "siembras"), ("/cachetadas", "escaleta.md"),
                            ("/tarjetas", "Ambiente")):
            estado, html, _ = self.get(ruta)
            self.assertEqual(estado, 200, ruta)
            self.assertIn(texto, html, ruta)
        self.assertIn("EP01", self.get("/temporada")[1])  # el capítulo con carpeta aparece igual

    def test_escaleta_con_html_escapada(self):
        with open(os.path.join(self.raiz, "escaleta.md"), "w", encoding="utf-8") as f:
            f.write("Escalones de temporada: EP01–EP02, <b>arranque</b>.\n\n"
                    "CAP 01 · «La <script>alert(1)</script>»\nArranque: algo **fuerte**.\nQuiere: x\n\n"
                    "CAP 02 · «Sin pago»\nArranque: nada.\n\n"
                    "## Siembras y cosechas\n\n| ID | Qué | Cap. siembra | Cap. cosecha |\n|---|---|---|---|\n"
                    "| S-01 | <img src=x> | 01 | 02 |\n")
        estado, html, _ = self.get("/temporada")
        self.assertEqual(estado, 200)
        self.assertNotIn("<script>", html)
        self.assertNotIn("<b>arranque", html)
        self.assertIn("<strong>fuerte</strong>", html)
        estado, html, _ = self.get("/hilos")
        self.assertIn("S-01", html)
        self.assertNotIn("<img src=x>", html)
        estado, html, _ = self.get("/cachetadas")
        self.assertIn("Falta el Subidón", html)
        self.assertIn("Falta el Corte", html)


class TestMarkdown(unittest.TestCase):
    def test_basico_y_escapado(self):
        import taller
        h = taller.md_a_html("# Título\n\n- uno **dos**\n  - tres\n1. a\n\n| a | b |\n|---|---|\n| <x> | `y` |\n\n"
                             "> cita\n\n[enlace](javascript:alert(1)) <script>")
        self.assertIn("<h3>Título</h3>", h)
        self.assertIn("<strong>dos</strong>", h)
        self.assertIn("<ul><li>uno <strong>dos</strong><ul><li>tres</li></ul></li></ul><ol>", h)
        self.assertIn("<td>&lt;x&gt;</td><td><code>y</code></td>", h)
        self.assertIn("<blockquote>", h)
        self.assertNotIn("javascript", h)
        self.assertNotIn("<script>", h)


class TestRutaSegura(unittest.TestCase):
    def test_rechaza(self):
        for rel in ("", "/etc/passwd", "../x.png", "a/../../x.png", "a//b.png", "x\x00.png"):
            self.assertIsNone(panel.ruta_segura(EJEMPLO, rel), rel)

    def test_acepta(self):
        self.assertTrue(panel.ruta_segura(EJEMPLO, "serie.md"))


if __name__ == "__main__":
    unittest.main()
