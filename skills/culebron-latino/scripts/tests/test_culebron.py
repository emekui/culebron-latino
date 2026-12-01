"""Pruebas de culebron_lib, duracion.py y revisar.py (unittest, sin dependencias)."""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))

import culebron_lib as cl  # noqa: E402
import duracion  # noqa: E402
import revisar  # noqa: E402

EJEMPLO = os.path.join(AQUI, "ejemplo")
EP01 = os.path.join("capitulos", "EP01")


def _correr(main, argv):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(io.StringIO()):
        codigo = main(argv)
    return codigo, salida.getvalue()


class ConCopia(unittest.TestCase):
    """Cada prueba trabaja sobre una copia del ejemplo para poder romperla."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="culebron-")
        self.raiz = os.path.join(self.tmp, "serie")
        shutil.copytree(EJEMPLO, self.raiz)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def ruta(self, *partes):
        return os.path.join(self.raiz, *partes)

    def reemplazar(self, relativo, viejo, nuevo, veces=1):
        ruta = self.ruta(relativo)
        with open(ruta, encoding="utf-8") as f:
            texto = f.read()
        self.assertIn(viejo, texto, "el texto a reemplazar no está en %s" % relativo)
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto.replace(viejo, nuevo, veces))

    def escribir(self, relativo, texto):
        with open(self.ruta(relativo), "w", encoding="utf-8") as f:
            f.write(texto)

    def codigos(self, nivel=None):
        return [h["codigo"] for h in revisar.revisar(self.raiz) if nivel is None or h["nivel"] == nivel]


# ------------------------------------------------------------------ ejemplo limpio

class EjemploLimpio(unittest.TestCase):
    def test_revisar_sin_hallazgos(self):
        self.assertEqual(revisar.revisar(EJEMPLO), [])

    def test_revisar_cli_codigo_cero(self):
        codigo, salida = _correr(revisar.main, [EJEMPLO])
        self.assertEqual(codigo, 0)
        self.assertIn("Sin hallazgos", salida)

    def test_revisar_cli_json(self):
        codigo, salida = _correr(revisar.main, [EJEMPLO, "--capitulo", "EP01", "--json"])
        datos = json.loads(salida)
        self.assertEqual((codigo, datos["errores"], datos["hallazgos"]), (0, 0, []))

    def test_serie(self):
        s = cl.cargar_serie(EJEMPLO)
        self.assertEqual(s["titulo"], "La llave del taller")
        self.assertEqual((s["duracion_min"], s["duracion_max"], s["duracion_objetivo"]), (15, 30, 22.5))
        self.assertEqual(s["velocidad_habla"], 2.5)
        self.assertEqual(len(s["reglas"]), 2)
        self.assertEqual(s["advertencias"], [])

    def test_serie_por_defecto(self):
        with tempfile.TemporaryDirectory() as d:
            s = cl.cargar_serie(d)
        self.assertEqual((s["velocidad_habla"], s["duracion_objetivo"]), (2.5, 75))
        self.assertFalse(s["existe"])

    def test_listar_capitulos(self):
        self.assertEqual(cl.listar_capitulos(EJEMPLO), ["EP01"])

    def test_guion(self):
        g = cl.leer_guion(os.path.join(EJEMPLO, EP01, "guion.md"))
        self.assertEqual(g["advertencias"], [])
        self.assertEqual([e["id"] for e in g["escenas"]], ["EP01-E01", "EP01-E02"])
        e1 = g["escenas"][0]
        self.assertEqual((e1["int_ext"], e1["lugar"], e1["momento"]), ("INT.", "Taller de costura", "Noche"))
        tipos = [ln["tipo"] for ln in e1["lineas"]]
        self.assertEqual(tipos, ["marca", "accion", "dialogo", "dialogo", "accion", "marca"])
        self.assertEqual(e1["lineas"][2]["personaje"], "ERNESTO")
        self.assertEqual(e1["lineas"][2]["acotacion"], "cansado")
        vo = g["escenas"][1]["lineas"][1]
        self.assertEqual((vo["tipo"], vo["marca"], vo["personaje"]), ("dialogo", "VOZ EN OFF", "CAMILA"))
        # el comentario HTML no aparece
        self.assertFalse(any("Nota del autor" in ln["texto"] for e in g["escenas"] for ln in e["lineas"]))

    def test_storyboard(self):
        s = cl.leer_storyboard(os.path.join(EJEMPLO, EP01, "storyboard.md"))
        self.assertEqual(s["advertencias"], [])
        self.assertEqual(len(s["planos"]), 6)
        p = s["planos"][1]
        self.assertEqual((p["id"], p["escena"], p["duracion"], p["personajes"]), ("P01-02", "EP01-E01", 3.0, ["Ernesto"]))
        self.assertEqual(p["movimiento"], "fijo")
        self.assertEqual(p["lugar"], "Taller de costura, noche")
        self.assertEqual(s["planos"][5]["personajes"], [])

    def test_prompts(self):
        p = cl.leer_prompts(os.path.join(EJEMPLO, EP01, "prompts.md"))
        self.assertEqual(p["advertencias"], [])
        b = p["bloques"][3]
        self.assertEqual((b["id"], b["modo"], b["duracion"]), ("P01-04", "imagen a video", 2.5))
        self.assertEqual(b["referencias"], ["cuadro inicial P01-04"])
        self.assertIn("broad face", b["cuadro_inicial"])
        self.assertTrue(b["video"].startswith("Static shot"))

    def test_diseno_visual(self):
        d = cl.leer_diseno_visual(os.path.join(EJEMPLO, "diseno-visual.md"))
        self.assertEqual(sorted(d["personajes"]), ["Camila Soto", "Ernesto Ibarra"])
        self.assertTrue(d["personajes"]["Camila Soto"]["frase_continuidad"].startswith("34-year-old"))
        self.assertIn("Taller de costura", d["lugares"])
        self.assertIn("Llave de la bodega", d["objetos"])
        self.assertEqual(cl.resolver_personaje("CAMILA", d["personajes"]), "Camila Soto")
        self.assertIsNone(cl.resolver_personaje("Rodrigo", d["personajes"]))

    def test_estado_serie(self):
        e = cl.estado_serie(EJEMPLO)
        cap = e["capitulos"][0]
        self.assertEqual((cap["escenas"], cap["planos"], cap["prompts"]), (2, 6, 6))
        self.assertEqual(cap["duracion_planos"], 17.0)
        self.assertEqual(cap["revision"]["puntaje"], "26/30")
        self.assertEqual(cap["revision"]["veredicto"], "APROBADO")
        self.assertEqual(cap["siguiente"], "generación")
        json.dumps(e)  # serializable para el panel web


# ------------------------------------------------------------------ duración

class Duracion(ConCopia):
    def test_estimacion(self):
        r = duracion.calcular(os.path.join(EJEMPLO, EP01, "guion.md"))
        # 26 palabras / 2,5 + 3 párrafos de acción × 2 s
        self.assertEqual((r["palabras"], r["parrafos_accion"], r["segundos"]), (26, 3, 16.4))
        self.assertEqual(r["palabras_voz_en_off"], 10)
        self.assertEqual(r["porcentaje_voz_en_off"], 38.5)
        self.assertEqual(r["estado"], "dentro")
        self.assertEqual(r["marcas_sin_tiempo"]["SONIDO"], 1)

    def test_cli_texto_y_json(self):
        g = os.path.join(EJEMPLO, EP01, "guion.md")
        codigo, salida = _correr(duracion.main, [g])
        self.assertEqual(codigo, 0)
        self.assertIn("16,4 s", salida)
        self.assertIn("OK: dentro del rango", salida)
        codigo, salida = _correr(duracion.main, [g, "--json"])
        self.assertEqual(json.loads(salida)["segundos"], 16.4)

    def test_objetivo_se_pasa(self):
        codigo, salida = _correr(duracion.main, [os.path.join(EJEMPLO, EP01, "guion.md"), "--objetivo", "10"])
        self.assertEqual(codigo, 0)
        self.assertIn("se pasa", salida)

    def test_objetivo_falta(self):
        r = duracion.calcular(os.path.join(EJEMPLO, EP01, "guion.md"), objetivo=75)
        self.assertEqual(r["estado"], "falta")

    def test_velocidad_desde_serie(self):
        self.reemplazar("serie.md", "Velocidad de habla: 2,5", "Velocidad de habla: 2")
        r = duracion.calcular(self.ruta(EP01, "guion.md"))
        self.assertEqual(r["segundos_habla"], 13.0)

    def test_guion_inexistente(self):
        codigo, _ = _correr(duracion.main, [self.ruta("no-existe.md")])
        self.assertEqual(codigo, 2)


# ------------------------------------------------------------------ casos que deben fallar

class DebenFallar(ConCopia):
    def test_plano_sin_prompt(self):
        ruta = self.ruta(EP01, "prompts.md")
        with open(ruta, encoding="utf-8") as f:
            texto = f.read()
        ini = texto.index("## P01-03")
        fin = texto.index("## P01-04")
        self.escribir(os.path.join(EP01, "prompts.md"), texto[:ini] + texto[fin:])
        self.assertIn("plano-sin-prompt", self.codigos("error"))
        codigo, salida = _correr(revisar.main, [self.raiz])
        self.assertEqual(codigo, 1)
        self.assertIn("P01-03", salida)

    def test_bloque_sin_plano(self):
        self.reemplazar(os.path.join(EP01, "prompts.md"), "## P01-06", "## P01-07")
        c = self.codigos("error")
        self.assertIn("bloque-sin-plano", c)
        self.assertIn("plano-sin-prompt", c)

    def test_personaje_sin_ficha(self):
        self.reemplazar(os.path.join(EP01, "storyboard.md"), "Personaje Camila; Lugar", "Personaje Rodrigo; Lugar")
        hallazgos = [h for h in revisar.revisar(self.raiz) if h["codigo"] == "personaje-sin-ficha"]
        self.assertTrue(hallazgos)
        self.assertEqual(hallazgos[0]["nivel"], "error")
        self.assertEqual(hallazgos[0]["archivo"], os.path.join(EP01, "storyboard.md"))
        self.assertIsNotNone(hallazgos[0]["linea"])

    def test_id_plano_duplicado(self):
        self.reemplazar(os.path.join(EP01, "storyboard.md"), "## P01-03", "## P01-02")
        self.assertIn("id-duplicado", self.codigos("error"))

    def test_id_plano_mal_formado(self):
        self.reemplazar(os.path.join(EP01, "storyboard.md"), "## P01-05", "## P1-5")
        self.assertIn("id-plano", self.codigos("error"))

    def test_id_plano_de_otro_capitulo(self):
        self.reemplazar(os.path.join(EP01, "storyboard.md"), "## P01-05", "## P02-05")
        self.assertIn("id-plano", self.codigos("error"))

    def test_escena_inexistente(self):
        self.reemplazar(os.path.join(EP01, "storyboard.md"), "Escena: EP01-E02", "Escena: EP01-E09")
        self.assertIn("escena-inexistente", self.codigos("error"))

    def test_escena_duplicada_en_guion(self):
        self.reemplazar(os.path.join(EP01, "guion.md"), "## EP01-E02", "## EP01-E01")
        self.assertIn("id-duplicado", self.codigos("error"))

    def test_frase_de_continuidad_alterada(self):
        self.reemplazar(os.path.join(EP01, "prompts.md"), "arched eyebrows", "curved eyebrows")
        hallazgos = [h for h in revisar.revisar(self.raiz) if h["codigo"] == "frase-continuidad"]
        self.assertTrue(hallazgos)
        self.assertIn("Camila Soto", hallazgos[0]["mensaje"])

    def test_marca_desconocida(self):
        self.reemplazar(os.path.join(EP01, "guion.md"), "[SONIDO]", "[RUIDO]")
        self.assertIn("marca-desconocida", self.codigos("error"))

    def test_duracion_total_fuera_de_rango(self):
        self.reemplazar("serie.md", "15 a 30 s", "60 a 90 s")
        self.assertIn("duracion-total", self.codigos("aviso"))
        self.assertNotIn("duracion-total", self.codigos("error"))

    def test_plano_demasiado_largo(self):
        self.reemplazar(os.path.join(EP01, "storyboard.md"), "Duración: 4 s", "Duración: 8 s")
        self.assertIn("duracion-plano", self.codigos("aviso"))

    def test_escena_sin_planos(self):
        self.reemplazar(os.path.join(EP01, "storyboard.md"), "Escena: EP01-E02", "Escena: EP01-E01", veces=2)
        self.assertIn("escena-sin-planos", self.codigos("aviso"))

    def test_capitulo_inexistente(self):
        codigo, _ = _correr(revisar.main, [self.raiz, "--capitulo", "EP09"])
        self.assertEqual(codigo, 1)


# ------------------------------------------------------------------ tolerancia

class Tolerancia(ConCopia):
    def test_guion_desordenado_no_se_cae(self):
        self.escribir(os.path.join(EP01, "guion.md"),
                      "Texto suelto antes de todo\n# EP01 · Prueba\n## Notas\n## E3 int Patio\n"
                      "ROSA: Hola.\n[vo] TOMÁS: Pienso.\n[SONIDOS] algo\n```\ncodigo\n<!-- sin cerrar")
        g = cl.leer_guion(self.ruta(EP01, "guion.md"))
        self.assertEqual(g["escenas"][0]["id"], "EP01-E03")
        self.assertTrue(g["advertencias"])
        lineas = g["escenas"][0]["lineas"]
        self.assertEqual(lineas[1]["marca"], "VOZ EN OFF")
        self.assertTrue(lineas[2]["desconocida"])
        revisar.revisar(self.raiz)  # no debe lanzar excepciones

    def test_storyboard_estilo_skill(self):
        # variante del ejemplo de culebron-storyboard: «ESC03» y personaje solo en Continuidad
        self.escribir("sb.md", "## P01-07 · La cachetada\n- Escena: ESC03 · Salón del restaurante, noche\n"
                               "- Duración: 2 s\n- Tamaño: primer plano · Ángulo: frontal · Movimiento: fijo\n"
                               "- Continuidad: Personaje Valentina + Vestuario uniforme de mesera; rímel intacto.\n")
        p = cl.leer_storyboard(self.ruta("sb.md"))["planos"][0]
        self.assertEqual((p["escena"], p["lugar"], p["personajes"]), ("EP01-E03", "Salón del restaurante, noche", ["Valentina"]))
        self.assertEqual((p["tamano"], p["angulo"], p["movimiento"]), ("primer plano", "frontal", "fijo"))

    def test_archivos_vacios_o_inexistentes(self):
        self.escribir("vacio.md", "")
        for f in (cl.leer_guion, cl.leer_storyboard, cl.leer_prompts, cl.leer_diseno_visual):
            self.assertTrue(f(self.ruta("vacio.md"))["advertencias"])
            self.assertTrue(f(self.ruta("no-existe.md"))["advertencias"])

    def test_revision_en_carpeta_revision(self):
        os.remove(self.ruta(EP01, "revision.md"))
        os.makedirs(self.ruta("revision"))
        self.escribir(os.path.join("revision", "EP01-revision.md"), "| **Total** | **29/40** | |\n- Veredicto: CORREGIR\n")
        rev = cl.estado_serie(self.raiz)["capitulos"][0]["revision"]
        self.assertEqual((rev["puntaje"], rev["veredicto"]), ("29/40", "CORREGIR"))


class PersonajesAmbiguos(unittest.TestCase):
    """3: el alias se mira antes de declarar ambiguo un nombre, y la coincidencia exacta manda."""

    FICHAS = {
        "Elías Cárcamo": {"alias": ["Cárcamo"]},
        "Niño Cárcamo": {"alias": []},
        "Fermín Mansilla": {"alias": ["Señor del Arrayanal", "don Fermín"]},
        "Aurora Mansilla": {"alias": []},
    }

    def test_alias_exacto_gana_a_coincidencia_parcial(self):
        self.assertEqual(cl.resolver_personaje("CÁRCAMO", self.FICHAS), "Elías Cárcamo")
        self.assertEqual(cl.resolver_personaje("señor del arrayanal", self.FICHAS), "Fermín Mansilla")

    def test_parcial_en_dos_fichas_es_ambiguo(self):
        self.assertIsNone(cl.resolver_personaje("Mansilla", self.FICHAS))
        self.assertEqual(cl.candidatos_personaje("Mansilla", self.FICHAS), ["Fermín Mansilla", "Aurora Mansilla"])

    def test_parcial_por_alias(self):
        self.assertEqual(cl.resolver_personaje("Fermín", self.FICHAS), "Fermín Mansilla")
        self.assertEqual(cl.resolver_personaje("Arrayanal", self.FICHAS), "Fermín Mansilla")

    def test_exacta_con_nombre_de_ficha(self):
        fichas = {"Elías": {"alias": []}, "Elías Cárcamo": {"alias": []}}
        self.assertEqual(cl.resolver_personaje("ELÍAS", fichas), "Elías")
        self.assertEqual(cl.resolver_personaje("Elías Cárcamo", fichas), "Elías Cárcamo")

    def test_revisar_explica_la_ambiguedad(self):
        tmp = tempfile.mkdtemp(prefix="culebron-")
        try:
            raiz = os.path.join(tmp, "serie")
            shutil.copytree(EJEMPLO, raiz)
            with open(os.path.join(raiz, "diseno-visual.md"), "a", encoding="utf-8") as f:
                f.write("\n## Personaje · Camila Rojas\n- Frase de continuidad: `another woman`\n")
            h = [x for x in revisar.revisar(raiz) if x["codigo"] == "personaje-sin-ficha"]
            self.assertTrue(h)
            self.assertIn("ambiguo", h[0]["mensaje"])
            self.assertIn("Alias", h[0]["mensaje"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class PlanosDeManos(ConCopia):
    """8: «En cuadro: manos de X» o «Personajes: X (solo manos)» no piden frase de cara."""

    def preparar_manos(self, linea_storyboard, prompt):
        with open(self.ruta("diseno-visual.md"), "a", encoding="utf-8") as f:
            f.write("\n## Vestuario · Camila — delantal\n- Frase de continuidad: `grey work apron`\n")
        dv = open(self.ruta("diseno-visual.md"), encoding="utf-8").read()
        dv = dv.replace("- Estado EP01: delantal de taller en todas las escenas.\n",
                        "- Estado EP01: delantal de taller en todas las escenas.\n"
                        "- Frase de manos: `thin fingers with a silver thimble`\n")
        with open(self.ruta("diseno-visual.md"), "w", encoding="utf-8") as f:
            f.write(dv)
        sb = open(self.ruta(EP01, "storyboard.md"), encoding="utf-8").read()
        sb = sb.replace("- Continuidad: Personaje Camila; Lugar Taller de costura.",
                        linea_storyboard + "\n- Continuidad: Vestuario Camila delantal; Lugar Taller de costura.")
        with open(self.ruta(EP01, "storyboard.md"), "w", encoding="utf-8") as f:
            f.write(sb)
        pr = open(self.ruta(EP01, "prompts.md"), encoding="utf-8").read()
        inicio = pr.index("9:16 vertical detail shot from slightly above.")
        fin = pr.index("```", inicio)
        with open(self.ruta(EP01, "prompts.md"), "w", encoding="utf-8") as f:
            f.write(pr[:inicio] + prompt + "\n" + pr[fin:])

    def errores(self):
        return [(h["codigo"], h["mensaje"]) for h in revisar.revisar(self.raiz) if h["nivel"] == revisar.ERROR]

    def test_lectura_de_en_cuadro(self):
        self.escribir("sb.md", "## P01-01 · Manos\n- Escena: EP01-E01\n- Duración: 2 s\n"
                               "- En cuadro: manos de Elías, mano del niño\n"
                               "## P01-02 · Solo manos\n- Escena: EP01-E01\n- Duración: 2 s\n"
                               "- Personajes: Aurora, Elías (solo manos)\n")
        p1, p2 = cl.leer_storyboard(self.ruta("sb.md"))["planos"]
        self.assertEqual(p1["personajes"], [])
        self.assertEqual(p1["partes"], [{"personaje": "Elías", "parte": "manos"},
                                        {"personaje": "niño", "parte": "mano"}])
        self.assertEqual(p2["personajes"], ["Aurora"])
        self.assertEqual(p2["partes"], [{"personaje": "Elías", "parte": "manos"}])

    def test_sin_frase_de_cara_pero_con_manos_y_vestuario(self):
        self.preparar_manos("- En cuadro: manos de Camila",
                            "9:16 detail shot of thin fingers with a silver thimble guiding fabric, grey work apron, "
                            "narrow sewing workshop. No text.")
        self.assertEqual(self.errores(), [])

    def test_solo_manos_entre_parentesis(self):
        self.preparar_manos("- Personajes: Camila (solo manos)",
                            "9:16 detail shot of thin fingers with a silver thimble, grey work apron. No text.")
        self.assertEqual(self.errores(), [])

    def test_falta_frase_de_manos(self):
        self.preparar_manos("- En cuadro: manos de Camila", "9:16 detail shot. Hands, grey work apron. No text.")
        self.assertEqual([c for c, _ in self.errores()], ["frase-manos"])

    def test_falta_frase_de_vestuario(self):
        self.preparar_manos("- En cuadro: manos de Camila",
                            "9:16 detail shot of thin fingers with a silver thimble. No text.")
        self.assertEqual([c for c, _ in self.errores()], ["frase-vestuario"])

    def test_parte_de_personaje_sin_ficha(self):
        self.preparar_manos("- En cuadro: manos de Rodrigo", "9:16 detail shot. Hands. No text.")
        self.assertIn("personaje-sin-ficha", [c for c, _ in self.errores()])


class DosRevisiones(ConCopia):
    """9: revisión del guion en revision-guion.md y revisión final en revision.md."""

    def test_lee_las_dos(self):
        cap = cl.estado_serie(self.raiz)["capitulos"][0]
        self.assertEqual(cap["revision_guion"]["puntaje"], "30/40")
        self.assertEqual(cap["revision_guion"]["veredicto"], "APROBADO CON NOTAS")
        self.assertEqual(cap["revision"]["puntaje"], "26/30")
        self.assertTrue(cap["archivos"]["revision_guion"] and cap["archivos"]["revision"])
        self.assertEqual(cl.estado_serie(self.raiz)["resumen"]["revision_guion"], 1)

    def test_siguiente_paso(self):
        os.remove(self.ruta(EP01, "revision.md"))
        self.assertIn("revisión final", cl.estado_serie(self.raiz)["capitulos"][0]["siguiente"])
        for n in ("storyboard.md", "prompts.md", "revision-guion.md"):
            os.remove(self.ruta(EP01, n))
        self.assertEqual(cl.estado_serie(self.raiz)["capitulos"][0]["siguiente"],
                         "revisión del guion (culebron-revision)")
        self.escribir(os.path.join(EP01, "revision-guion.md"), "- Puntaje: 28/40\n- Veredicto: APROBADO\n")
        self.assertEqual(cl.estado_serie(self.raiz)["capitulos"][0]["siguiente"], "storyboard (culebron-storyboard)")

    def test_revision_guion_en_carpeta_revision(self):
        os.remove(self.ruta(EP01, "revision-guion.md"))
        os.makedirs(self.ruta("revision"))
        self.escribir(os.path.join("revision", "EP01-revision-guion.md"), "- Puntaje: 21/40\n- Veredicto: CORREGIR\n")
        rev = cl.estado_serie(self.raiz)["capitulos"][0]["revision_guion"]
        self.assertEqual((rev["puntaje"], rev["veredicto"]), ("21/40", "CORREGIR"))


if __name__ == "__main__":
    unittest.main()
