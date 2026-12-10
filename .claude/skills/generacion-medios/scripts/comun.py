#!/usr/bin/env python3
"""Utilidades compartidas de la skill generacion-medios. Solo biblioteca estándar de Python.

Reglas de seguridad:
  - Resuelve claves API desde herramientas/panel/credenciales.py (CREDENCIALES → JSON DPAPI → VARIABLE).
  - Nunca imprime, devuelve en errores ni registra en disco el valor de ninguna clave.
  - Nunca sobrescribe archivos de medios existentes salvo autorización explícita (sobrescribir=True).
"""
import base64
import json
import mimetypes
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime

sys.dont_write_bytecode = True

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(AQUI))))
PANEL_DIR = os.path.join(RAIZ, "herramientas", "panel")
if PANEL_DIR not in sys.path:
    sys.path.insert(0, PANEL_DIR)

import credenciales  # noqa: E402

SIN_VENTANA = 0x08000000 if os.name == "nt" else 0
USER_AGENT = "RuntimeVideos-generacion-medios/1.0"


class ErrorGeneracion(Exception):
    """Error controlado en la generación de medios."""


class ErrorProteccionArchivo(ErrorGeneracion):
    """Se intentó sobrescribir un archivo existente sin --sobrescribir."""


class ErrorAPI(ErrorGeneracion):
    """Error HTTP o de protocolo al consultar una API externa."""

    def __init__(self, mensaje, status=None, detalle=None):
        super().__init__(mensaje)
        self.status = status
        self.detalle = detalle


def configurar_salida_utf8():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def ahora_iso():
    return datetime.now().astimezone().isoformat(timespec="seconds")


# ------------------------------------------------------------------ Credenciales
def estado_claves(nombres, modo="all"):
    """Devuelve dict con disponibilidad de claves (solo fuentes, nunca valores)."""
    detalle = {n: credenciales.estado(n) for n in nombres}
    if modo == "any":
        lista = any(bool(v) for v in detalle.values())
    elif modo == "optional":
        lista = True
    else:
        lista = all(bool(v) for v in detalle.values())
    return {"ok": lista, "modo": modo, "claves": detalle}


def resolver_clave(nombre, obligatoria=True):
    valor, fuente = credenciales.resolver(nombre)
    if not valor and obligatoria:
        raise ErrorGeneracion(
            f"Falta la clave {nombre}. Configúrala en herramientas/panel/panel.pyw "
            f"(pestaña Claves API) o como variable de entorno {nombre}."
        )
    return valor, fuente


def resolver_primera_clave(nombres, obligatoria=True):
    valor, fuente, nombre = credenciales.resolver_primera(nombres)
    if not valor and obligatoria:
        lista = " o ".join(nombres)
        raise ErrorGeneracion(
            f"Falta una clave ({lista}). Configúrala en herramientas/panel/panel.pyw "
            f"(pestaña Claves API) o como variable de entorno."
        )
    return valor, fuente, nombre


# ------------------------------------------------------------------ HTTP (stdlib)
def _limpiar_error_http(body_bytes):
    texto = (body_bytes or b"").decode("utf-8", errors="replace").strip()
    return texto[:500] if texto else ""


def http_json(method, url, headers=None, payload=None, timeout=120):
    hdrs = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            status = getattr(resp, "status", 200)
            if not raw:
                return status, {}
            try:
                return status, json.loads(raw.decode("utf-8"))
            except ValueError as exc:
                raise ErrorAPI(f"La respuesta no es JSON válido ({url}).", status=status,
                               detalle=_limpiar_error_http(raw)) from exc
    except urllib.error.HTTPError as exc:
        detalle = _limpiar_error_http(exc.read())
        raise ErrorAPI(f"HTTP {exc.code} al llamar a {url}: {detalle}",
                       status=exc.code, detalle=detalle) from exc
    except urllib.error.URLError as exc:
        raise ErrorAPI(f"Error de red al conectar con {url}: {exc.reason}") from exc


def http_bytes(method, url, headers=None, payload=None, timeout=240):
    hdrs = {"User-Agent": USER_AGENT}
    if headers:
        hdrs.update(headers)
    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            status = getattr(resp, "status", 200)
            ctype = resp.headers.get("Content-Type", "") if resp.headers else ""
            return status, ctype, raw
    except urllib.error.HTTPError as exc:
        detalle = _limpiar_error_http(exc.read())
        raise ErrorAPI(f"HTTP {exc.code} al descargar de {url}: {detalle}",
                       status=exc.code, detalle=detalle) from exc
    except urllib.error.URLError as exc:
        raise ErrorAPI(f"Error de red al descargar de {url}: {exc.reason}") from exc


# ------------------------------------------------------------------ Archivos y medios
def comprobar_destino_disponible(ruta, sobrescribir=False):
    if os.path.exists(ruta) and not sobrescribir:
        raise ErrorProteccionArchivo(
            f"El archivo ya existe y está protegido: {ruta}. "
            "Usa --sobrescribir solo con autorización explícita del usuario."
        )


def guardar_bytes(data, ruta, sobrescribir=False):
    comprobar_destino_disponible(ruta, sobrescribir=sobrescribir)
    carpeta = os.path.dirname(os.path.abspath(ruta))
    os.makedirs(carpeta, exist_ok=True)
    tmp = ruta + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, ruta)
    return ruta


def descargar_url(url, ruta, headers=None, sobrescribir=False, timeout=300):
    comprobar_destino_disponible(ruta, sobrescribir=sobrescribir)
    _status, ctype, data = http_bytes("GET", url, headers=headers, timeout=timeout)
    if not data:
        raise ErrorAPI(f"La descarga desde {url} devolvió 0 bytes.")
    guardar_bytes(data, ruta, sobrescribir=sobrescribir)
    return ruta, ctype, len(data)


def detectar_extension_imagen(data, content_type=""):
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"
    ct = (content_type or "").lower()
    if "png" in ct:
        return ".png"
    if "webp" in ct:
        return ".webp"
    return ".jpg"


def archivo_a_base64(ruta):
    if not os.path.isfile(ruta):
        raise ErrorGeneracion(f"No existe el archivo de referencia: {ruta}")
    mime, _ = mimetypes.guess_type(ruta)
    mime = mime or "image/jpeg"
    with open(ruta, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return mime, b64


def archivo_a_data_uri(ruta):
    mime, b64 = archivo_a_base64(ruta)
    return f"data:{mime};base64,{b64}"


def verificar_ffprobe(ruta):
    """Mide propiedades reales de una imagen o video con ffprobe ([MED])."""
    if not os.path.isfile(ruta):
        return {"ok": False, "error": f"No existe el archivo: {ruta}"}
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", ruta,
    ]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=30, creationflags=SIN_VENTANA)
    except OSError as exc:
        return {"ok": False, "error": f"No se pudo ejecutar ffprobe: {exc}"}
    if r.returncode != 0:
        return {"ok": False, "error": (r.stderr or "ffprobe falló").strip()[:300]}
    try:
        info = json.loads(r.stdout)
    except ValueError:
        return {"ok": False, "error": "Salida JSON inválida de ffprobe."}
    streams = info.get("streams") or []
    fmt = info.get("format") or {}
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not video:
        return {"ok": False, "error": "El archivo no contiene pista visual válida."}
    dur = fmt.get("duration") or video.get("duration")
    try:
        dur_s = round(float(dur), 3) if dur is not None else None
    except ValueError:
        dur_s = None
    return {
        "ok": True,
        "width": video.get("width"),
        "height": video.get("height"),
        "codec": video.get("codec_name"),
        "duration_s": dur_s,
        "has_audio": audio is not None,
        "audio_codec": audio.get("codec_name") if audio else None,
        "size_bytes": os.path.getsize(ruta),
    }


# ------------------------------------------------------------------ Lectura de proyectos
def leer_json(ruta):
    if not os.path.isfile(ruta):
        raise ErrorGeneracion(f"No se encontró el archivo JSON requerido: {ruta}")
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def extraer_bloque_codigo(texto):
    """Extrae el primer bloque fenced (```...```) de un Markdown; si no hay, devuelve el texto."""
    m = re.search(r"```(?:[a-zA-Z0-9_-]*)\r?\n(.*?)\r?\n```", texto, re.S)
    return m.group(1).strip() if m else texto.strip()


def extraer_prompts_imagenes(ruta_md):
    """Lee prompts_imagenes.md y devuelve {ID: prompt} usando encabezados ##/###."""
    if not os.path.isfile(ruta_md):
        raise ErrorGeneracion(f"No se encontró el archivo de prompts: {ruta_md}")
    with open(ruta_md, encoding="utf-8") as f:
        contenido = f.read()
    secciones = re.split(r"(?m)^(#{2,4}\s+.+)$", contenido)
    prompts = {}
    for i in range(1, len(secciones), 2):
        encabezado = secciones[i].strip()
        cuerpo = secciones[i + 1] if i + 1 < len(secciones) else ""
        m_id = re.search(r"\b((?:GRID|REFERENCE|BOARD)_[A-Z0-9_]+)\b", encabezado)
        if not m_id:
            continue
        bloque = extraer_bloque_codigo(cuerpo)
        if bloque:
            prompts[m_id.group(1)] = bloque
    return prompts


def extraer_prompt_clip(ruta_md):
    if not os.path.isfile(ruta_md):
        raise ErrorGeneracion(f"No se encontró el prompt del clip: {ruta_md}")
    with open(ruta_md, encoding="utf-8") as f:
        return extraer_bloque_codigo(f.read())


def construir_prompts_vistas_individuales(plan_grids, grid_id, inventario=None, estilo_resumen=None):
    """Genera prompts cortos (1 por celda ocupada) para el modo adaptativo de modelos ligeros."""
    grid = next((g for g in plan_grids.get("grids", []) if g.get("grid_id") == grid_id), None)
    if not grid:
        raise ErrorGeneracion(f"No existe {grid_id} en plan_grids.json.")
    mapa_activos = {}
    if inventario:
        for a in inventario.get("assets", []):
            mapa_activos[a["asset_id"]] = a
    vistas = []
    vistos_merge = set()
    for celda in grid.get("cells", []):
        if celda.get("empty"):
            continue
        cid = celda.get("cell", "C00")
        if cid in vistos_merge:
            continue
        for m in celda.get("merged_with") or []:
            vistos_merge.add(m)
        aid = celda.get("asset_id")
        activo = mapa_activos.get(aid, {}) if aid else {}
        nombre = activo.get("name") or aid or "subject"
        spec = (activo.get("canonical_spec") or "").strip()
        vista = celda.get("view") or "front view"
        encuadre = celda.get("framing") or ""
        detalles = ", ".join(celda.get("required_details") or [])
        partes = [
            f"Single clean visual reference image of {nombre}, {vista}",
        ]
        if encuadre:
            partes.append(f"framing: {encuadre}")
        if spec:
            partes.append(spec)
        if detalles:
            partes.append(f"required details: {detalles}")
        if estilo_resumen:
            partes.append(f"style: {estilo_resumen}")
        partes.append(
            "plain neutral studio background, even neutral lighting, single subject only, "
            "no text, no watermark, no logos, no collage, no grid"
        )
        vistas.append({
            "cell": cid,
            "asset_id": aid,
            "view": vista,
            "prompt": ". ".join(p.strip().rstrip(".") for p in partes if p and p.strip()) + ".",
        })
    return vistas


def registrar_log(ruta_log, entrada):
    """Añade una entrada trazable (sin secretos) a generacion_log.json."""
    carpeta = os.path.dirname(os.path.abspath(ruta_log))
    os.makedirs(carpeta, exist_ok=True)
    if os.path.isfile(ruta_log):
        try:
            with open(ruta_log, encoding="utf-8") as f:
                doc = json.load(f)
        except (OSError, ValueError):
            doc = {"schema_version": "1.0.0", "entries": []}
    else:
        doc = {"schema_version": "1.0.0", "entries": []}
    registro = dict(entrada)
    registro.setdefault("timestamp", ahora_iso())
    registro["ai_generated"] = True
    doc.setdefault("entries", []).append(registro)
    doc["updated_at"] = ahora_iso()
    tmp = ruta_log + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    os.replace(tmp, ruta_log)
    return ruta_log
