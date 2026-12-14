"""Pruebas de la herramienta previz (sin red externa: solo 127.0.0.1, puerto efímero)."""
import base64
import copy
import http.client
import json
import shutil
import struct
import sys
import tempfile
import threading
import time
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

    def test_trayectoria_valida_e_invalida(self):
        e = cargar_ejemplo()
        muestra = {"t": 0, "posicion": [0, 1.6, 6], "objetivo": [0, 1.2, 0], "focal_mm": 35}
        e["trayectorias"] = [{"id": "rec_001", "fps": 30, "muestras": [muestra, dict(muestra, t=1.5)]}]
        self.assertEqual(esquema.validate(e), [])
        for mutar in (lambda t: t.update(fps=60), lambda t: t.update(id="REC 1"), lambda t: t.update(muestras=t["muestras"][:1]), lambda t: t["muestras"][0].update(t=-1),
                      lambda t: t["muestras"][0].pop("focal_mm"), lambda t: t["muestras"][0].update(posicion=[0, 0]),
                      lambda t: t.update(extra=1), lambda t: t.pop("muestras")):
            malo = copy.deepcopy(e)
            mutar(malo["trayectorias"][0])
            self.assertTrue(esquema.validate(malo))

    def test_bool_no_es_numero(self):
        self._rechaza(lambda e: e["camara"].update(focal_mm=True))

    def test_vec3_longitud(self):
        self._rechaza(lambda e: e["objetos"][0].update(posicion=[0, 0]))


def vec3_ok(v):
    return isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v)


class TestManiquies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(AQUI / "web" / "maniquies_def.json", encoding="utf-8") as f:
            cls.defs = json.load(f)

    def tipos(self):
        return [k for k in self.defs if k.startswith("maniqui_")]

    def test_dos_tipos(self):
        self.assertEqual(sorted(self.tipos()), ["maniqui_cuadrupedo", "maniqui_humano"])

    def test_jerarquia_coherente(self):
        for t in self.tipos():
            arts = self.defs[t]["articulaciones"]
            nombres = [a["nombre"] for a in arts]
            self.assertEqual(len(nombres), len(set(nombres)), t)
            self.assertEqual(len([a for a in arts if a["padre"] is None]), 1, t)
            for a in arts:
                if a["padre"] is not None:
                    self.assertIn(a["padre"], nombres, f"{t}.{a['nombre']}")
                self.assertTrue(vec3_ok(a["desplazamiento"]), a["nombre"])
                for p in a.get("piezas", []):
                    self.assertIn(p["forma"], ("caja", "esfera", "cilindro", "cono"))
                    self.assertTrue(vec3_ok(p["dimensiones"]) and vec3_ok(p["desplazamiento"]))
            por_padre = {a["nombre"]: a["padre"] for a in arts}
            for n in nombres:  # sin ciclos
                visto, cur = set(), n
                while cur is not None:
                    self.assertNotIn(cur, visto, f"ciclo en {t}.{n}")
                    visto.add(cur)
                    cur = por_padre[cur]

    def test_presets_referencian_articulaciones_existentes(self):
        for t in self.tipos():
            d = self.defs[t]
            validas = {a["nombre"] for a in d["articulaciones"]} | {d["traslacion_raiz"]}
            for grupo in ("presets_cuerpo", "presets_mano"):
                for nombre, pose in d.get(grupo, {}).items():
                    for art, v in pose.items():
                        self.assertIn(art, validas, f"{t}.{grupo}.{nombre}.{art}")
                        self.assertTrue(vec3_ok(v), f"{t}.{nombre}.{art}")
            if t == "maniqui_humano":
                for n in ("de_pie", "brazos_en_t", "caminando", "corriendo", "sentado", "senalar_der"):
                    self.assertIn(n, d["presets_cuerpo"])
                for n in ("abierta", "puno", "senalar"):
                    self.assertIn(n, d["presets_mano"])
            else:
                for n in ("de_pie", "sentado", "caminando", "tumbado", "cola_alta"):
                    self.assertIn(n, d["presets_cuerpo"])

    def test_alturas_y_articulaciones_pedidas(self):
        self.assertEqual(self.defs["maniqui_humano"]["altura_defecto"], 1.75)
        self.assertEqual(self.defs["maniqui_cuadrupedo"]["altura_defecto"], 0.60)
        nombres = {a["nombre"] for a in self.defs["maniqui_humano"]["articulaciones"]}
        for lado in ("izq", "der"):
            for base in ("hombro", "codo", "muneca", "pulgar", "indice", "dedos", "cadera", "rodilla", "tobillo"):
                self.assertIn(f"{base}_{lado}", nombres)
        cuad = {a["nombre"] for a in self.defs["maniqui_cuadrupedo"]["articulaciones"]}
        for n in ("torso", "cuello", "cabeza", "cola_1", "cola_2", "cola_3", "hombro_del_izq", "codo_del_der",
                  "cadera_tras_izq", "rodilla_tras_der"):
            self.assertIn(n, cuad)

    def test_etiquetas_en_espanol_para_todo(self):
        for t in self.tipos():
            d = self.defs[t]
            for a in d["articulaciones"]:
                self.assertTrue(a.get("etiqueta"), f"{t}.{a['nombre']} sin etiqueta")
            self.assertTrue(d.get("etiqueta_traslacion_raiz"))
            for grupo in ("cuerpo", "mano"):
                presets = d.get(f"presets_{grupo}")
                if presets is None:
                    continue
                etiquetas = d.get(f"etiquetas_presets_{grupo}", {})
                self.assertEqual(sorted(etiquetas), sorted(presets), f"{t} etiquetas_presets_{grupo}")
        h = {a["nombre"]: a["etiqueta"] for a in self.defs["maniqui_humano"]["articulaciones"]}
        self.assertEqual(h["pulgar_izq"], "pulgar izquierdo")
        self.assertEqual(h["muneca_der"], "muñeca derecha")
        c = {a["nombre"]: a["etiqueta"] for a in self.defs["maniqui_cuadrupedo"]["articulaciones"]}
        self.assertEqual(c["rodilla_tras_der"], "rodilla trasera derecha")
        self.assertEqual(c["cola_1"], "cola (1)")
        self.assertEqual(self.defs["maniqui_humano"]["etiquetas_presets_mano"]["puno"], "puño")

    def test_gato_de_pie_cabe_en_altura(self):
        # Orejas incluidas: la parte mas alta de las piezas de la cabeza no debe pasar de 1.0 (fraccion de altura).
        d = self.defs["maniqui_cuadrupedo"]
        y = {}
        for a in d["articulaciones"]:
            base = a["desplazamiento"][1] + (y[a["padre"]] if a["padre"] else 0)
            y[a["nombre"]] = base
        cabeza = next(a for a in d["articulaciones"] if a["nombre"] == "cabeza")
        top = max(y["cabeza"] + p["desplazamiento"][1] + p["dimensiones"][1] / 2 for p in cabeza["piezas"])
        self.assertLessEqual(top, 1.0 + 1e-9)

    def test_ejemplos_validos(self):
        for nombre in ("bus_acera.json", "maniquies.json"):
            with open(AQUI / "ejemplos" / nombre, encoding="utf-8") as f:
                self.assertEqual(esquema.validate(json.load(f)), [], nombre)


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

    def test_14_ida_y_vuelta_maniqui_con_pose(self):
        with open(AQUI / "ejemplos" / "maniquies.json", encoding="utf-8") as f:
            e = json.load(f)
        self.assertEqual(self.pedir("PUT", "/api/escena", e)[0], 200)
        devuelto = json.loads(self.pedir("GET", "/api/escena")[1])
        self.assertEqual(devuelto["objetos"], e["objetos"])
        self.assertIn("hombro_der", devuelto["objetos"][1]["pose"])


HAY_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


class TestExportacion(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        (Path(self.tmp.name) / "rtvp_x").mkdir()
        self.srv = servidor.crear_servidor(self.tmp.name, "rtvp_x", TOMA, 0)
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"
        self.previz = self.srv.ctx.previz
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.tmp.cleanup()

    def post(self, ruta, cuerpo):
        req = urllib.request.Request(self.base + ruta, data=json.dumps(cuerpo).encode(), method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def iniciar(self, **kw):
        datos = {"trayectoria": "rec_001", "fps": 30, "ancho": 64, "alto": 36, "total": 10}
        datos.update(kw)
        return self.post("/api/export/iniciar", datos)

    def enviar(self, sid, indice, w=64, h=36):
        png = base64.b64encode(png_minimo(w, h)).decode()
        return self.post("/api/export/frame", {"sesion": sid, "indice": indice, "png_base64": png})

    def test_parametros_invalidos(self):
        for kw in ({"fps": 60}, {"fps": True}, {"ancho": 63}, {"alto": 35}, {"ancho": 14}, {"alto": 8}, {"ancho": 7682},
                   {"total": 0}, {"total": 3602}, {"total": "10"}, {"trayectoria": "../x"}):
            self.assertEqual(self.iniciar(**kw)[0], 400, kw)
        self.assertEqual(self.iniciar(total=3601)[0], 200)

    def test_sesion_invalida_o_inexistente(self):
        for sid in ("../..", "ZZZZZZZZZZZZ", "abc", "a" * 13, "..\\..\\x", 5, None):
            self.assertEqual(self.post("/api/export/cerrar", {"sesion": sid})[0], 400, sid)
            self.assertEqual(self.post("/api/export/cancelar", {"sesion": sid})[0], 400, sid)
        self.assertEqual(self.post("/api/export/cerrar", {"sesion": "0" * 12})[0], 404)

    def test_segunda_exportacion_simultanea_409_y_cancelar(self):
        s, r = self.iniciar()
        self.assertEqual(s, 200)
        sid = r["sesion"]
        carpeta = self.previz / "_iteraciones" / f"export_{sid}"
        self.assertTrue(carpeta.is_dir())
        self.assertEqual(self.iniciar()[0], 409)
        self.assertEqual(self.enviar(sid, 0)[0], 200)
        self.assertTrue((carpeta / "f_00000.png").is_file())
        self.assertEqual(self.post("/api/export/cancelar", {"sesion": sid})[0], 200)
        self.assertFalse(carpeta.exists())
        self.assertEqual(self.iniciar()[0], 200)  # ya se puede iniciar otra

    def test_frame_invalido(self):
        sid = self.iniciar()[1]["sesion"]
        self.assertEqual(self.enviar(sid, 0, 32, 18)[0], 400)  # tamaño distinto
        self.assertEqual(self.enviar(sid, 10)[0], 400)  # indice fuera de rango
        self.assertEqual(self.enviar(sid, -1)[0], 400)
        malo = base64.b64encode(b"no soy png").decode()
        self.assertEqual(self.post("/api/export/frame", {"sesion": sid, "indice": 0, "png_base64": malo})[0], 400)

    def test_faltan_fotogramas(self):
        sid = self.iniciar()[1]["sesion"]
        for i in range(10):
            if i != 4:
                self.assertEqual(self.enviar(sid, i)[0], 200)
        s, r = self.post("/api/export/cerrar", {"sesion": sid})
        self.assertEqual(s, 400)
        self.assertEqual(r["faltan"], [4])
        self.assertTrue((self.previz / "_iteraciones" / f"export_{sid}").is_dir())  # no se borra

    @unittest.skipUnless(HAY_FFMPEG, "ffmpeg/ffprobe no están en el PATH")
    def test_exportacion_completa_y_numeracion(self):
        for esperado in ("rec_001", "rec_002"):
            sid = self.iniciar()[1]["sesion"]
            for i in range(10):
                self.assertEqual(self.enviar(sid, i)[0], 200)
            s, r = self.post("/api/export/cerrar", {"sesion": sid})
            self.assertEqual(s, 200, r)
            self.assertTrue(r["ruta"].endswith(f"{esperado}.mp4"))
            self.assertEqual((r["ancho"], r["alto"], r["fps"], r["fotogramas"]), (64, 36, 30, 10))  # medidos por ffprobe
            self.assertAlmostEqual(r["duracion_s"], 10 / 30, places=2)
            mp4 = self.previz / "videos" / f"{esperado}.mp4"
            meta = json.loads((self.previz / "videos" / f"{esperado}.json").read_text(encoding="utf-8"))
            self.assertTrue(mp4.is_file())
            self.assertEqual(meta["fotogramas"], 10)
            self.assertEqual(meta["resolucion"], [64, 36])
            self.assertEqual(meta["ffprobe"]["streams"][0]["r_frame_rate"], "30/1")
            self.assertEqual(meta["ffprobe"]["streams"][0]["nb_read_frames"], "10")
            self.assertAlmostEqual(meta["duracion_s"], 10 / 30, places=2)
            flujo = meta["ffprobe"]["streams"][0]
            self.assertEqual((flujo.get("color_space"), flujo.get("color_range"), flujo.get("color_primaries")),
                             ("bt709", "tv", "bt709"))
            self.assertFalse((self.previz / "_iteraciones" / f"export_{sid}").exists())

    def llenar(self, sid, n=10):
        for i in range(n):
            self.assertEqual(self.enviar(sid, i)[0], 200)

    def test_sesion_caduca_sin_fotogramas(self):
        ctx = self.srv.ctx
        ahora = [1000.0]
        ctx.reloj = lambda: ahora[0]
        sid = self.iniciar()[1]["sesion"]
        carpeta = self.previz / "_iteraciones" / f"export_{sid}"
        ahora[0] += 59
        self.assertEqual(self.enviar(sid, 0)[0], 200)  # un fotograma reinicia el plazo
        ahora[0] += 59
        self.assertEqual(self.enviar(sid, 1)[0], 200)
        ahora[0] += 61
        self.assertEqual(self.enviar(sid, 2)[0], 404)
        self.assertFalse(carpeta.exists())
        self.assertEqual(self.iniciar()[0], 200)  # la sesión quedó libre

    def test_iniciar_libera_sesion_caducada(self):
        ctx = self.srv.ctx
        ahora = [0.0]
        ctx.reloj = lambda: ahora[0]
        sid = self.iniciar()[1]["sesion"]
        self.assertEqual(self.iniciar()[0], 409)
        ahora[0] += 61
        s, r = self.iniciar()
        self.assertEqual(s, 200)
        self.assertNotEqual(r["sesion"], sid)
        self.assertFalse((self.previz / "_iteraciones" / f"export_{sid}").exists())

    def test_limpieza_de_huerfanas_al_arrancar(self):
        huerfana = self.previz / "_iteraciones" / "export_aaaaaaaaaaaa"
        huerfana.mkdir()
        (huerfana / "f_00000.png").write_bytes(png_minimo())
        otro = self.previz / "_iteraciones" / "escena_20200101_000000.json"
        otro.write_text("{}", encoding="utf-8")
        srv2 = servidor.crear_servidor(self.tmp.name, "rtvp_x", TOMA, 0)
        srv2.server_close()
        self.assertFalse(huerfana.exists())
        self.assertTrue(otro.exists())  # solo se borran las carpetas export_*

    def test_fallo_de_ffmpeg_limpia_todo(self):
        self.srv.ctx.ffmpeg = str(Path(self.tmp.name) / "no_existe" / "ffmpeg.exe")
        self.srv.ctx.ffprobe = self.srv.ctx.ffprobe or "ffprobe"
        sid = self.iniciar()[1]["sesion"]
        self.llenar(sid)
        s, r = self.post("/api/export/cerrar", {"sesion": sid})
        self.assertEqual(s, 500, r)
        self.assertIn("ffmpeg", r["error"])
        self.assertEqual(list((self.previz / "videos").iterdir()), [])  # sin mp4 ni json parciales
        self.assertFalse((self.previz / "_iteraciones" / f"export_{sid}").exists())
        self.assertEqual(self.iniciar()[0], 200)  # sesión liberada

    @unittest.skipUnless(HAY_FFMPEG, "ffmpeg/ffprobe no están en el PATH")
    def test_ffprobe_roto_borra_el_mp4(self):
        self.srv.ctx.ffprobe = str(Path(self.tmp.name) / "no_existe" / "ffprobe.exe")
        sid = self.iniciar()[1]["sesion"]
        self.llenar(sid)
        s, r = self.post("/api/export/cerrar", {"sesion": sid})
        self.assertEqual(s, 500, r)
        self.assertEqual(list((self.previz / "videos").iterdir()), [])
        self.assertFalse((self.previz / "_iteraciones" / f"export_{sid}").exists())
        self.assertEqual(self.iniciar()[0], 200)

    def test_trayectorias_ida_y_vuelta_por_put_get(self):
        e = cargar_ejemplo()
        muestras = [{"t": i / 30, "posicion": [i * 0.1234, 1.6, 6], "objetivo": [0, 1.2, 0], "focal_mm": 20 + i} for i in range(5)]
        muestras = [dict(m, t=round(m["t"], 4), posicion=[round(v, 4) for v in m["posicion"]]) for m in muestras]
        e["trayectorias"] = [{"id": "rec_001", "fps": 30, "muestras": muestras}]
        req = urllib.request.Request(self.base + "/api/escena", data=json.dumps(e).encode(), method="PUT",
                                     headers={"Content-Type": "application/json"})
        self.assertEqual(urllib.request.urlopen(req).status, 200)
        with urllib.request.urlopen(self.base + "/api/escena") as r:
            self.assertEqual(json.loads(r.read())["trayectorias"], e["trayectorias"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
