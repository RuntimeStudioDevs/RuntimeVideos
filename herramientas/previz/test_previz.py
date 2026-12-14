"""Pruebas de la herramienta previz (sin red externa: solo 127.0.0.1, puerto efímero)."""
import base64
import copy
import http.client
import json
import os
import shutil
import subprocess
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

    def test_color_plano_en_objeto_modelo(self):
        e = cargar_ejemplo()
        e["objetos"].append({"id": "coche", "tipo": "modelo", "posicion": [0, 0, 0], "archivo": "modelos/coche.glb",
                             "altura_m": 1.4, "color": "#9a9a9a", "color_plano": True})
        self.assertEqual(esquema.validate(e), [])
        e["objetos"][-1]["color_plano"] = "si"
        self.assertTrue(esquema.validate(e))
        e["objetos"][-1]["color_plano"] = True
        for malo in ("coche.glb", "modelos/../x.glb", "modelos/Coche.glb", "modelos/a b.glb", "modelos/a.exe", "modelos/sub/a.glb", "/modelos/a.glb"):
            e["objetos"][-1]["archivo"] = malo
            self.assertTrue(esquema.validate(e), malo)
        for bueno in ("modelos/a.glb", "modelos/mi-modelo_2.gltf", "modelos/x.obj"):
            e["objetos"][-1]["archivo"] = bueno
            self.assertEqual(esquema.validate(e), [], bueno)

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


def glb_minimo():
    doc = json.dumps({"asset": {"version": "2.0"}}).encode()
    doc += b" " * (-len(doc) % 4)
    cuerpo = struct.pack("<II", len(doc), 0x4E4F534A) + doc
    return struct.pack("<4sII", b"glTF", 2, 12 + len(cuerpo)) + cuerpo


OBJ_MINIMO = b"v 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n"


class TestModelos(unittest.TestCase):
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

    def pedir(self, metodo, ruta, cuerpo=None):
        datos = None if cuerpo is None else json.dumps(cuerpo).encode()
        req = urllib.request.Request(self.base + ruta, data=datos, method=metodo, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, r.read(), r.headers
        except urllib.error.HTTPError as e:
            return e.code, e.read(), e.headers

    def subir(self, nombre, datos):
        s, b, _ = self.pedir("POST", "/api/modelo", {"nombre": nombre, "base64": base64.b64encode(datos).decode()})
        return s, json.loads(b)

    def test_subir_glb_obj_y_servirlos(self):
        glb = glb_minimo()
        s, r = self.subir("Coche.GLB", glb)
        self.assertEqual((s, r["archivo"]), (200, "modelos/coche.glb"))
        self.assertEqual((self.previz / "modelos" / "coche.glb").read_bytes(), glb)
        s, r = self.subir("caja.obj", OBJ_MINIMO)
        self.assertEqual((s, r["archivo"]), (200, "modelos/caja.obj"))
        s, b, h = self.pedir("GET", "/api/modelos/coche.glb")
        self.assertEqual((s, b, h["Content-Type"]), (200, glb, "model/gltf-binary"))
        self.assertEqual(self.pedir("GET", "/api/modelos/caja.obj")[2]["Content-Type"], "text/plain")
        s, b, _ = self.pedir("GET", "/api/modelos")
        self.assertEqual(json.loads(b)["modelos"], [{"nombre": "caja.obj", "valido": True}, {"nombre": "coche.glb", "valido": True}])
        self.assertEqual(self.pedir("GET", "/api/modelos/no_existe.glb")[0], 404)

    def test_gltf_valido_con_datos_incrustados(self):
        gltf = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": 3, "uri": "data:application/octet-stream;base64,AAAA"}]}
        self.assertEqual(self.subir("a.gltf", json.dumps(gltf).encode())[0], 200)

    def test_gltf_con_recursos_externos_400(self):
        for clave in ("buffers", "images"):
            gltf = {"asset": {"version": "2.0"}, clave: [{"byteLength": 3, "uri": "externo.bin"}]}
            s, r = self.subir("a.gltf", json.dumps(gltf).encode())
            self.assertEqual(s, 400)
            self.assertIn("externo", r["error"])
        self.assertEqual(self.subir("b.gltf", b"{\"sin\": 1}")[0], 400)
        self.assertEqual(self.subir("c.gltf", b"no json")[0], 400)

    def test_extension_y_firma_invalidas(self):
        self.assertEqual(self.subir("virus.exe", b"MZ")[0], 400)
        self.assertEqual(self.subir("sin_extension", OBJ_MINIMO)[0], 400)
        self.assertEqual(self.subir("a.glb", b"esto no es glb")[0], 400)
        self.assertEqual(self.subir("a.obj", b"hola mundo\n")[0], 400)
        self.assertEqual(self.subir("a.obj", b"\xff\xfe\x00v 0 0 0")[0], 400)
        s, _, _ = self.pedir("POST", "/api/modelo", {"nombre": "a.obj", "base64": "!!!"})
        self.assertEqual(s, 400)
        self.assertFalse((self.previz / "modelos").exists() and list((self.previz / "modelos").iterdir()))

    def test_nombre_saneado_y_colision(self):
        s, r = self.subir("../../etc/Mi Modelo (v2).OBJ", OBJ_MINIMO)
        self.assertEqual((s, r["archivo"]), (200, "modelos/mi_modelo_v2.obj"))
        s, r = self.subir("..\\..\\otro\\Mi Modelo (v2).obj", OBJ_MINIMO)
        self.assertEqual(r["archivo"], "modelos/mi_modelo_v2_2.obj")
        self.assertEqual(self.subir("mi modelo (v2).obj", OBJ_MINIMO)[1]["archivo"], "modelos/mi_modelo_v2_3.obj")
        self.assertEqual(self.subir(".obj", OBJ_MINIMO)[1]["archivo"], "modelos/modelo.obj")
        self.assertEqual(sorted(p.name for p in (self.previz / "modelos").iterdir()),
                         ["mi_modelo_v2.obj", "mi_modelo_v2_2.obj", "mi_modelo_v2_3.obj", "modelo.obj"])
        self.assertFalse((Path(self.tmp.name) / "rtvp_x" / "etc").exists())

    def test_nombres_reservados_de_windows(self):
        gltf = json.dumps({"asset": {"version": "2.0"}}).encode()
        casos = [("con.glb", glb_minimo(), "modelos/modelo_con.glb"), ("NUL.obj", OBJ_MINIMO, "modelos/modelo_nul.obj"),
                 ("com1.gltf", gltf, "modelos/modelo_com1.gltf"), ("LPT9.OBJ", OBJ_MINIMO, "modelos/modelo_lpt9.obj"),
                 ("aux.obj", OBJ_MINIMO, "modelos/modelo_aux.obj"), ("com10.obj", OBJ_MINIMO, "modelos/com10.obj")]
        for nombre, datos, esperado in casos:
            s, r = self.subir(nombre, datos)
            self.assertEqual((s, r["archivo"]), (200, esperado), nombre)

    def test_nombre_largo_y_extremos(self):
        s, r = self.subir("a" * 200 + ".obj", OBJ_MINIMO)
        self.assertEqual(r["archivo"], "modelos/" + "a" * 64 + ".obj")
        self.assertEqual(self.subir("mi--.obj", OBJ_MINIMO)[1]["archivo"], "modelos/mi.obj")
        self.assertEqual(self.subir("...obj", OBJ_MINIMO)[1]["archivo"], "modelos/modelo.obj")
        self.assertEqual(self.subir("--__.obj", OBJ_MINIMO)[1]["archivo"], "modelos/modelo_2.obj")
        largo = "x" * 63 + "-" + "y" * 10 + ".obj"  # tras recortar a 64 queda un guion al final
        self.assertEqual(self.subir(largo, OBJ_MINIMO)[1]["archivo"], "modelos/" + "x" * 63 + ".obj")

    def test_gltf_externo_colocado_a_mano_se_marca_invalido(self):
        carpeta = self.previz / "modelos"
        carpeta.mkdir()
        (carpeta / "malo.gltf").write_text(json.dumps({"asset": {"version": "2.0"}, "buffers": [{"byteLength": 1, "uri": "x.bin"}]}), encoding="utf-8")
        (carpeta / "bueno.gltf").write_text(json.dumps({"asset": {"version": "2.0"}}), encoding="utf-8")
        s, b, _ = self.pedir("GET", "/api/modelos")
        lista = {m["nombre"]: m for m in json.loads(b)["modelos"]}
        self.assertTrue(lista["bueno.gltf"]["valido"])
        self.assertFalse(lista["malo.gltf"]["valido"])
        self.assertIn("externo", lista["malo.gltf"]["motivo"])
        s, b, _ = self.pedir("GET", "/api/modelos/malo.gltf")
        self.assertEqual(s, 422)
        self.assertIn("no válido", json.loads(b)["error"])
        self.assertEqual(self.pedir("GET", "/api/modelos/bueno.gltf")[0], 200)

    def test_json_muy_profundo_da_400_sin_caerse(self):
        self.assertEqual(self.subir("p.gltf", b"[" * 100000)[0], 400)
        self.assertEqual(self.subir("q.gltf", b'{"a":' * 50000)[0], 400)
        req = urllib.request.Request(self.base + "/api/escena", data=b"[" * 100000, method="PUT", headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as cm:
            urllib.request.urlopen(req)
        self.assertEqual(cm.exception.code, 400)
        self.assertEqual(self.pedir("GET", "/api/estado")[0], 200)

    def test_tmp_huerfano_se_borra_al_arrancar_y_se_ignora_en_la_lista(self):
        carpeta = self.previz / "modelos"
        carpeta.mkdir()
        (carpeta / "x.glb.tmp").write_bytes(b"parcial")
        srv2 = servidor.crear_servidor(self.tmp.name, "rtvp_x", TOMA, 0)
        srv2.server_close()
        self.assertFalse((carpeta / "x.glb.tmp").exists())
        (carpeta / "y.obj.tmp").write_bytes(b"parcial")
        self.assertEqual(json.loads(self.pedir("GET", "/api/modelos")[1])["modelos"], [])
        self.subir("a.obj", OBJ_MINIMO)
        self.assertEqual([p.name for p in carpeta.iterdir() if p.name.endswith(".tmp")], ["y.obj.tmp"])  # la subida no deja .tmp

    def test_error_interno_responde_500_json(self):
        def roto():
            raise ZeroDivisionError("prueba")
        self.srv.ctx.listar_modelos = roto
        s, b, _ = self.pedir("GET", "/api/modelos")
        self.assertEqual(s, 500)
        self.assertIn("error", json.loads(b))
        self.assertEqual(self.pedir("GET", "/api/estado")[0], 200)

    def test_traversal_en_get(self):
        self.subir("a.obj", OBJ_MINIMO)
        (self.previz / "secreto.obj").write_bytes(OBJ_MINIMO)
        for ruta in ("/api/modelos/..%2fsecreto.obj", "/api/modelos/../secreto.obj", "/api/modelos/%2e%2e%2fescena.json",
                     "/api/modelos/a.exe", "/api/modelos/A.OBJ", "/api/modelos/a.obj%00.png"):
            self.assertIn(self.pedir("GET", ruta)[0], (400, 404), ruta)
        self.assertEqual(self.pedir("GET", "/api/modelos/a.obj")[0], 200)


def cargar_animado():
    with open(AQUI / "ejemplos" / "animacion_basica.json", encoding="utf-8") as f:
        return json.load(f)


class TestAnimacionEsquema(unittest.TestCase):
    def test_ejemplo_animado_valido(self):
        self.assertEqual(esquema.validate(cargar_animado()), [])

    def test_escena_sin_animacion_sigue_valida(self):
        self.assertNotIn("animacion", cargar_ejemplo())
        self.assertEqual(esquema.validate(cargar_ejemplo()), [])

    def _errores(self, mutar):
        e = cargar_animado()
        mutar(e)
        return esquema.validate(e)

    def _pista(self, e, i=0):
        return e["animacion"]["pistas"][i]

    def test_claves_desordenadas(self):
        errs = self._errores(lambda e: self._pista(e)["claves"].reverse())
        self.assertTrue(any("ordenadas" in x for x in errs), errs)

    def test_clave_fuera_de_duracion(self):
        errs = self._errores(lambda e: e["animacion"].update(duracion_s=2.5))
        self.assertTrue(any("supera duracion_s" in x for x in errs), errs)

    def test_clave_repetida(self):
        def m(e):
            c = self._pista(e)["claves"]
            c[1]["t"] = c[0]["t"]
        self.assertTrue(self._errores(m))

    def test_objeto_inexistente(self):
        errs = self._errores(lambda e: self._pista(e).update(objeto="nadie"))
        self.assertTrue(any("no existe" in x for x in errs), errs)

    def test_articulacion_inexistente_y_no_maniqui(self):
        errs = self._errores(lambda e: self._pista(e).update(propiedad="pose.antena"))
        self.assertTrue(any("antena" in x for x in errs), errs)
        errs = self._errores(lambda e: self._pista(e).update(objeto="bolardo_1"))
        self.assertTrue(any("no es un maniquí" in x for x in errs), errs)

    def test_articulacion_cuadrupedo_distinta_de_humano(self):
        def m(e):
            e["objetos"].append({"id": "gato", "tipo": "maniqui_cuadrupedo", "posicion": [0, 0, 0]})
            e["animacion"]["pistas"].append({"id": "cola", "objeto": "gato", "propiedad": "pose.cola_1",
                                             "claves": [{"t": 0, "valor": [0, 0, 0]}]})
        self.assertEqual(self._errores(m), [])
        errs = self._errores(lambda e: self._pista(e).update(objeto="persona_3", propiedad="pose.cola_1"))
        self.assertTrue(errs)

    def test_longitud_de_valor_segun_propiedad(self):
        errs = self._errores(lambda e: self._pista(e, 1).update(claves=[{"t": 0, "valor": [1, 2]}]))
        self.assertTrue(any("necesita 3" in x for x in errs), errs)
        errs = self._errores(lambda e: self._pista(e, 1).update(propiedad="visible", claves=[{"t": 0, "valor": [1, 0, 0]}]))
        self.assertTrue(any("necesita 1" in x for x in errs), errs)

    def test_ids_y_pares_repetidos(self):
        def m(e):
            e["animacion"]["pistas"].append(copy.deepcopy(self._pista(e)))
        errs = self._errores(m)
        self.assertTrue(any("repetido" in x for x in errs), errs)
        self.assertTrue(any("otra pista" in x for x in errs), errs)

    def test_formato_de_pista(self):
        self.assertTrue(self._errores(lambda e: self._pista(e).update(id="Cabeza P3")))
        self.assertTrue(self._errores(lambda e: self._pista(e).update(propiedad="color")))
        self.assertTrue(self._errores(lambda e: self._pista(e).update(claves=[])))
        self.assertTrue(self._errores(lambda e: self._pista(e)["claves"][0].update(interp="rebote")))
        self.assertTrue(self._errores(lambda e: self._pista(e)["claves"][0].update(t=-1)))
        self.assertTrue(self._errores(lambda e: e["animacion"].pop("duracion_s")))

    def test_ejemplo_del_bus_valido(self):
        with open(AQUI / "ejemplos" / "animacion_bus.json", encoding="utf-8") as f:
            self.assertEqual(esquema.validate(json.load(f)), [])


class TestAnimacionAcciones(unittest.TestCase):
    def _escena(self, *acciones):
        e = cargar_ejemplo()
        e["animacion"] = {"duracion_s": 10, "pistas": [], "acciones": list(acciones)}
        return e

    def _ok(self, *acciones):
        errs = esquema.validate(self._escena(*acciones))
        self.assertEqual(errs, [])

    def _mal(self, patron, *acciones):
        errs = esquema.validate(self._escena(*acciones))
        self.assertTrue(any(patron in x for x in errs), errs)

    CAM = {"id": "c1", "tipo": "caminar", "objeto": "persona_1", "desde": 1, "ruta": [[3.6, -3.5], [3.6, 2]]}

    def test_cada_tipo_valido(self):
        self._ok(
            self.CAM,
            {"id": "c2", "tipo": "correr", "objeto": "persona_2", "desde": 0, "hasta": 3, "velocidad": 3, "ruta": [[4.8, -4.5], [4.8, 0]]},
            {"id": "g", "tipo": "girar_cabeza", "objeto": "persona_3", "desde": 2, "hasta": 3, "yaw": -60},
            {"id": "m", "tipo": "mirar_a", "objeto": "persona_4", "desde": 1, "hasta": 4, "objetivo": "persona_5"},
            {"id": "m2", "tipo": "mirar_a", "objeto": "persona_5", "desde": 1, "hasta": 4, "objetivo": [0, 1.6, 0]},
            {"id": "k", "tipo": "pose", "objeto": "figura_amarilla", "desde": 1, "hasta": 2, "preset": "brazos_en_t"},
            {"id": "mv", "tipo": "mover", "objeto": "bus", "desde": 5, "hasta": 10, "delta": [0, 0, 8], "curva": "acelera"},
            {"id": "mv2", "tipo": "mover", "objeto": "farola", "desde": 0, "hasta": 1, "a": [1, 0, 1]},
            {"id": "or", "tipo": "orientar", "objeto": "bolardo_1", "desde": 0, "hasta": 1, "rotacion_grados": [0, 45, 0]},
            {"id": "ap", "tipo": "aparecer", "objeto": "bolardo_2", "en": 2}, {"id": "oc", "tipo": "ocultar", "objeto": "bolardo_3", "en": 2})

    def test_subirse_a_valido_y_con_caminar_previo(self):
        self._ok({"id": "c", "tipo": "correr", "objeto": "figura_amarilla", "desde": 0, "ruta": [[0.6, -2.5], [-0.8, -9.5]]},
                 {"id": "s", "tipo": "subirse_a", "objeto": "figura_amarilla", "vehiculo": "bus", "punto": [1.3, 0.1, 0], "desde": 3, "ocultar": True})

    def test_tipo_y_parametros_obligatorios(self):
        self._mal("tipo", {"id": "x", "tipo": "volar", "objeto": "persona_1", "desde": 0})
        self._mal("ruta", {"id": "x", "tipo": "caminar", "objeto": "persona_1", "desde": 0})
        self._mal("preset", {"id": "x", "tipo": "pose", "objeto": "persona_1", "desde": 0, "hasta": 1})
        self._mal("objetivo", {"id": "x", "tipo": "mirar_a", "objeto": "persona_1", "desde": 0, "hasta": 1})
        self._mal("vehiculo", {"id": "x", "tipo": "subirse_a", "objeto": "persona_1", "desde": 0, "punto": [0, 0, 0]})
        self._mal("en", {"id": "x", "tipo": "aparecer", "objeto": "persona_1"})
        self._mal("exactamente uno", {"id": "x", "tipo": "mover", "objeto": "bus", "desde": 0, "hasta": 1})
        self._mal("exactamente uno", {"id": "x", "tipo": "mover", "objeto": "bus", "desde": 0, "hasta": 1, "a": [0, 0, 0], "delta": [1, 0, 0]})

    def test_tiempos(self):
        self._mal("mayor que desde", {"id": "x", "tipo": "girar_cabeza", "objeto": "persona_1", "desde": 3, "hasta": 3})
        self._mal("supera duracion_s", {"id": "x", "tipo": "girar_cabeza", "objeto": "persona_1", "desde": 3, "hasta": 11})
        self._mal("supera duracion_s", {"id": "x", "tipo": "ocultar", "objeto": "bus", "en": 12})
        self.assertTrue(esquema.validate(self._escena({"id": "x", "tipo": "caminar", "objeto": "persona_1", "desde": -1, "ruta": [[0, 0], [1, 1]]})))

    def test_objetos_existentes_y_compatibles(self):
        self._mal("no existe", {"id": "x", "tipo": "ocultar", "objeto": "nadie", "en": 1})
        self._mal("solo admite maniquíes", {"id": "x", "tipo": "caminar", "objeto": "bus", "desde": 0, "ruta": [[0, 0], [1, 1]]})
        self._mal("solo admite maniquíes", {"id": "x", "tipo": "girar_cabeza", "objeto": "bolardo_1", "desde": 0, "hasta": 1})
        self._mal("no existe", {"id": "x", "tipo": "subirse_a", "objeto": "persona_1", "vehiculo": "tren", "punto": [0, 0, 0], "desde": 1})
        self._mal("a sí mismo", {"id": "x", "tipo": "mirar_a", "objeto": "persona_1", "desde": 0, "hasta": 1, "objetivo": "persona_1"})
        self._mal("no existe", {"id": "x", "tipo": "mirar_a", "objeto": "persona_1", "desde": 0, "hasta": 1, "objetivo": "nadie"})
        self._mal("3 números", {"id": "x", "tipo": "mirar_a", "objeto": "persona_1", "desde": 0, "hasta": 1, "objetivo": [1, 2]})
        self._mal("no existe en", {"id": "x", "tipo": "pose", "objeto": "persona_1", "desde": 0, "hasta": 1, "preset": "volando"})

    def test_ruta_y_parametros_de_formato(self):
        self.assertTrue(esquema.validate(self._escena({"id": "x", "tipo": "caminar", "objeto": "persona_1", "desde": 0, "ruta": [[0, 0]]})))
        self._mal("repite el punto", {"id": "x", "tipo": "caminar", "objeto": "persona_1", "desde": 0, "ruta": [[1, 1], [1, 1]]})
        self.assertTrue(esquema.validate(self._escena({"id": "x", "tipo": "caminar", "objeto": "persona_1", "desde": 0, "ruta": [[0, 0], [1, 1]], "velocidad": 0})))
        self.assertTrue(esquema.validate(self._escena({"id": "Mala id", "tipo": "ocultar", "objeto": "bus", "en": 1})))
        self.assertTrue(esquema.validate(self._escena({"id": "x", "tipo": "ocultar", "objeto": "bus", "en": 1, "inventado": 1})))

    def test_ids_unicos_entre_pistas_y_acciones(self):
        e = cargar_animado()
        e["animacion"]["acciones"] = [{"id": "cabeza_p3", "tipo": "ocultar", "objeto": "bus", "en": 1}]
        self.assertTrue(any("repetido" in x for x in esquema.validate(e)))
        self._mal("repetido", {"id": "a", "tipo": "ocultar", "objeto": "bus", "en": 1}, {"id": "a", "tipo": "aparecer", "objeto": "bus", "en": 2})

    def test_solapamientos_incompatibles(self):
        c1 = {"id": "c1", "tipo": "caminar", "objeto": "persona_1", "desde": 0, "hasta": 4, "ruta": [[0, 0], [1, 1]]}
        c2 = {"id": "c2", "tipo": "correr", "objeto": "persona_1", "desde": 3, "hasta": 6, "ruta": [[1, 1], [2, 2]]}
        self._mal("se solapa", c1, c2)
        c2["desde"] = 4  # justo al terminar la anterior: compatible
        self._ok(c1, c2)
        self._mal("se solapa", c1, {"id": "mv", "tipo": "mover", "objeto": "persona_1", "desde": 2, "hasta": 3, "delta": [1, 0, 0]})
        self._mal("se solapa", c1, {"id": "k", "tipo": "pose", "objeto": "persona_1", "desde": 2, "hasta": 3, "preset": "sentado"})
        self._mal("se solapa", {"id": "g", "tipo": "girar_cabeza", "objeto": "persona_1", "desde": 0, "hasta": 3},
                  {"id": "m", "tipo": "mirar_a", "objeto": "persona_1", "desde": 2, "hasta": 4, "objetivo": "bus"})
        # caminar y girar la cabeza a la vez sí es compatible; también acciones de distintos objetos
        self._ok(c1, {"id": "g", "tipo": "girar_cabeza", "objeto": "persona_1", "desde": 1, "hasta": 2, "yaw": 30},
                 {"id": "c3", "tipo": "caminar", "objeto": "persona_2", "desde": 0, "hasta": 4, "ruta": [[0, 0], [1, 1]]})
        # la duración de una ruta sin hasta se calcula con la velocidad (7 m a 1,4 m/s + 0,3 s)
        largo = {"id": "l", "tipo": "caminar", "objeto": "persona_2", "desde": 0, "ruta": [[4.8, -4.5], [4.8, 2.5]]}
        self._mal("se solapa", largo, {"id": "l2", "tipo": "caminar", "objeto": "persona_2", "desde": 4, "ruta": [[4.8, 2.5], [4.8, 4.5]]})
        self._ok(largo, {"id": "l2", "tipo": "caminar", "objeto": "persona_2", "desde": 5.4, "ruta": [[4.8, 2.5], [4.8, 4.5]]})

    def test_ninguna_accion_lanza_con_campos_ausentes_o_tipos_erroneos(self):
        """Para cada tipo: se quita cada campo y se mete cada tipo erróneo en cada campo; nunca debe haber excepción."""
        validas = [
            {"id": "a1", "tipo": "caminar", "objeto": "persona_1", "desde": 1, "hasta": 4, "velocidad": 1.2, "y": 0.1, "ruta": [[3.6, -3.5], [3.6, 2]]},
            {"id": "a2", "tipo": "correr", "objeto": "persona_2", "desde": 0, "ruta": [[4.8, -4.5], [4.8, 0]]},
            {"id": "a3", "tipo": "girar_cabeza", "objeto": "persona_3", "desde": 2, "hasta": 3, "yaw": -60, "pitch": 10, "transicion": 0.2},
            {"id": "a4", "tipo": "mirar_a", "objeto": "persona_4", "desde": 1, "hasta": 4, "objetivo": "persona_5", "transicion": 0.2},
            {"id": "a5", "tipo": "pose", "objeto": "figura_amarilla", "desde": 1, "hasta": 2, "preset": "brazos_en_t", "mantener": True},
            {"id": "a6", "tipo": "mover", "objeto": "bus", "desde": 5, "hasta": 10, "delta": [0, 0, 8], "curva": "acelera"},
            {"id": "a7", "tipo": "orientar", "objeto": "bolardo_1", "desde": 0, "hasta": 1, "rotacion_grados": [0, 45, 0], "curva": "lineal"},
            {"id": "a8", "tipo": "subirse_a", "objeto": "persona_5", "vehiculo": "bus", "punto": [1, 0, 0], "desde": 3, "ocultar": True},
            {"id": "a9", "tipo": "aparecer", "objeto": "bolardo_2", "en": 2}, {"id": "a10", "tipo": "ocultar", "objeto": "bolardo_3", "en": 2},
        ]
        malos = [None, "x", 5, -3, 1e400, True, [], [[1]], [1, 2], [1, 2, 3, 4], {}, [None, None, None], [["a", "b"], ["c", "d"]], "persona_1", ""]
        casos = 0

        def chk(*acc):
            errs = esquema.validate(self._escena(*acc))
            self.assertFalse(any('no se pudieron validar' in x for x in errs), (acc, errs))
            return errs
        for base in validas:
            self.assertEqual(chk(base), [], base["id"])
            for campo in list(base):
                quitado = {k: v for k, v in base.items() if k != campo}
                chk(quitado)
                casos += 1
                for mal in malos:
                    chk({**base, campo: mal})
                    casos += 1
            chk({**base, "campo_nuevo": 1})
        # combinaciones con dos acciones del mismo objeto y sin `desde` en ninguna
        chk({"id": "x", "tipo": "subirse_a", "objeto": "persona_1", "vehiculo": "bus", "punto": [0, 0, 0]},
            {"id": "y", "tipo": "caminar", "objeto": "persona_1", "ruta": [[0, 0], [1, 1]]})
        self.assertGreater(casos, 200)

    def test_subirse_sin_desde_es_error_claro_y_no_500(self):
        errs = esquema.validate(self._escena({"id": "s", "tipo": "subirse_a", "objeto": "persona_1", "vehiculo": "bus", "punto": [0, 0, 0]}))
        self.assertTrue(any("desde" in x for x in errs), errs)

    def test_vehiculo_valido(self):
        base = {"id": "s", "tipo": "subirse_a", "objeto": "persona_1", "punto": [0, 0, 0], "desde": 1}
        self._mal("maniquí", {**base, "vehiculo": "persona_2"})
        self._mal("a sí mismo", {**base, "vehiculo": "persona_1"})
        e = self._escena({**base, "vehiculo": "accesorio_p"})
        for o in e["objetos"]:
            if o["id"] == "persona_1":
                o["hijos"] = [{"id": "accesorio_p", "tipo": "caja", "posicion": [0, 0, 0], "dimensiones": [1, 1, 1]}]
        self.assertTrue(any("parte del propio personaje" in x for x in esquema.validate(e)), esquema.validate(e))
        self._ok({**base, "vehiculo": "bus"})

    def test_girar_cabeza_acotado(self):
        base = {"id": "g", "tipo": "girar_cabeza", "objeto": "persona_1", "desde": 0, "hasta": 1}
        self._ok({**base, "yaw": 80, "pitch": -45})
        self._mal("fuera de ±80", {**base, "yaw": 90})
        self._mal("fuera de ±45", {**base, "pitch": -50})

    def test_locomocion_que_supera_la_duracion_es_error(self):
        self._mal("supera duracion_s", {"id": "c", "tipo": "caminar", "objeto": "persona_1", "desde": 5, "ruta": [[0, 0], [0, 20]]})
        self._mal("supera duracion_s", {"id": "c", "tipo": "caminar", "objeto": "persona_1", "desde": 5, "hasta": 12, "ruta": [[0, 0], [0, 2]]})
        self._ok({"id": "c", "tipo": "caminar", "objeto": "persona_1", "desde": 5, "ruta": [[3.6, -3.5], [3.6, -1]]})

    def test_el_tramo_de_transicion_cuenta_para_los_solapes_y_la_duracion(self):
        # persona_1 está en (3.6,-3.5): la ruta empieza a 6,5 m, así que el tramo añadido alarga la acción
        lejos = {"id": "l", "tipo": "caminar", "objeto": "persona_1", "desde": 0, "ruta": [[3.6, 3], [3.6, 5]]}
        # sin transición duraría 2/1,4 + 0,3 = 1,73 s; con 6,5 m más, 6,37 s
        self._mal("se solapa", lejos, {"id": "l2", "tipo": "caminar", "objeto": "persona_1", "desde": 4, "ruta": [[3.6, 5], [3.6, 6]]})
        self._ok(lejos, {"id": "l2", "tipo": "caminar", "objeto": "persona_1", "desde": 6.5, "ruta": [[3.6, 5], [3.6, 6]]})

    def test_mas_solapes_mover_orientar_pose_cabeza(self):
        self._mal("se solapa", {"id": "m1", "tipo": "mover", "objeto": "bus", "desde": 0, "hasta": 3, "delta": [1, 0, 0]},
                  {"id": "m2", "tipo": "mover", "objeto": "bus", "desde": 2, "hasta": 4, "delta": [1, 0, 0]})
        self._mal("se solapa", {"id": "o1", "tipo": "orientar", "objeto": "bus", "desde": 0, "hasta": 3, "rotacion_grados": [0, 10, 0]},
                  {"id": "o2", "tipo": "orientar", "objeto": "bus", "desde": 2, "hasta": 4, "rotacion_grados": [0, 20, 0]})
        self._ok({"id": "m1", "tipo": "mover", "objeto": "bus", "desde": 0, "hasta": 3, "delta": [1, 0, 0]},
                 {"id": "o1", "tipo": "orientar", "objeto": "bus", "desde": 1, "hasta": 4, "rotacion_grados": [0, 20, 0]})
        self._mal("se solapa", {"id": "k1", "tipo": "pose", "objeto": "persona_1", "desde": 0, "hasta": 3, "preset": "sentado"},
                  {"id": "k2", "tipo": "pose", "objeto": "persona_1", "desde": 2, "hasta": 4, "preset": "de_pie"})
        self._mal("se solapa", {"id": "k1", "tipo": "pose", "objeto": "persona_1", "desde": 0, "hasta": 1, "preset": "sentado", "mantener": True},
                  {"id": "k2", "tipo": "pose", "objeto": "persona_1", "desde": 5, "hasta": 6, "preset": "de_pie"})
        self._mal("se solapa", {"id": "g1", "tipo": "girar_cabeza", "objeto": "persona_1", "desde": 0, "hasta": 3, "yaw": 10},
                  {"id": "g2", "tipo": "girar_cabeza", "objeto": "persona_1", "desde": 2, "hasta": 4, "yaw": -10})

    def test_el_solape_se_informa_una_sola_vez_por_par(self):
        correr = {"id": "amarilla_corre", "tipo": "correr", "objeto": "persona_1", "desde": 0, "hasta": 4, "ruta": [[3.6, -3.5], [3.6, 2]]}
        sube = {"id": "amarilla_sube", "tipo": "subirse_a", "objeto": "persona_1", "vehiculo": "bus", "punto": [0, 0, 0], "desde": 2}
        errs = [x for x in esquema.validate(self._escena(correr, sube)) if "se solapa" in x]
        self.assertEqual(len(errs), 1, errs)
        c2 = dict(correr, id="otra", desde=1, hasta=3)
        errs = [x for x in esquema.validate(self._escena(correr, c2)) if "se solapa" in x]
        self.assertEqual(len(errs), 1, errs)

    def test_nada_de_andar_tras_subirse(self):
        sube = {"id": "s", "tipo": "subirse_a", "objeto": "figura_amarilla", "vehiculo": "bus", "punto": [1, 0, 0], "desde": 3}
        self._mal("después de subirse_a", sube, {"id": "c", "tipo": "caminar", "objeto": "figura_amarilla", "desde": 5, "ruta": [[0, 0], [1, 1]]})
        self._ok({"id": "c", "tipo": "caminar", "objeto": "figura_amarilla", "desde": 0, "hasta": 3, "ruta": [[0, 0], [1, 1]]}, sube)


class TestEscrituraAtomica(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        (Path(self.tmp.name) / "rtvp_x").mkdir()
        self.ctx = servidor.Contexto(self.tmp.name, "rtvp_x", TOMA)
        self.destino = self.ctx.escena

    def tearDown(self):
        self.tmp.cleanup()

    def test_nunca_hay_ventana_sin_archivo_ni_truncado(self):
        viejo = cargar_ejemplo()
        self.ctx.guardar_escena(viejo)
        nuevo = copy.deepcopy(viejo)
        nuevo["camara"]["focal_mm"] = 77
        original = servidor.os.replace
        vistos = {}

        def espia(src, dst):
            # en el instante del reemplazo: escena.json sigue existiendo y es válida (la versión anterior),
            # y el .tmp ya contiene la nueva completa
            vistos["destino_existe"] = Path(dst).is_file()
            vistos["destino"] = json.loads(Path(dst).read_text(encoding="utf-8"))["camara"]["focal_mm"]
            vistos["tmp"] = json.loads(Path(src).read_text(encoding="utf-8"))["camara"]["focal_mm"]
            return original(src, dst)
        servidor.os.replace = espia
        try:
            respaldo = self.ctx.guardar_escena(nuevo)
        finally:
            servidor.os.replace = original
        self.assertTrue(vistos["destino_existe"])
        self.assertEqual(vistos["destino"], viejo["camara"]["focal_mm"])
        self.assertEqual(vistos["tmp"], 77)
        self.assertEqual(json.loads(self.destino.read_text(encoding="utf-8"))["camara"]["focal_mm"], 77)
        self.assertFalse(self.destino.with_name("escena.json.tmp").exists())
        # el respaldo es una COPIA de la versión anterior
        ruta_respaldo = servidor.REPO / respaldo if not Path(respaldo).is_absolute() else Path(respaldo)
        self.assertEqual(json.loads(ruta_respaldo.read_text(encoding="utf-8"))["camara"]["focal_mm"], viejo["camara"]["focal_mm"])

    def test_un_fallo_de_escritura_deja_la_escena_intacta_y_sin_tmp(self):
        self.ctx.guardar_escena(cargar_ejemplo())
        antes = self.destino.read_bytes()
        original = servidor.os.replace

        def falla(src, dst):
            raise OSError("disco lleno simulado")
        servidor.os.replace = falla
        try:
            with self.assertRaises(OSError):
                self.ctx.guardar_escena(cargar_animado())
        finally:
            servidor.os.replace = original
        self.assertEqual(self.destino.read_bytes(), antes)
        self.assertFalse(self.destino.with_name("escena.json.tmp").exists())


class TestEsquemaRobusto(unittest.TestCase):
    def test_definicion_de_articulacion_sin_nombre_no_rompe(self):
        original = esquema._DEFS_MANIQUIES
        with tempfile.TemporaryDirectory() as d:
            defs = Path(d) / "defs.json"
            defs.write_text(json.dumps({"maniqui_humano": {"traslacion_raiz": "desplazamiento_raiz",
                                                           "articulaciones": [{"padre": None}, "x", {"nombre": "cabeza"}]}}), encoding="utf-8")
            esquema._DEFS_MANIQUIES = defs
            try:
                self.assertEqual(esquema._articulaciones_por_tipo()["maniqui_humano"], {"cabeza", "desplazamiento_raiz"})
                self.assertEqual(esquema.validate(cargar_animado()), [])
                e = cargar_animado()
                e["animacion"]["pistas"][0]["propiedad"] = "pose.antena"
                self.assertTrue(esquema.validate(e))  # error de validación, no excepción
            finally:
                esquema._DEFS_MANIQUIES = original

    def test_ids_de_objeto_repetidos_se_rechazan(self):
        e = cargar_ejemplo()
        e["objetos"].append(copy.deepcopy(e["objetos"][0]))
        self.assertTrue(any("repetido" in x for x in esquema.validate(e)))
        e = cargar_ejemplo()  # repetido entre un hijo y un objeto de primer nivel
        e["objetos"][0].setdefault("hijos", []).append({"id": e["objetos"][1]["id"], "tipo": "caja", "posicion": [0, 0, 0]})
        self.assertTrue(any("repetido" in x for x in esquema.validate(e)))


class TestVersionEscena(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        (Path(cls.tmp.name) / "rtvp_x").mkdir()
        cls.srv = servidor.crear_servidor(cls.tmp.name, "rtvp_x", TOMA, 0)
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        cls.previz = cls.srv.ctx.previz
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def pedir(self, metodo, ruta, cuerpo=None, cabeceras=None):
        datos = None if cuerpo is None else json.dumps(cuerpo).encode()
        h = {"Content-Type": "application/json"}
        h.update(cabeceras or {})
        req = urllib.request.Request(self.base + ruta, data=datos, method=metodo, headers=h)
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read() or b"null")
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"null")

    def test_version(self):
        s, b = self.pedir("GET", "/api/escena/version")
        self.assertEqual((s, b), (200, {"version": None}))
        s, b = self.pedir("PUT", "/api/escena", cargar_animado())
        self.assertEqual(s, 200)
        v1 = b["version"]
        self.assertTrue(v1)
        self.assertEqual(self.pedir("GET", "/api/escena/version")[1]["version"], v1)  # el PUT propio no cambia la marca
        # un cambio desde fuera cambia la versión (mismo tamaño, otro mtime, y distinto tamaño)
        ruta = self.previz / "escena.json"
        datos = ruta.read_bytes()
        time.sleep(0.02)
        ruta.write_bytes(datos.replace(b'"duracion_s": 6', b'"duracion_s": 7'))
        v2 = self.pedir("GET", "/api/escena/version")[1]["version"]
        self.assertNotEqual(v1, v2)
        ruta.write_bytes(datos + b"\n\n")
        self.assertNotEqual(self.pedir("GET", "/api/escena/version")[1]["version"], v2)

    def test_put_invalido_por_animacion_no_toca_disco(self):
        antes = (self.previz / "escena.json").read_bytes() if (self.previz / "escena.json").exists() else None
        mala = cargar_animado()
        mala["animacion"]["pistas"][0]["objeto"] = "nadie"
        s, b = self.pedir("PUT", "/api/escena", mala)
        self.assertEqual(s, 400)
        self.assertTrue(any("no existe" in x for x in b["errores"]))
        despues = (self.previz / "escena.json").read_bytes() if (self.previz / "escena.json").exists() else None
        self.assertEqual(antes, despues)

    def test_protecciones_de_la_version(self):
        puerto = self.srv.server_address[1]
        for host, esperado in (("evil.example:80", 403), (f"127.0.0.1:{puerto}", 200)):
            c = http.client.HTTPConnection("127.0.0.1", puerto, timeout=10)
            c.putrequest("GET", "/api/escena/version", skip_host=True)
            c.putheader("Host", host)
            c.endheaders()
            r = c.getresponse()
            r.read()
            c.close()
            self.assertEqual(r.status, esperado)


@unittest.skipUnless(shutil.which("node"), "node no disponible")
class TestAnimacionNode(unittest.TestCase):
    def test_animacion_e_inspeccion(self):
        r = subprocess.run(["node", str(AQUI / "web" / "test_animacion.mjs")], capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("pruebas OK", r.stdout)


class TestTrayectoriaVersiones(unittest.TestCase):
    MUESTRAS = [{"t": 0, "posicion": [0, 1, 5], "objetivo": [0, 1, 0], "focal_mm": 35},
                {"t": 1, "posicion": [0, 1, 4], "objetivo": [0, 1, 0], "focal_mm": 35}]

    def _con(self, *trays):
        e = cargar_ejemplo()
        e["trayectorias"] = list(trays)
        return e

    def test_version_con_origen_y_operacion_valida(self):
        base = {"id": "rec_001", "fps": 30, "muestras": self.MUESTRAS}
        v = {"id": "rec_001_v2", "fps": 30, "muestras": self.MUESTRAS, "origen": "rec_001",
             "operacion": {"tipo": "enfocar", "objeto": "persona_3", "desde": 5, "hasta": 6}}
        self.assertEqual(esquema.validate(self._con(base, v)), [])
        v2 = dict(v, id="rec_001_v3", operacion="suavizar 2-4 s")
        self.assertEqual(esquema.validate(self._con(base, v, v2)), [])
        # borrar el original no invalida las versiones: el origen puede no existir
        self.assertEqual(esquema.validate(self._con(v)), [])

    def test_errores_de_origen_y_operacion(self):
        base = {"id": "rec_001", "fps": 30, "muestras": self.MUESTRAS}
        self.assertTrue(esquema.validate(self._con(dict(base, origen="Rec 1"))))
        self.assertTrue(esquema.validate(self._con(dict(base, operacion=5))))
        self.assertTrue(any("su propio origen" in x for x in esquema.validate(self._con(dict(base, origen="rec_001")))))
        self.assertTrue(any("repetido" in x for x in esquema.validate(self._con(base, dict(base)))))
        self.assertTrue(esquema.validate(self._con(dict(base, origen="rec 001_v2"))))  # id no válido
        self.assertTrue(any("tipo" in x for x in esquema.validate(self._con(dict(base, id="rec_002", operacion={"objeto": "x"})))))
        self.assertEqual(esquema.validate(self._con(dict(base, id="rec_002", origen="rec_001_v12", operacion={"tipo": "x", "libre": 1}))), [])

    def test_t_estrictamente_creciente(self):
        m = [{"t": 0, "posicion": [0, 1, 5], "objetivo": [0, 1, 0], "focal_mm": 35}] * 2
        errs = esquema.validate(self._con({"id": "rec_001", "fps": 30, "muestras": m}))
        self.assertTrue(any("estrictamente creciente" in x for x in errs), errs)
        m2 = [dict(self.MUESTRAS[0]), dict(self.MUESTRAS[1], t=0.5), dict(self.MUESTRAS[1], t=0.4)]
        self.assertTrue(esquema.validate(self._con({"id": "rec_001", "fps": 30, "muestras": m2})))


@unittest.skipUnless(shutil.which("node"), "node no disponible")
class TestCamaraOpsFormato(unittest.TestCase):
    def test_escribe_con_el_mismo_formato_que_el_servidor(self):
        """El texto escrito por camara_ops es el que produciría el servidor (esquema.serializar) y, quitando la
        trayectoria nueva, es idéntico al archivo de partida."""
        with open(AQUI / "ejemplos" / "animacion_bus.json", encoding="utf-8") as f:
            escena = json.load(f)
        escena["camara"]["focal_mm"] = 20.0  # decimal con .0: debe conservarse tal cual
        escena["trayectorias"] = [{"id": "rec_001", "fps": 30, "muestras": [
            {"t": 0, "posicion": [2.6, 1.6, 6.0], "objetivo": [-1, 1, -9], "focal_mm": 20.0},
            {"t": 10, "posicion": [2.6, 1.6, 6.0], "objetivo": [-1, 1, -9], "focal_mm": 20.0}]}]
        with tempfile.TemporaryDirectory() as d:
            previz = Path(d) / "previz"
            previz.mkdir()
            ruta = previz / "escena.json"
            texto0 = esquema.serializar(escena).replace("\n", os.linesep)
            ruta.write_bytes(texto0.encode("utf-8"))
            r = subprocess.run(["node", str(AQUI / "camara_ops.mjs"), "--escena", str(ruta), "--trayectoria", "rec_001", "enfocar",
                                "--objeto", "persona_3", "--desde", "5", "--hasta", "6"], capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            nuevo = ruta.read_bytes().decode("utf-8")
            datos = json.loads(nuevo)
            self.assertEqual(nuevo, esquema.serializar(datos).replace("\n", os.linesep))
            self.assertEqual([t["id"] for t in datos["trayectorias"]], ["rec_001", "rec_001_v2"])
            datos["trayectorias"].pop()
            self.assertEqual(esquema.serializar(datos).replace("\n", os.linesep), texto0)  # fuera de la versión nueva, igual
            self.assertIn("20.0", nuevo)  # el decimal original no se reescribe como 20


@unittest.skipUnless(shutil.which("node"), "node no disponible")
class TestCamaraOpsNode(unittest.TestCase):
    def test_camara_ops(self):
        r = subprocess.run(["node", str(AQUI / "web" / "test_camara_ops.mjs")], capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("pruebas OK", r.stdout)


@unittest.skipUnless(shutil.which("node"), "node no disponible")
class TestInmersivoLogica(unittest.TestCase):
    def test_logica_pura(self):
        web = AQUI / "web"
        r = subprocess.run(["node", str(web / "test_inmersivo.mjs")], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("pruebas OK", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
