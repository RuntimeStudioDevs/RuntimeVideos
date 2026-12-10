#!/usr/bin/env python3
"""Claves API de RuntimeVideos: guardar, leer y borrar sin texto plano. Solo biblioteca estándar.

Fuentes, en orden de lectura (resolver):
  1. CREDENCIALES  Administrador de credenciales de Windows (destino «RuntimeVideos/<NOMBRE>»).
  2. JSON          configuracion/claves.json, cifrado con DPAPI para el usuario de Windows
                   (en .gitignore; solo se puede descifrar con esta misma cuenta en este equipo).
  3. VARIABLE      variable de entorno del proceso (o de usuario, escrita por el panel si se pide).

Nunca imprime, registra ni devuelve en mensajes de error el valor de una clave.

Uso desde línea de comandos (sin valores en la salida):
  python -I herramientas/panel/credenciales.py estado
"""
import base64
import ctypes
import json
import os
import sys
from ctypes import wintypes

sys.dont_write_bytecode = True

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CARPETA_CONFIG = os.path.join(RAIZ, "configuracion")
ARCHIVO_JSON = os.path.join(CARPETA_CONFIG, "claves.json")
PREFIJO = "RuntimeVideos/"
ENTROPIA = b"RuntimeVideos-claves-v1"

# Claves que usa el proyecto (todas opcionales; cada usuario configura solo los proveedores que use).
# Referencias: banco-skills/propios/limites-de-modelos-de-{analisis,imagen,video}.md
GRUPOS_CLAVES = [
    ("Análisis y Gemini (analisis-visual / generacion-medios)", [
        ("GROQ_API_KEY", "Groq API (motor groq de analisis-visual)"),
        ("GEMINI_API_KEY", "Gemini API (analisis-visual y generacion-medios; imágenes requieren facturación)"),
        ("GOOGLE_API_KEY", "Gemini API, nombre alternativo (si existen ambas, tiene prioridad)"),
    ]),
    ("Generación de imágenes y video (generacion-medios, BYOK)", [
        ("CLOUDFLARE_API_TOKEN", "Cloudflare Workers AI — API Token (FLUX.1 [schnell], 10.000 Neurons/día gratis)"),
        ("CLOUDFLARE_ACCOUNT_ID", "Cloudflare Workers AI — Account ID (requerido junto a CLOUDFLARE_API_TOKEN)"),
        ("POLLINATIONS_API_KEY", "Pollinations.ai — clave sk_ (imágenes y video, enter.pollinations.ai)"),
        ("FAL_KEY", "Fal.ai — agregador de imágenes y video (FLUX, LTX, Wan, Kling; pago por uso)"),
        ("REPLICATE_API_TOKEN", "Replicate — agregador de imágenes y video (pago por uso)"),
        ("LTX_API_KEY", "Lightricks LTX API v2 — video LTX-2.5 con audio nativo (pago por segundo)"),
    ]),
]

CLAVES = {nombre: desc for _grupo, items in GRUPOS_CLAVES for nombre, desc in items}

ES_WINDOWS = os.name == "nt"


class ErrorCredenciales(Exception):
    pass


def _validar_nombre(nombre):
    if not nombre or not all(c.isalnum() or c == "_" for c in nombre):
        raise ErrorCredenciales("Nombre de clave no válido (solo letras, números y _).")


# ---------------------------------------------------------------- Administrador de credenciales
if ES_WINDOWS:
    class _FILETIME(ctypes.Structure):
        _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

    class _CREDENTIALW(ctypes.Structure):
        _fields_ = [
            ("Flags", wintypes.DWORD),
            ("Type", wintypes.DWORD),
            ("TargetName", wintypes.LPWSTR),
            ("Comment", wintypes.LPWSTR),
            ("LastWritten", _FILETIME),
            ("CredentialBlobSize", wintypes.DWORD),
            ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
            ("Persist", wintypes.DWORD),
            ("AttributeCount", wintypes.DWORD),
            ("Attributes", ctypes.c_void_p),
            ("TargetAlias", wintypes.LPWSTR),
            ("UserName", wintypes.LPWSTR),
        ]

    class _DATA_BLOB(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_ubyte))]

    _advapi = ctypes.WinDLL("advapi32", use_last_error=True)
    _crypt = ctypes.WinDLL("crypt32", use_last_error=True)
    _kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    _user = ctypes.WinDLL("user32", use_last_error=True)

    _PCRED = ctypes.POINTER(_CREDENTIALW)
    _advapi.CredWriteW.argtypes = [_PCRED, wintypes.DWORD]
    _advapi.CredWriteW.restype = wintypes.BOOL
    _advapi.CredReadW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.POINTER(_PCRED)]
    _advapi.CredReadW.restype = wintypes.BOOL
    _advapi.CredDeleteW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD]
    _advapi.CredDeleteW.restype = wintypes.BOOL
    _advapi.CredFree.argtypes = [ctypes.c_void_p]
    _advapi.CredFree.restype = None

    _PBLOB = ctypes.POINTER(_DATA_BLOB)
    _crypt.CryptProtectData.argtypes = [_PBLOB, wintypes.LPCWSTR, _PBLOB, ctypes.c_void_p, ctypes.c_void_p,
                                        wintypes.DWORD, _PBLOB]
    _crypt.CryptProtectData.restype = wintypes.BOOL
    _crypt.CryptUnprotectData.argtypes = [_PBLOB, ctypes.c_void_p, _PBLOB, ctypes.c_void_p, ctypes.c_void_p,
                                          wintypes.DWORD, _PBLOB]
    _crypt.CryptUnprotectData.restype = wintypes.BOOL
    _kernel.LocalFree.argtypes = [ctypes.c_void_p]
    _kernel.LocalFree.restype = ctypes.c_void_p

_CRED_TYPE_GENERIC = 1
_CRED_PERSIST_LOCAL_MACHINE = 2
_ERROR_NOT_FOUND = 1168
_CRYPTPROTECT_UI_FORBIDDEN = 0x1


def _cm_escribir(nombre, valor):
    datos = valor.encode("utf-8")
    buf = (ctypes.c_ubyte * len(datos)).from_buffer_copy(datos)
    cred = _CREDENTIALW()
    cred.Type = _CRED_TYPE_GENERIC
    cred.TargetName = PREFIJO + nombre
    cred.UserName = nombre
    cred.Comment = "RuntimeVideos: clave API guardada desde el panel"
    cred.CredentialBlobSize = len(datos)
    cred.CredentialBlob = ctypes.cast(buf, ctypes.POINTER(ctypes.c_ubyte))
    cred.Persist = _CRED_PERSIST_LOCAL_MACHINE
    if not _advapi.CredWriteW(ctypes.byref(cred), 0):
        raise ErrorCredenciales(f"No se pudo guardar en el Administrador de credenciales (error {ctypes.get_last_error()}).")


def _cm_leer(nombre):
    p = _PCRED()
    if not _advapi.CredReadW(PREFIJO + nombre, _CRED_TYPE_GENERIC, 0, ctypes.byref(p)):
        err = ctypes.get_last_error()
        if err == _ERROR_NOT_FOUND:
            return None
        raise ErrorCredenciales(f"No se pudo leer del Administrador de credenciales (error {err}).")
    try:
        c = p.contents
        return ctypes.string_at(c.CredentialBlob, c.CredentialBlobSize).decode("utf-8")
    finally:
        _advapi.CredFree(p)


def _cm_borrar(nombre):
    if not _advapi.CredDeleteW(PREFIJO + nombre, _CRED_TYPE_GENERIC, 0):
        err = ctypes.get_last_error()
        if err != _ERROR_NOT_FOUND:
            raise ErrorCredenciales(f"No se pudo borrar del Administrador de credenciales (error {err}).")
        return False
    return True


# ---------------------------------------------------------------- DPAPI + JSON
def _blob(datos):
    buf = (ctypes.c_ubyte * len(datos)).from_buffer_copy(datos)
    return _DATA_BLOB(len(datos), ctypes.cast(buf, ctypes.POINTER(ctypes.c_ubyte))), buf


def _dpapi(datos, cifrar):
    entrada, _b1 = _blob(datos)
    entropia, _b2 = _blob(ENTROPIA)
    salida = _DATA_BLOB()
    if cifrar:
        ok = _crypt.CryptProtectData(ctypes.byref(entrada), "RuntimeVideos", ctypes.byref(entropia), None, None,
                                     _CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(salida))
    else:
        ok = _crypt.CryptUnprotectData(ctypes.byref(entrada), None, ctypes.byref(entropia), None, None,
                                       _CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(salida))
    if not ok:
        raise ErrorCredenciales(f"DPAPI falló (error {ctypes.get_last_error()}).")
    try:
        return ctypes.string_at(salida.pbData, salida.cbData)
    finally:
        _kernel.LocalFree(salida.pbData)


def _json_cargar():
    try:
        with open(ARCHIVO_JSON, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d.get("keys"), dict) else {"version": 1, "keys": {}}
    except FileNotFoundError:
        return {"version": 1, "keys": {}}
    except (OSError, ValueError):
        raise ErrorCredenciales(f"{ARCHIVO_JSON} está dañado; bórralo y vuelve a guardar las claves.")


def _json_guardar(d):
    os.makedirs(CARPETA_CONFIG, exist_ok=True)
    tmp = ARCHIVO_JSON + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, indent=2)
    os.replace(tmp, ARCHIVO_JSON)


def _json_escribir(nombre, valor):
    d = _json_cargar()
    d["keys"][nombre] = base64.b64encode(_dpapi(valor.encode("utf-8"), True)).decode("ascii")
    _json_guardar(d)


def _json_leer(nombre):
    enc = _json_cargar()["keys"].get(nombre)
    if not enc:
        return None
    try:
        return _dpapi(base64.b64decode(enc), False).decode("utf-8")
    except (ErrorCredenciales, ValueError):
        return None  # cifrada con otra cuenta u otro equipo: no utilizable aquí


def _json_borrar(nombre):
    d = _json_cargar()
    if nombre in d["keys"]:
        del d["keys"][nombre]
        _json_guardar(d)
        return True
    return False


# ---------------------------------------------------------------- Variable de entorno de usuario
def _var_usuario_leer(nombre):
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return winreg.QueryValueEx(k, nombre)[0] or None
    except OSError:
        return None


def _anunciar_cambio_entorno():
    resultado = ctypes.c_size_t()
    _user.SendMessageTimeoutW(0xFFFF, 0x001A, 0, "Environment", 0x0002, 3000, ctypes.byref(resultado))


def _var_usuario_escribir(nombre, valor):
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, nombre, 0, winreg.REG_SZ, valor)
    _anunciar_cambio_entorno()


def _var_usuario_borrar(nombre):
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_SET_VALUE) as k:
            winreg.DeleteValue(k, nombre)
    except FileNotFoundError:
        return False
    _anunciar_cambio_entorno()
    return True


# ---------------------------------------------------------------- API pública
def guardar(nombre, valor, en_json=True, en_variable=False):
    """Guarda en el Administrador de credenciales y, si se pide, en el JSON cifrado y la variable."""
    _validar_nombre(nombre)
    valor = (valor or "").strip()
    if not valor:
        raise ErrorCredenciales("La clave está vacía.")
    if not ES_WINDOWS:
        raise ErrorCredenciales("Guardar claves solo está disponible en Windows; usa una variable de entorno.")
    _cm_escribir(nombre, valor)
    if en_json:
        _json_escribir(nombre, valor)
    if en_variable:
        _var_usuario_escribir(nombre, valor)


def borrar(nombre):
    """Borra la clave de las tres fuentes. Devuelve la lista de fuentes de las que se quitó."""
    _validar_nombre(nombre)
    quitadas = []
    if ES_WINDOWS:
        if _cm_borrar(nombre):
            quitadas.append("CREDENCIALES")
        if _json_borrar(nombre):
            quitadas.append("JSON")
        if _var_usuario_borrar(nombre):
            quitadas.append("VARIABLE")
    return quitadas


def resolver(nombre):
    """Devuelve (valor, fuente) o (None, None). Orden: CREDENCIALES → JSON → VARIABLE."""
    _validar_nombre(nombre)
    if ES_WINDOWS:
        for fuente, leer in (("CREDENCIALES", _cm_leer), ("JSON", _json_leer)):
            try:
                v = leer(nombre)
            except ErrorCredenciales:
                v = None
            if v:
                return v, fuente
    v = os.environ.get(nombre)
    if v:
        return v, "VARIABLE"
    return None, None


def resolver_primera(nombres):
    """Prueba varios nombres (p. ej. GEMINI_API_KEY y GOOGLE_API_KEY) y devuelve (valor, fuente, nombre)."""
    for n in nombres:
        v, fuente = resolver(n)
        if v:
            return v, fuente, n
    return None, None, None


def estado(nombre):
    """Fuentes en las que está la clave, sin devolver su valor."""
    _validar_nombre(nombre)
    fuentes = []
    if ES_WINDOWS:
        try:
            if _cm_leer(nombre):
                fuentes.append("CREDENCIALES")
        except ErrorCredenciales:
            pass
        try:
            if _json_leer(nombre):
                fuentes.append("JSON")
        except ErrorCredenciales:
            pass
        if os.environ.get(nombre) or _var_usuario_leer(nombre):
            fuentes.append("VARIABLE")
    elif os.environ.get(nombre):
        fuentes.append("VARIABLE")
    return fuentes


def mascara(valor):
    """Versión segura para mostrar: solo los 4 últimos caracteres."""
    if not valor:
        return ""
    return "•" * 8 + valor[-4:] if len(valor) > 8 else "•" * len(valor)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) == 2 and sys.argv[1] == "estado":
        for n, para in CLAVES.items():
            f = estado(n)
            print(f"{n:24} {'/'.join(f) if f else 'NO CONFIGURADA':30} {para}")
    else:
        print(__doc__)
