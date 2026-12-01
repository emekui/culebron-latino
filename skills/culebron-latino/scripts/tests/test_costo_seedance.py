"""El costo de Seedance se calcula con los tokens que informa BytePlus."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import produccion  # noqa: E402


class CostoSeedance(unittest.TestCase):
    def test_costo_por_tokens(self):
        respuesta = {"status": "succeeded", "usage": {"total_tokens": 108900},
                     "content": {"video_url": "https://x.bytepluses.com/v.mp4"}}
        with mock.patch.dict(os.environ, {"BYTEPLUS_ARK_API_KEY": "falsa"}), \
                mock.patch.object(produccion, "pedir_json", return_value=respuesta):
            r = produccion.Seedance().consultar("cgt-1")
        self.assertEqual(r["fase"], "ok")
        self.assertAlmostEqual(r["costo"], 0.7623, places=3)

    def test_sin_tokens_no_inventa_costo(self):
        respuesta = {"status": "succeeded", "content": {"video_url": "https://x.bytepluses.com/v.mp4"}}
        with mock.patch.dict(os.environ, {"BYTEPLUS_ARK_API_KEY": "falsa"}), \
                mock.patch.object(produccion, "pedir_json", return_value=respuesta):
            r = produccion.Seedance().consultar("cgt-1")
        self.assertNotIn("costo", r)


if __name__ == "__main__":
    unittest.main()
