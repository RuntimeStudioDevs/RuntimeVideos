"""Servidor local de la herramienta de previz 3D (solo 127.0.0.1, solo biblioteca estándar)."""
import argparse
import base64
import binascii
import json
import re
import shutil
import struct
import sys
import threading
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
EXT_REFERENCIA = ("png", "jpg", "jpeg", "webp")

MIME = {
    ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mjs": "text/javascript",
    ".css": "text/css; charset=utf-8", ".json": "application/json", ".png": "image/png",
    ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".svg": "image/svg+xml",
    ".glb": "model/gltf-binary", ".gltf": "model/gltf+json", ".obj": "text/plain",
    ".txt": "text/plain; charset=utf-8",
}


class ErrorPrevis(Exception):
    pass


class ErrorHttp(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo = codigo


def _constante_invalida(nombre):
    raise ValueError(f"Constante JSON no permitida: {nombre}")


def json_estricto(texto):
    return json.loads(texto, parse_constant=_constante_invalida)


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
        for sub in ("capturas", "videos", "_iteraciones"):
            ruta_segura(self.previz, sub).mkdir(parents=True, exist_ok=True)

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

    def guardar_escena(self, datos):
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
            shutil.move(str(destino), str(r))
            respaldo = self.ruta_relativa_repo(r)
        with open(destino, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=2, ensure_ascii=False)
            f.write("\n")
        return respaldo

    def guardar_captura(self, png):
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

    def log_message(self, fmt, *args):
        sys.stderr.write(f"[previz] {self.command} {self.path} -> {args[1] if len(args) > 1 else ''}\n")

    # ------------------------------------------------------------ respuestas
    def _enviar(self, codigo, cuerpo, mime):
        self.send_response(codigo)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(cuerpo)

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

    def _leer_cuerpo(self):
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
            if ruta == "/api/escena":
                if not self.ctx.escena.is_file():
                    return self._error(404, "Aún no hay escena.json")
                return self._enviar(200, self.ctx.escena.read_bytes(), "application/json")
            if ruta == "/api/referencia":
                ref = self.ctx.referencia()
                if not ref:
                    return self._error(404, "No hay referencia")
                return self._enviar(200, ref.read_bytes(), MIME.get(ref.suffix.lower(), "application/octet-stream"))
            if ruta.startswith("/api/"):
                return self._error(404, "Ruta de API desconocida")
            return self._estatico(ruta)
        except ErrorHttp as e:
            self._error(e.codigo, str(e))
        except (ErrorPrevis, ValueError) as e:
            self._error(400, str(e))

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
            self._json(200, {"ok": True, "respaldo": self.ctx.guardar_escena(datos)})
        except ErrorHttp as e:
            self._error(e.codigo, str(e))
        except ErrorPrevis as e:
            self._error(400, str(e))

    # ----------------------------------------------------------------- POST
    def do_POST(self):
        if self.path.split("?", 1)[0] != "/api/captura":
            return self._error(404, "Ruta de API desconocida")
        try:
            self._validar_peticion(True)
            cuerpo = self._leer_cuerpo()
            try:
                datos = json_estricto(cuerpo.decode("utf-8"))
                b64 = datos["png_base64"]
                if not isinstance(b64, str):
                    raise TypeError
            except (ValueError, KeyError, TypeError):
                return self._error(400, "Se esperaba {\"png_base64\": \"...\"}")
            if b64.startswith("data:"):
                b64 = b64.split(",", 1)[-1]
            try:
                png = base64.b64decode(b64, validate=True)
            except (binascii.Error, ValueError):
                return self._error(400, "Base64 no válido")
            self._json(200, self.ctx.guardar_captura(png))
        except ErrorHttp as e:
            self._error(e.codigo, str(e))
        except ErrorPrevis as e:
            self._error(400, str(e))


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
