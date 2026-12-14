"""Pruebas de la herramienta previz (sin red externa: solo 127.0.0.1, puerto efímero)."""
import base64
import copy
import http.client
import json
import struct
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import zlib
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import esquema  # noqa: E402
import servidor  # noqa: E402

TOMA = "05_escenas/ESC_001_prueba/01_toma"


def cargar_ejemplo():
    with open(AQUI / "ejemplos" / "bus_acera.json", encoding="utf-8") as f:
        return json.load(f)


def png_minimo(w=4, h=3):
    def chunk(tipo, datos):
        c = struct.pack(">I", len(datos)) + tipo + datos
        return c + struct.pack(">I", zlib.crc32(tipo + datos) & 0xFFFFFFFF)
    crudo = b"".join(b"\x00" + b"\xff\x00\x00" * w for _ in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(crudo)) + chunk(b"IEND", b""))


class TestEsquema(unittest.TestCase):
    def test_ejemplo_valido(self):
        self.assertEqual(esquema.validate(cargar_ejemplo()), [])

    def _rechaza(self, mutar):
        e = cargar_ejemplo()
        mutar(e)
        self.assertTrue(esquema.validate(e))

    def test_color_invalido(self):
        self._rechaza(lambda e: e["objetos"][0].update(color="rojo"))

    def test_falta_camara(self):
        self._rechaza(lambda e: e.pop("camara"))

    def test_tipo_desconocido(self):
        self._rechaza(lambda e: e["objetos"][0].update(tipo="dragon"))

    def test_propiedad_extra(self):
        self._rechaza(lambda e: e["objetos"][0].update(extra=1))

    def test_focal_fuera_de_rango(self):
        self._rechaza(lambda e: e["camara"].update(focal_mm=7))
        self._rechaza(lambda e: e["camara"].update(focal_mm=601))

    def test_anidado_invalido(self):
        def m(e):
            bus = next(o for o in e["objetos"] if o["id"] == "bus")
            bus["hijos"][0]["color"] = "#12"
        self._rechaza(m)

    def test_bool_no_es_numero(self):
        self._rechaza(lambda e: e["camara"].update(focal_mm=True))

    def test_vec3_longitud(self):
        self._rechaza(lambda e: e["objetos"][0].update(posicion=[0, 0]))


class TestRutas(unittest.TestCase):
    def test_ruta_segura(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(servidor.ruta_segura(d, "a", "b.txt").is_relative_to(Path(d).resolve()))
            with self.assertRaises(servidor.ErrorPrevis):
                servidor.ruta_segura(d, "..", "x")
            with self.assertRaises(servidor.ErrorPrevis):
                servidor.ruta_segura(d, "a/../../x")
            with self.assertRaises(servidor.ErrorPrevis):
                servidor.ruta_segura(d, str(Path(d).resolve().parent))

    def test_toma_fuera_del_patron_y_dentro(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "rtvp_x").mkdir()
            for mala in ("otra/carpeta", "../fuera", "05_escenas/ESC_1_x/01_a", "05_escenas/ESC_001_X/01_a"):
                with self.assertRaises(servidor.ErrorPrevis, msg=mala):
                    servidor.Contexto(d, "rtvp_x", mala)
            ctx = servidor.Contexto(d, "rtvp_x", TOMA)
            for sub in ("capturas", "videos", "_iteraciones"):
                self.assertTrue((ctx.previz / sub).is_dir())
            with self.assertRaises(servidor.ErrorPrevis):
                servidor.Contexto(d, "no_existe", TOMA)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        (Path(cls.tmp.name) / "rtvp_x").mkdir()
        cls.srv = servidor.crear_servidor(cls.tmp.name, "rtvp_x", TOMA, 0)
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        cls.previz = cls.srv.ctx.previz
        cls.hilo = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.hilo.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def pedir(self, metodo, ruta, cuerpo=None):
        datos = None if cuerpo is None else (cuerpo if isinstance(cuerpo, bytes) else json.dumps(cuerpo).encode())
        req = urllib.request.Request(self.base + ruta, data=datos, method=metodo,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, r.read(), r.headers
        except urllib.error.HTTPError as e:
            return e.code, e.read(), e.headers

    def test_01_estado_y_escena_inexistente(self):
        s, b, _ = self.pedir("GET", "/api/estado")
        self.assertEqual(s, 200)
        est = json.loads(b)
        self.assertEqual(est["proyecto"], "rtvp_x")
        self.assertFalse(est["escena_existe"])
        self.assertIsNone(est["referencia"])
        self.assertEqual(self.pedir("GET", "/api/escena")[0], 404)

    def test_02_put_valido_y_respaldo(self):
        e = cargar_ejemplo()
        s, b, _ = self.pedir("PUT", "/api/escena", e)
        self.assertEqual(s, 200)
        self.assertIsNone(json.loads(b)["respaldo"])
        self.assertTrue((self.previz / "escena.json").is_file())
        e2 = copy.deepcopy(e)
        e2["camara"]["focal_mm"] = 50
        s, b, _ = self.pedir("PUT", "/api/escena", e2)
        self.assertEqual(s, 200)
        self.assertIsNotNone(json.loads(b)["respaldo"])
        self.assertEqual(len(list((self.previz / "_iteraciones").glob("escena_*.json"))), 1)
        s, b, _ = self.pedir("GET", "/api/escena")
        self.assertEqual(json.loads(b)["camara"]["focal_mm"], 50)

    def test_03_put_invalido_no_toca_disco(self):
        antes = (self.previz / "escena.json").read_bytes() if (self.previz / "escena.json").exists() else None
        n_antes = len(list((self.previz / "_iteraciones").iterdir()))
        mala = cargar_ejemplo()
        mala["objetos"][0]["color"] = "x"
        s, b, _ = self.pedir("PUT", "/api/escena", mala)
        self.assertEqual(s, 400)
        self.assertTrue(json.loads(b)["errores"])
        despues = (self.previz / "escena.json").read_bytes() if (self.previz / "escena.json").exists() else None
        self.assertEqual(antes, despues)
        self.assertEqual(n_antes, len(list((self.previz / "_iteraciones").iterdir())))
        self.assertEqual(self.pedir("PUT", "/api/escena", b"no es json")[0], 400)

    def test_04_captura(self):
        png = png_minimo(4, 3)
        s, b, _ = self.pedir("POST", "/api/captura", {"png_base64": base64.b64encode(png).decode()})
        self.assertEqual(s, 200)
        r = json.loads(b)
        self.assertEqual((r["ancho"], r["alto"]), (4, 3))
        self.assertTrue(r["ruta"].endswith("cap_001.png"))
        s, b, _ = self.pedir("POST", "/api/captura", {"png_base64": "data:image/png;base64," + base64.b64encode(png).decode()})
        self.assertEqual(s, 200)
        self.assertTrue(json.loads(b)["ruta"].endswith("cap_002.png"))
        self.assertEqual((self.previz / "capturas" / "cap_002.png").read_bytes(), png)

    def test_05_captura_no_png(self):
        s, _, _ = self.pedir("POST", "/api/captura", {"png_base64": base64.b64encode(b"hola mundo").decode()})
        self.assertEqual(s, 400)
        self.assertEqual(self.pedir("POST", "/api/captura", {"png_base64": "!!!"})[0], 400)
        self.assertEqual(self.pedir("POST", "/api/captura", {"otro": 1})[0], 400)

    def test_06_estaticos(self):
        s, b, h = self.pedir("GET", "/")
        self.assertEqual(s, 200)
        self.assertIn(b"<html", b)
        self.assertEqual(h["Cache-Control"], "no-store")
        s, _, h = self.pedir("GET", "/app.js")
        self.assertEqual((s, h["Content-Type"]), (200, "text/javascript"))
        for fuera in ("/../servidor.py", "/%2e%2e/servidor.py", "/..%5cservidor.py", "/no_existe.js"):
            self.assertEqual(self.pedir("GET", fuera)[0], 404, fuera)

    def test_07_referencia(self):
        self.assertEqual(self.pedir("GET", "/api/referencia")[0], 404)
        png = png_minimo()
        (self.previz / "referencia.png").write_bytes(png)
        s, b, h = self.pedir("GET", "/api/referencia")
        self.assertEqual((s, b, h["Content-Type"]), (200, png, "image/png"))
        self.assertEqual(json.loads(self.pedir("GET", "/api/estado")[1])["referencia"], "referencia.png")

    def _crudo(self, metodo, ruta, cabeceras, cuerpo=None, host=None):
        puerto = self.srv.server_address[1]
        c = http.client.HTTPConnection("127.0.0.1", puerto, timeout=5)
        c.putrequest(metodo, ruta, skip_host=True)
        c.putheader("Host", host if host is not None else f"127.0.0.1:{puerto}")
        for k, v in cabeceras.items():
            c.putheader(k, v)
        c.endheaders(cuerpo)
        r = c.getresponse()
        r.read()
        c.close()
        return r.status

    def test_08_host_ajeno(self):
        self.assertEqual(self._crudo("GET", "/api/estado", {}, host="evil.example:80"), 403)
        puerto = self.srv.server_address[1]
        self.assertEqual(self._crudo("GET", "/api/estado", {}, host=f"localhost:{puerto}"), 200)

    def test_09_origin_ajeno_y_content_type(self):
        cuerpo = json.dumps({"png_base64": "AAAA"}).encode()
        cab = {"Content-Type": "application/json", "Content-Length": str(len(cuerpo))}
        self.assertEqual(self._crudo("POST", "/api/captura", {**cab, "Origin": "http://evil.example"}, cuerpo), 403)
        cab_txt = {"Content-Type": "text/plain", "Content-Length": str(len(cuerpo))}
        self.assertEqual(self._crudo("POST", "/api/captura", cab_txt, cuerpo), 415)
        puerto = self.srv.server_address[1]
        ok = self._crudo("POST", "/api/captura", {**cab, "Origin": f"http://127.0.0.1:{puerto}"}, cuerpo)
        self.assertEqual(ok, 400)  # pasa los controles; el PNG no es válido

    def test_10_content_length_invalido(self):
        base = {"Content-Type": "application/json"}
        self.assertIn(self._crudo("PUT", "/api/escena", {**base, "Content-Length": "-5"}), (400, 411))
        self.assertIn(self._crudo("PUT", "/api/escena", {**base, "Content-Length": "abc"}), (400, 411))
        self.assertEqual(self._crudo("PUT", "/api/escena", base), 411)
        self.assertEqual(self._crudo("PUT", "/api/escena", {**base, "Transfer-Encoding": "chunked"}, b"0\r\n\r\n"), 411)

    def test_11_nan_en_put(self):
        e = json.dumps(cargar_ejemplo()).replace('"focal_mm": 20', '"focal_mm": NaN').encode()
        self.assertIn(b"NaN", e)
        self.assertEqual(self.pedir("PUT", "/api/escena", e)[0], 400)
        e = json.dumps(cargar_ejemplo()).replace('"focal_mm": 20', '"focal_mm": Infinity').encode()
        self.assertEqual(self.pedir("PUT", "/api/escena", e)[0], 400)

    def test_12_byte_nulo_en_ruta(self):
        self.assertIn(self._crudo("GET", "/app.js%00.png", {}), (400, 404))
        self.assertEqual(self.pedir("GET", "/api/estado")[0], 200)  # el servidor sigue vivo

    def test_13_ida_y_vuelta_campos_futuros(self):
        e = cargar_ejemplo()
        e["objetos"].append({"id": "gato", "tipo": "maniqui_cuadrupedo", "posicion": [0, 0, 0],
                             "altura_m": 0.6, "pose": {"cuello": [10, 0, 5]}, "archivo": "modelos/gato.glb"})
        self.assertEqual(self.pedir("PUT", "/api/escena", e)[0], 200)
        devuelto = json.loads(self.pedir("GET", "/api/escena")[1])
        self.assertEqual(devuelto["objetos"][-1], e["objetos"][-1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
