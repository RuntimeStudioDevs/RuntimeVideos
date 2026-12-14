"""Servidor local de la herramienta de previz 3D (solo 127.0.0.1, solo biblioteca estándar)."""
import argparse
import base64
import binascii
import json
import os
import queue
import re
import secrets
import shutil
import struct
import subprocess
import sys
import threading
import time
import traceback
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import esquema

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent.parent
WEB = AQUI / "web"
RAIZ_POR_DEFECTO = REPO / "runtimeVideosProjects"
PATRON_TOMA = re.compile(r"^05_escenas/ESC_\d{3}_[a-z0-9_]+/\d{2}_[a-z0-9_]+$")
LIMITE_CUERPO = 64 * 1024 * 1024
FIRMA_PNG = b"\x89PNG\r\n\x1a\n"
PATRON_SESION = re.compile(r"^[0-9a-f]{12}$")
PATRON_ID = re.compile(r"^[a-z0-9_]+$")
PATRON_MODELO = re.compile(r"^[a-z0-9_-]+\.(glb|gltf|obj)$")
EXT_MODELO = (".glb", ".gltf", ".obj")
RESERVADOS_WINDOWS = {"con", "prn", "aux", "nul"} | {f"com{i}" for i in range(1, 10)} | {f"lpt{i}" for i in range(1, 10)}
MAX_BASE_MODELO = 64
FPS_VALIDOS = (24, 25, 30)
TIMEOUT_FFMPEG = 900
TIMEOUT_FFPROBE = 120
EXT_REFERENCIA = ("png", "jpg", "jpeg", "webp")

MIME = {
    ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mjs": "text/javascript",
    ".css": "text/css; charset=utf-8", ".json": "application/json", ".png": "image/png",
    ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".svg": "image/svg+xml",
    ".glb": "model/gltf-binary", ".gltf": "model/gltf+json", ".obj": "text/plain",
    ".txt": "text/plain; charset=utf-8",
}


# Registro en segundo plano: ninguna escritura a stderr bloquea un hilo de petición (si quien lanzó el
# servidor no lee su salida, la tubería se llena y antes se colgaba la exportación a mitad).
_COLA_LOG = queue.Queue(maxsize=2000)


def _escritor_log():
    while True:
        msg = _COLA_LOG.get()
        try:
            sys.stderr.write(msg)
            sys.stderr.flush()
        except Exception:
            pass


threading.Thread(target=_escritor_log, daemon=True, name="previz-log").start()


def registrar(msg):
    try:
        _COLA_LOG.put_nowait(msg)
    except queue.Full:
        pass


class ErrorPrevis(Exception):
    pass


class ErrorHttp(Exception):
    def __init__(self, codigo, mensaje, extra=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.extra = extra or {}


def _constante_invalida(nombre):
    raise ValueError(f"Constante JSON no permitida: {nombre}")


def json_estricto(texto):
    try:
        return json.loads(texto, parse_constant=_constante_invalida)
    except RecursionError:
        raise ValueError("JSON demasiado anidado")


def ruta_segura(base, *partes):
    """Resuelve base/partes y garantiza que el resultado queda dentro de base."""
    base = Path(base).resolve()
    for p in partes:
        if Path(str(p)).is_absolute() or str(p).startswith(("/", "\\")):
            raise ErrorPrevis(f"Ruta absoluta no permitida: {p}")
    destino = base.joinpath(*[str(p) for p in partes]).resolve()
    if destino != base and not destino.is_relative_to(base):
        raise ErrorPrevis("La ruta sale de la carpeta permitida")
    return destino


class Contexto:
    """Estado del servidor: carpetas de la toma."""

    def __init__(self, raiz, proyecto, toma):
        self.raiz = Path(raiz).resolve()
        if not self.raiz.is_dir():
            raise ErrorPrevis(f"No existe la raíz de proyectos: {self.raiz}")
        if not proyecto or not re.fullmatch(r"[A-Za-z0-9_.\-]+", proyecto):
            raise ErrorPrevis(f"Nombre de proyecto no válido: {proyecto!r}")
        self.proyecto = proyecto
        self.dir_proyecto = ruta_segura(self.raiz, proyecto)
        if not self.dir_proyecto.is_dir():
            raise ErrorPrevis(f"El proyecto no existe: {self.dir_proyecto}")
        toma = str(toma).replace("\\", "/").strip("/")
        self.toma = toma
        self.dir_toma = ruta_segura(self.dir_proyecto, toma)
        if self.dir_toma == self.dir_proyecto:
            raise ErrorPrevis("La toma debe ser una subcarpeta del proyecto")
        if not self.dir_toma.is_dir():
            if not PATRON_TOMA.fullmatch(toma):
                raise ErrorPrevis(
                    f"La toma {toma!r} no existe y no cumple el patrón "
                    "05_escenas/ESC_###_slug/NN_toma para crearla")
            self.dir_toma.mkdir(parents=True)
        self.previz = ruta_segura(self.dir_toma, "previz")
        self.bloqueo = threading.RLock()
        self.exportacion = None  # sesión activa: dict o None
        self.reloj = time.monotonic  # inyectable en pruebas
        self.caducidad_s = 60  # una sesión sin fotogramas durante este tiempo se cancela
        self.ffmpeg = None  # ruta de ffmpeg/ffprobe; None = buscar en el PATH (inyectable en pruebas)
        self.ffprobe = None
        for sub in ("capturas", "videos", "_iteraciones"):
            ruta_segura(self.previz, sub).mkdir(parents=True, exist_ok=True)
        carpeta_modelos = ruta_segura(self.previz, "modelos")
        if carpeta_modelos.is_dir():  # escrituras atómicas interrumpidas
            for tmp in carpeta_modelos.glob("*.tmp"):
                try:
                    ruta_segura(carpeta_modelos, tmp.name).unlink()
                except OSError:
                    pass
        # Carpetas de exportación huérfanas de ejecuciones anteriores.
        for huerfana in ruta_segura(self.previz, "_iteraciones").glob("export_*"):
            if huerfana.is_dir():
                shutil.rmtree(ruta_segura(self.previz, "_iteraciones", huerfana.name), ignore_errors=True)

    @property
    def escena(self):
        return ruta_segura(self.previz, "escena.json")

    def referencia(self):
        for ext in EXT_REFERENCIA:
            p = ruta_segura(self.previz, f"referencia.{ext}")
            if p.is_file():
                return p
        return None

    def ruta_relativa_repo(self, p):
        try:
            return p.relative_to(REPO).as_posix()
        except ValueError:
            return p.as_posix()

    def version_escena(self):
        """Marca de versión de escena.json (mtime_ns y tamaño en hex); None si no existe. Sirve para que
        el navegador detecte cambios hechos desde fuera sin reenviar el archivo."""
        with self.bloqueo:
            try:
                st = self.escena.stat()
            except OSError:
                return None
            return f"{st.st_mtime_ns:x}-{st.st_size:x}"

    def guardar_escena(self, datos):
        with self.bloqueo:
            return self._guardar_escena(datos)

    def leer_escena(self):
        """Bytes de escena.json, leídos bajo el mismo bloqueo que el guardado (None si no existe)."""
        with self.bloqueo:
            try:
                return self.escena.read_bytes()
            except FileNotFoundError:
                return None

    def _guardar_escena(self, datos):
        """Copia de seguridad (se COPIA, no se mueve) y luego escritura en .tmp + os.replace atómico:
        nunca hay un instante sin escena.json ni con el archivo a medias."""
        respaldo = None
        destino = self.escena
        if destino.exists():
            marca = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre = f"escena_{marca}.json"
            n = 2
            while ruta_segura(self.previz, "_iteraciones", nombre).exists():
                nombre = f"escena_{marca}_{n}.json"
                n += 1
            r = ruta_segura(self.previz, "_iteraciones", nombre)
            shutil.copy2(str(destino), str(r))
            respaldo = self.ruta_relativa_repo(r)
        tmp = destino.with_name(destino.name + ".tmp")
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(datos, f, indent=2, ensure_ascii=False)
                f.write("\n")
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, destino)
        except BaseException:
            try:
                tmp.unlink()
            except OSError:
                pass
            raise
        return respaldo

    # ------------------------------------------------------- exportación a MP4
    def _liberar(self, ex, borrar=True):
        """Libera la sesión solo si sigue siendo la misma (bajo lock) y borra su carpeta temporal."""
        with self.bloqueo:
            if self.exportacion is not None and self.exportacion["sesion"] == ex["sesion"]:
                self.exportacion = None
        if borrar:
            shutil.rmtree(ex["dir"], ignore_errors=True)

    def _expirar(self):
        """Cancela la sesión si lleva más de caducidad_s sin recibir fotogramas (comprobación perezosa)."""
        with self.bloqueo:
            ex = self.exportacion
            caducada = ex is not None and self.reloj() - ex["ultimo"] > self.caducidad_s
        if caducada:
            self._liberar(ex)

    def _sesion(self, datos):
        self._expirar()
        sid = datos.get("sesion")
        if not isinstance(sid, str) or not PATRON_SESION.fullmatch(sid):
            raise ErrorHttp(400, "Sesión no válida")
        with self.bloqueo:
            ex = self.exportacion
            if ex is None or ex["sesion"] != sid:
                raise ErrorHttp(404, "La sesión de exportación no existe o caducó")
            ex["ultimo"] = self.reloj()
        return ex

    def exportar_iniciar(self, datos):
        def entero(nombre, minimo, maximo, par=False):
            v = datos.get(nombre)
            if isinstance(v, bool) or not isinstance(v, int) or not minimo <= v <= maximo:
                raise ErrorHttp(400, f"{nombre} debe ser un entero entre {minimo} y {maximo}")
            if par and v % 2:
                raise ErrorHttp(400, f"{nombre} debe ser par")
            return v
        tray = datos.get("trayectoria")
        if not isinstance(tray, str) or not PATRON_ID.fullmatch(tray):
            raise ErrorHttp(400, "trayectoria no válida")
        fps = datos.get("fps")
        if isinstance(fps, bool) or fps not in FPS_VALIDOS:
            raise ErrorHttp(400, f"fps debe ser uno de {list(FPS_VALIDOS)}")
        ancho = entero("ancho", 16, 7680, par=True)
        alto = entero("alto", 16, 7680, par=True)
        total = entero("total", 1, 3601)
        self._expirar()
        with self.bloqueo:
            if self.exportacion is not None:
                raise ErrorHttp(409, "Ya hay una exportación en curso")
            sid = secrets.token_hex(6)
            carpeta = ruta_segura(self.previz, "_iteraciones", f"export_{sid}")
            carpeta.mkdir(parents=True)
            self.exportacion = {"sesion": sid, "dir": carpeta, "fps": fps, "ancho": ancho, "alto": alto,
                                "total": total, "trayectoria": tray, "ultimo": self.reloj()}
        return {"sesion": sid}

    def exportar_frame(self, datos):
        ex = self._sesion(datos)
        idx = datos.get("indice")
        if isinstance(idx, bool) or not isinstance(idx, int) or not 0 <= idx < ex["total"]:
            raise ErrorHttp(400, f"indice debe ser un entero entre 0 y {ex['total'] - 1}")
        b64 = datos.get("png_base64")
        if not isinstance(b64, str):
            raise ErrorHttp(400, "Falta png_base64")
        if b64.startswith("data:"):
            b64 = b64.split(",", 1)[-1]
        try:
            png = base64.b64decode(b64, validate=True)
        except (binascii.Error, ValueError):
            raise ErrorHttp(400, "Base64 no válido")
        if png[:8] != FIRMA_PNG or png[12:16] != b"IHDR" or len(png) < 33:
            raise ErrorHttp(400, "Los datos no son un PNG válido")
        ancho, alto = struct.unpack(">II", png[16:24])
        if (ancho, alto) != (ex["ancho"], ex["alto"]):
            raise ErrorHttp(400, f"El PNG mide {ancho}x{alto}; se esperaba {ex['ancho']}x{ex['alto']}")
        ruta_segura(ex["dir"], f"f_{idx:05d}.png").write_bytes(png)
        return {"ok": True, "indice": idx}

    # ------------------------------------------------------- modelos importados
    @staticmethod
    def nombre_modelo(nombre):
        """Sanea el nombre: solo el archivo (sin carpetas), minúsculas, [a-z0-9_-] y extensión permitida."""
        if not isinstance(nombre, str) or not nombre.strip():
            raise ErrorHttp(400, "Falta el nombre del archivo")
        base = nombre.replace("\\", "/").split("/")[-1].strip().lower()
        stem, ext = (base.rsplit(".", 1) + [""])[:2] if "." in base else (base, "")
        ext = "." + ext
        if ext not in EXT_MODELO:
            raise ErrorHttp(400, f"Extensión no permitida; use {', '.join(EXT_MODELO)}")
        stem = re.sub(r"[^a-z0-9_-]+", "_", stem).strip("_-")[:MAX_BASE_MODELO].strip("_-") or "modelo"
        if stem in RESERVADOS_WINDOWS:
            stem = "modelo_" + stem  # nombres reservados de Windows (CON, NUL, COM1...)
        return stem + ext

    @staticmethod
    def validar_modelo(ext, datos):
        if ext == ".glb":
            if len(datos) < 12 or datos[:4] != b"glTF":
                raise ErrorHttp(400, "El archivo no es un GLB válido (falta la firma glTF)")
        elif ext == ".gltf":
            try:
                doc = json_estricto(datos.decode("utf-8"))
            except (ValueError, RecursionError):  # incluye UnicodeDecodeError y JSON demasiado anidado
                raise ErrorHttp(400, "El archivo .gltf no es un JSON válido")
            if not isinstance(doc, dict) or not isinstance(doc.get("asset"), dict):
                raise ErrorHttp(400, "El archivo .gltf no tiene el campo asset")
            for clave in ("buffers", "images"):
                for item in doc.get(clave) or []:
                    uri = item.get("uri") if isinstance(item, dict) else None
                    if isinstance(uri, str) and not uri.startswith("data:"):
                        raise ErrorHttp(400, f"El .gltf referencia un archivo externo ({clave}: {uri[:60]}); "
                                             "solo se copia un archivo. Use un .glb o un .gltf con datos incrustados (data:)")
        else:
            try:
                texto = datos.decode("utf-8")
            except UnicodeDecodeError:
                raise ErrorHttp(400, "El .obj debe ser texto UTF-8")
            lineas = texto.splitlines()
            if not any(l.startswith("v ") for l in lineas) or not any(l.startswith(("f ", "f\t")) for l in lineas):
                raise ErrorHttp(400, "El .obj no tiene vértices (v) y caras (f)")

    def guardar_modelo(self, nombre, datos):
        nombre = self.nombre_modelo(nombre)
        stem, ext = nombre.rsplit(".", 1)
        self.validar_modelo("." + ext, datos)
        with self.bloqueo:
            carpeta = ruta_segura(self.previz, "modelos")
            carpeta.mkdir(exist_ok=True)
            n, final = 1, nombre
            while ruta_segura(carpeta, final).exists():
                n += 1
                final = f"{stem}_{n}.{ext}"
            tmp = ruta_segura(carpeta, final + ".tmp")
            try:
                tmp.write_bytes(datos)
                os.replace(tmp, ruta_segura(carpeta, final))
            finally:
                if tmp.exists():
                    tmp.unlink()
        return {"archivo": f"modelos/{final}"}

    @classmethod
    def estado_modelo(cls, archivo):
        """(válido, motivo). Un .gltf se revalida al listar y servir (puede haberse editado a mano)."""
        if archivo.suffix != ".gltf":
            return True, None
        try:
            cls.validar_modelo(".gltf", archivo.read_bytes())
        except ErrorHttp as e:
            return False, str(e)
        return True, None

    def listar_modelos(self):
        carpeta = ruta_segura(self.previz, "modelos")
        if not carpeta.is_dir():
            return []
        salida = []
        for p in sorted(carpeta.iterdir()):
            if p.is_file() and PATRON_MODELO.fullmatch(p.name):
                valido, motivo = self.estado_modelo(p)
                item = {"nombre": p.name, "valido": valido}
                if motivo:
                    item["motivo"] = motivo
                salida.append(item)
        return salida

    def _siguiente_rec(self):
        n = 1
        while (ruta_segura(self.previz, "videos", f"rec_{n:03d}.mp4").exists()
               or ruta_segura(self.previz, "videos", f"rec_{n:03d}.json").exists()):
            n += 1
        return n

    def _codificar(self, ex, ffmpeg, ffprobe, video, meta_ruta):
        cmd = [ffmpeg, "-y", "-v", "error", "-framerate", str(ex["fps"]), "-i", str(ex["dir"] / "f_%05d.png"),
               "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
               "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv",
               "-movflags", "+faststart", str(video)]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT_FFMPEG)
        except subprocess.TimeoutExpired:
            raise ErrorHttp(500, "ffmpeg superó el tiempo máximo")
        except OSError as e:
            raise ErrorHttp(500, f"No se pudo ejecutar ffmpeg ({ffmpeg}): {e}")
        if r.returncode != 0 or not video.is_file():
            raise ErrorHttp(500, "ffmpeg falló: " + (r.stderr or "")[-400:])
        try:
            p = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-count_frames",
                                "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames,color_space,color_primaries,color_transfer,color_range",
                                "-show_entries", "format=duration", "-of", "json", str(video)],
                               capture_output=True, text=True, timeout=TIMEOUT_FFPROBE)
            info = json.loads(p.stdout)
            flujo = info["streams"][0]
            num, den = flujo["r_frame_rate"].split("/")
            fps = round(int(num) / int(den), 3)
            fps = int(fps) if fps == int(fps) else fps
            medido = {"ancho": int(flujo["width"]), "alto": int(flujo["height"]), "fps": fps,
                      "fotogramas": int(flujo["nb_read_frames"]), "duracion_s": round(float(info["format"]["duration"]), 4)}
        except subprocess.TimeoutExpired:
            raise ErrorHttp(500, "ffprobe superó el tiempo máximo")
        except OSError as e:
            raise ErrorHttp(500, f"No se pudo ejecutar ffprobe ({ffprobe}): {e}")
        except (ValueError, KeyError, IndexError, TypeError, ZeroDivisionError) as e:
            raise ErrorHttp(500, f"ffprobe no pudo medir el video: {e}")
        meta = {"trayectoria": ex["trayectoria"], "fps": medido["fps"], "resolucion": [medido["ancho"], medido["alto"]],
                "fotogramas": medido["fotogramas"], "duracion_s": medido["duracion_s"], "ffprobe": info,
                "pedido": {"fps": ex["fps"], "ancho": ex["ancho"], "alto": ex["alto"], "total": ex["total"]},
                "creado": datetime.now().isoformat(timespec="seconds")}
        try:
            with open(meta_ruta, "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2, ensure_ascii=False)
                f.write("\n")
        except OSError as e:
            raise ErrorHttp(500, f"No se pudo escribir el JSON de metadatos: {e}")
        return medido

    def exportar_cerrar(self, datos):
        ex = self._sesion(datos)
        faltan = [i for i in range(ex["total"]) if not ruta_segura(ex["dir"], f"f_{i:05d}.png").is_file()]
        if faltan:
            raise ErrorHttp(400, f"Faltan {len(faltan)} fotogramas: {faltan[:20]}", {"faltan": faltan})
        ffmpeg = self.ffmpeg or shutil.which("ffmpeg")
        ffprobe = self.ffprobe or shutil.which("ffprobe")
        n = self._siguiente_rec()
        video = ruta_segura(self.previz, "videos", f"rec_{n:03d}.mp4")
        meta_ruta = ruta_segura(self.previz, "videos", f"rec_{n:03d}.json")
        try:
            if not ffmpeg or not ffprobe:
                raise ErrorHttp(500, "No se encontró ffmpeg o ffprobe en el PATH")
            medido = self._codificar(ex, ffmpeg, ffprobe, video, meta_ruta)
        except BaseException as e:
            # Cualquier fallo: sin mp4 ni json parciales, sin carpeta temporal y con la sesión liberada.
            for parcial in (video, meta_ruta):
                try:
                    parcial.unlink()
                except OSError:
                    pass
            self._liberar(ex)
            if isinstance(e, ErrorHttp) or not isinstance(e, Exception):
                raise
            raise ErrorHttp(500, f"Error al codificar: {e}")
        self._liberar(ex)
        return {"ruta": self.ruta_relativa_repo(video), "ancho": medido["ancho"], "alto": medido["alto"],
                "fps": medido["fps"], "fotogramas": medido["fotogramas"], "duracion_s": medido["duracion_s"]}

    def exportar_cancelar(self, datos):
        ex = self._sesion(datos)
        self._liberar(ex)
        return {"ok": True}

    def guardar_captura(self, png):
        with self.bloqueo:
            return self._guardar_captura(png)

    def _guardar_captura(self, png):
        if png[:8] != FIRMA_PNG or png[12:16] != b"IHDR" or len(png) < 33:
            raise ErrorPrevis("Los datos no son un PNG válido")
        ancho, alto = struct.unpack(">II", png[16:24])
        n = 1
        while ruta_segura(self.previz, "capturas", f"cap_{n:03d}.png").exists():
            n += 1
        destino = ruta_segura(self.previz, "capturas", f"cap_{n:03d}.png")
        destino.write_bytes(png)
        return {"ruta": self.ruta_relativa_repo(destino), "ancho": ancho, "alto": alto}


class Manejador(BaseHTTPRequestHandler):
    server_version = "PrevizLocal/1.0"
    ctx = None  # se asigna en crear_servidor
    timeout = 30  # segundos por operación de socket: un cliente lento no bloquea un hilo para siempre

    def log_message(self, fmt, *args):
        estado = args[1] if len(args) > 1 else ''
        if self.path.endswith("/api/export/frame") and str(estado) == "200":
            return  # un registro por fotograma saturaría la salida
        registrar(f"[previz] {self.command} {self.path} -> {estado}\n")

    # ------------------------------------------------------------ respuestas
    def _enviar(self, codigo, cuerpo, mime):
        self.send_response(codigo)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(cuerpo)

    def _error_interno(self, e):
        registrar("[previz] error interno:\n" + traceback.format_exc())
        try:
            self._error(500, f"Error interno del servidor ({type(e).__name__})")
        except OSError:
            pass

    def _error_es(self, e):
        """Error de E/S del servidor: 500 JSON (si el cliente ya se fue, no se puede responder)."""
        registrar(f"[previz] error de E/S: {e}\n")
        try:
            self._error(500, f"Error de E/S: {e}")
        except OSError:
            pass

    def _json(self, codigo, obj):
        self._enviar(codigo, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json")

    def _error(self, codigo, mensaje):
        self._json(codigo, {"error": mensaje})

    def _puertos_permitidos(self):
        p = self.server.server_address[1]
        return f"127.0.0.1:{p}", f"localhost:{p}"

    def _validar_peticion(self, con_cuerpo):
        """Comprueba Host (siempre) y Origin/Content-Type (si hay cuerpo). Lanza ErrorHttp."""
        hosts = self._puertos_permitidos()
        if self.headers.get("Host", "") not in hosts:
            raise ErrorHttp(403, "Host no permitido")
        if not con_cuerpo:
            return
        origen = self.headers.get("Origin")
        if origen is not None and origen not in tuple(f"http://{h}" for h in hosts):
            raise ErrorHttp(403, "Origin no permitido")
        tipo = self.headers.get("Content-Type", "").split(";")[0].strip().lower()
        if tipo != "application/json":
            raise ErrorHttp(415, "Se requiere Content-Type: application/json")

    def _drenar(self):
        """Lee y descarta un cuerpo pequeño no consumido, para no cerrar el socket con datos pendientes
        (el cliente recibiría un reinicio de conexión en vez de la respuesta de error)."""
        if getattr(self, "_leido", False):
            return
        self._leido = True
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if 0 < n <= 1024 * 1024 and not self.headers.get("Transfer-Encoding"):
                self.rfile.read(n)
        except (ValueError, OSError):
            pass

    def _leer_cuerpo(self):
        self._leido = True
        if self.headers.get("Transfer-Encoding"):
            self.close_connection = True
            raise ErrorHttp(411, "Transfer-Encoding no soportado; envíe Content-Length")
        bruto = self.headers.get("Content-Length")
        if bruto is None:
            self.close_connection = True
            raise ErrorHttp(411, "Falta Content-Length")
        try:
            n = int(bruto)
        except ValueError:
            self.close_connection = True
            raise ErrorHttp(400, "Content-Length no válido")
        if n < 0:
            self.close_connection = True
            raise ErrorHttp(400, "Content-Length negativo")
        if n > LIMITE_CUERPO:
            self.close_connection = True
            raise ErrorHttp(413, "Cuerpo demasiado grande")
        return self.rfile.read(n)

    # ------------------------------------------------------------------ GET
    def do_GET(self):
        ruta = self.path.split("?", 1)[0]
        try:
            self._validar_peticion(False)
            if ruta == "/api/estado":
                ref = self.ctx.referencia()
                return self._json(200, {
                    "proyecto": self.ctx.proyecto, "toma": self.ctx.toma,
                    "previz": self.ctx.ruta_relativa_repo(self.ctx.previz),
                    "referencia": ref.name if ref else None,
                    "escena_existe": self.ctx.escena.is_file()})
            if ruta == "/api/escena/version":
                return self._json(200, {"version": self.ctx.version_escena()})
            if ruta == "/api/escena":
                contenido = self.ctx.leer_escena()
                if contenido is None:
                    return self._error(404, "Aún no hay escena.json")
                return self._enviar(200, contenido, "application/json")
            if ruta == "/api/referencia":
                ref = self.ctx.referencia()
                if not ref:
                    return self._error(404, "No hay referencia")
                return self._enviar(200, ref.read_bytes(), MIME.get(ref.suffix.lower(), "application/octet-stream"))
            if ruta == "/api/modelos":
                return self._json(200, {"modelos": self.ctx.listar_modelos()})
            if ruta.startswith("/api/modelos/"):
                from urllib.parse import unquote
                nombre = unquote(ruta[len("/api/modelos/"):])
                if not PATRON_MODELO.fullmatch(nombre):
                    return self._error(400, "Nombre de modelo no válido")
                archivo = ruta_segura(self.ctx.previz, "modelos", nombre)
                if not archivo.is_file():
                    return self._error(404, "El modelo no existe")
                valido, motivo = self.ctx.estado_modelo(archivo)
                if not valido:
                    return self._error(422, f"Modelo no válido: {motivo}")
                return self._enviar(200, archivo.read_bytes(), MIME.get(archivo.suffix, "application/octet-stream"))
            if ruta.startswith("/api/"):
                return self._error(404, "Ruta de API desconocida")
            return self._estatico(ruta)
        except ErrorHttp as e:
            self._error(e.codigo, str(e))
        except (ErrorPrevis, ValueError) as e:
            self._error(400, str(e))
        except OSError as e:
            self._error_es(e)
        except Exception as e:
            self._error_interno(e)

    do_HEAD = do_GET

    def _estatico(self, ruta):
        from urllib.parse import unquote
        rel = unquote(ruta).lstrip("/") or "index.html"
        try:
            p = ruta_segura(WEB, rel)
        except ErrorPrevis:
            return self._error(404, "No encontrado")
        if p.is_dir():
            p = p / "index.html"
        if not p.is_file():
            return self._error(404, "No encontrado")
        self._enviar(200, p.read_bytes(), MIME.get(p.suffix.lower(), "application/octet-stream"))

    # ------------------------------------------------------------------ PUT
    def do_PUT(self):
        if self.path.split("?", 1)[0] != "/api/escena":
            return self._error(404, "Ruta de API desconocida")
        try:
            self._validar_peticion(True)
            cuerpo = self._leer_cuerpo()
            try:
                datos = json_estricto(cuerpo.decode("utf-8"))
            except ValueError as e:
                return self._error(400, f"JSON no válido: {e}")
            errores = esquema.validate(datos)
            if errores:
                return self._json(400, {"error": "La escena no cumple el esquema", "errores": errores})
            respaldo = self.ctx.guardar_escena(datos)
            self._json(200, {"ok": True, "respaldo": respaldo, "version": self.ctx.version_escena()})
        except ErrorHttp as e:
            self._drenar()
            self._error(e.codigo, str(e))
        except ErrorPrevis as e:
            self._error(400, str(e))
        except OSError as e:
            self._error_es(e)
        except Exception as e:
            self._error_interno(e)

    # ----------------------------------------------------------------- POST
    def do_POST(self):
        ruta = self.path.split("?", 1)[0]
        rutas = {"/api/captura": self._post_captura, "/api/export/iniciar": self.ctx.exportar_iniciar,
                 "/api/export/frame": self.ctx.exportar_frame, "/api/export/cerrar": self.ctx.exportar_cerrar,
                 "/api/export/cancelar": self.ctx.exportar_cancelar, "/api/modelo": self._post_modelo}
        if ruta not in rutas:
            return self._error(404, "Ruta de API desconocida")
        try:
            self._validar_peticion(True)
            cuerpo = self._leer_cuerpo()
            try:
                datos = json_estricto(cuerpo.decode("utf-8"))
            except ValueError:
                return self._error(400, "JSON no válido")
            if not isinstance(datos, dict):
                return self._error(400, "Se esperaba un objeto JSON")
            self._json(200, rutas[ruta](datos))
        except ErrorHttp as e:
            self._drenar()
            self._json(e.codigo, {"error": str(e), **e.extra})
        except ErrorPrevis as e:
            self._error(400, str(e))
        except OSError as e:
            self._error_es(e)
        except Exception as e:
            self._error_interno(e)

    def _post_modelo(self, datos):
        b64 = datos.get("base64")
        if not isinstance(b64, str):
            raise ErrorHttp(400, "Se esperaba {\"nombre\": \"...\", \"base64\": \"...\"}")
        try:
            contenido = base64.b64decode(b64, validate=True)
        except (binascii.Error, ValueError):
            raise ErrorHttp(400, "Base64 no válido")
        return self.ctx.guardar_modelo(datos.get("nombre"), contenido)

    def _post_captura(self, datos):
        b64 = datos.get("png_base64")
        if not isinstance(b64, str):
            raise ErrorHttp(400, "Se esperaba {\"png_base64\": \"...\"}")
        if b64.startswith("data:"):
            b64 = b64.split(",", 1)[-1]
        try:
            png = base64.b64decode(b64, validate=True)
        except (binascii.Error, ValueError):
            raise ErrorHttp(400, "Base64 no válido")
        return self.ctx.guardar_captura(png)


def crear_servidor(raiz, proyecto, toma, puerto=0):
    """Crea (sin bloquear) el servidor ligado a 127.0.0.1. Para pruebas: puerto=0 (efímero)."""
    ctx = Contexto(raiz, proyecto, toma)
    clase = type("ManejadorToma", (Manejador,), {"ctx": ctx})
    srv = ThreadingHTTPServer(("127.0.0.1", puerto), clase)
    srv.daemon_threads = True
    srv.ctx = ctx
    return srv


def main():
    ap = argparse.ArgumentParser(description="Servidor local de previz 3D (127.0.0.1).")
    ap.add_argument("--proyecto", required=True, help="Carpeta del proyecto, p. ej. rtvp_imbengal_ai")
    ap.add_argument("--toma", required=True, help="Ruta de la toma dentro del proyecto, p. ej. 05_escenas/ESC_013_bus/01_acera")
    ap.add_argument("--puerto", type=int, default=8765)
    ap.add_argument("--raiz", default=str(RAIZ_POR_DEFECTO), help="Carpeta que contiene los proyectos")
    ap.add_argument("--no-abrir", action="store_true", help="No abrir el navegador")
    a = ap.parse_args()
    try:
        srv = crear_servidor(a.raiz, a.proyecto, a.toma, a.puerto)
    except ErrorPrevis as e:
        sys.exit(f"Error: {e}")
    except OSError as e:
        sys.exit(f"Error al abrir el puerto {a.puerto}: {e}")
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"Previz: {srv.ctx.ruta_relativa_repo(srv.ctx.previz)}\nAbre {url}  (Ctrl+C para cerrar)")
    if not a.no_abrir:
        threading.Timer(0.5, webbrowser.open, args=(url,)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando...")
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
