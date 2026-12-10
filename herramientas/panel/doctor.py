#!/usr/bin/env python3
"""Diagnóstico del entorno de RuntimeVideos. Solo biblioteca estándar.

Comprueba las herramientas de catalogo.json, las ubicaciones locales, los proyectos y en qué fuentes
hay claves API (nunca sus valores). Lo usan el panel (panel.pyw) y los agentes:

  python -I herramientas/panel/doctor.py          → resumen legible
  python -I herramientas/panel/doctor.py --json   → JSON (para agentes y skills)

instalar(id) ejecuta el comando del catálogo; solo se llama tras el clic del usuario en el panel,
que es la autorización de AGENTS.md §4.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import credenciales  # noqa: E402

RAIZ = credenciales.RAIZ
CATALOGO = os.path.join(AQUI, "catalogo.json")
VENV_PY = os.path.join(RAIZ, ".venv", "Scripts", "python.exe")
SIN_VENTANA = 0x08000000 if os.name == "nt" else 0  # CREATE_NO_WINDOW: sin consolas emergentes
FASES = ["PHASE_00", "PHASE_00R", "PHASE_01", "PHASE_02", "PHASE_03", "PHASE_04", "PHASE_05", "PHASE_06"]


def cargar_catalogo():
    with open(CATALOGO, encoding="utf-8") as f:
        return json.load(f)


def _ejecutar(cmd, timeout=15):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=timeout, cwd=RAIZ, creationflags=SIN_VENTANA)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def _todas_en_path(exe):
    """Todas las copias de un ejecutable en el PATH, en orden (la primera es la que manda)."""
    vistas, rutas = set(), []
    exts = [""] + (os.environ.get("PATHEXT", ".EXE").lower().split(";") if os.name == "nt" else [])
    for d in os.environ.get("PATH", "").split(os.pathsep):
        for e in exts:
            p = os.path.join(d.strip('"'), exe + e)
            if os.path.isfile(p):
                k = os.path.normcase(os.path.realpath(p))
                if k not in vistas:
                    vistas.add(k)
                    rutas.append(p)
                break
    return rutas


def _paquetes_venv(nombres):
    """Versiones instaladas en .venv (una sola llamada). {paquete: versión o None}."""
    if not os.path.isfile(VENV_PY):
        return None
    code = ("import json,sys,importlib.metadata as m\nr={}\nfor n in sys.argv[1:]:\n"
            "    try: r[n]=m.version(n)\n    except Exception: r[n]=None\nprint(json.dumps(r))")
    try:
        rc, out = _ejecutar([VENV_PY, "-I", "-c", code, *nombres], timeout=30)
        return json.loads(out.strip().splitlines()[-1]) if rc == 0 else {}
    except (subprocess.SubprocessError, OSError, ValueError, IndexError):
        return {}


def detectar(h, paquetes):
    d = h["detectar"]
    r = {"id": h["id"], "nombre": h["nombre"], "nivel": h["nivel"], "para": h["para"],
         "estado": "FALTA", "version": None, "ruta": None, "nota": None,
         "instalable": h["instalar"]["tipo"] != "manual", "tamano_aprox": h.get("tamano_aprox"),
         "aviso_duplicados": d.get("aviso_duplicados")}
    t = d["tipo"]
    try:
        if t == "python_sistema":
            r.update(estado="OK" if sys.version_info >= (3, 10) else "ERROR",
                     version=sys.version.split()[0], ruta=sys.executable)
            if r["estado"] == "ERROR":
                r["nota"] = "Se necesita Python 3.10 o superior."
        elif t == "comando":
            rutas = _todas_en_path(d["cmd"][0])
            if rutas:
                rc, out = _ejecutar([rutas[0], *d["cmd"][1:]])
                m = re.search(d.get("version", "(.+)"), out)
                r.update(estado="OK" if rc == 0 else "ERROR", ruta=rutas[0], version=m.group(1) if m else None)
                if len(rutas) > 1:
                    r["otras_rutas"] = rutas[1:]
                if d.get("tambien") and not _todas_en_path(d["tambien"][0]):
                    r.update(estado="ERROR", nota=f"Falta {d['tambien'][0]} en el PATH.")
        elif t == "archivo":
            hallados = glob.glob(os.path.join(RAIZ, d["ruta"]))
            if hallados:
                r.update(estado="OK", ruta=os.path.relpath(hallados[0], RAIZ))
        elif t == "venv_paquetes":
            if paquetes is None:
                r["nota"] = "Requiere el entorno .venv."
            else:
                faltan = [p for p in d["paquetes"] if not paquetes.get(p)]
                if not faltan:
                    r.update(estado="OK", version=", ".join(f"{p} {paquetes[p]}" for p in d["paquetes"]))
                elif len(faltan) < len(d["paquetes"]):
                    r["nota"] = "Faltan: " + ", ".join(faltan)
        elif t == "ninguno":
            r.update(estado="NO_COMPROBABLE", nota=h["instalar"].get("texto"))
    except (subprocess.SubprocessError, OSError) as e:
        r.update(estado="ERROR", nota=str(e)[:200])
    if h["instalar"]["tipo"] == "manual" and r["estado"] != "OK":
        r["nota"] = r["nota"] or h["instalar"].get("texto")
    return r


def _tamano(ruta):
    """Bytes en disco, contando una sola vez los archivos enlazados (caché de Hugging Face)."""
    total, vistos = 0, set()
    for base, _dirs, archivos in os.walk(ruta):
        for a in archivos:
            try:
                st = os.stat(os.path.join(base, a))
            except OSError:
                continue
            clave = (st.st_dev, st.st_ino)
            if st.st_ino and clave in vistos:
                continue
            vistos.add(clave)
            total += st.st_size
    return total


def ubicaciones(cat, con_tamano=True):
    res = []
    for u in cat["ubicaciones"]:
        p = os.path.join(RAIZ, u["ruta"])
        existe = os.path.isdir(p)
        res.append({**u, "ruta_absoluta": p, "existe": existe,
                    "bytes": _tamano(p) if existe and con_tamano else None})
    return res


def proyectos():
    res = []
    for pj in sorted(glob.glob(os.path.join(RAIZ, "runtimeVideosProjects", "*", "project.json"))):
        carpeta = os.path.dirname(pj)
        item = {"carpeta": carpeta, "project_id": os.path.basename(carpeta)}
        try:
            with open(pj, encoding="utf-8") as f:
                d = json.load(f)
            fases = d.get("phases") if isinstance(d.get("phases"), dict) else {}
            item.update(
                project_id=d.get("project_id") or item["project_id"],
                nombre=d.get("project_name") or item["project_id"],
                estado=d.get("status") or "DESCONOCIDO",
                fase_actual=d.get("current_phase") or "DESCONOCIDO",
                fases={k: (fases.get(k) or {}).get("status", "—") if isinstance(fases.get(k), dict) else "—"
                       for k in FASES if k in fases} or {},
                actualizado=d.get("updated_at"),
            )
        except (OSError, ValueError) as e:
            item.update(nombre=item["project_id"], estado="ILEGIBLE", fase_actual="—", fases={},
                        actualizado=None, motivo=str(e)[:200])
        res.append(item)
    res.sort(key=lambda p: p.get("actualizado") or "", reverse=True)
    return res


def claves():
    return {n: {"para": para, "fuentes": credenciales.estado(n)} for n, para in credenciales.CLAVES.items()}


def revisar(con_tamano=True):
    cat = cargar_catalogo()
    nombres = sorted({p for h in cat["herramientas"] if h["detectar"]["tipo"] == "venv_paquetes"
                      for p in h["detectar"]["paquetes"]})
    paquetes = _paquetes_venv(nombres)
    with ThreadPoolExecutor(max_workers=6) as ex:  # yt-dlp tarda varios segundos en arrancar
        herramientas = list(ex.map(lambda h: detectar(h, paquetes), cat["herramientas"]))
    avisos = []
    for h in herramientas:
        if h.get("otras_rutas") and h.get("aviso_duplicados"):
            avisos.append(f"Hay {1 + len(h['otras_rutas'])} copias de {h['nombre']} en el PATH; se usa la "
                          f"versión {h['version'] or 'DESCONOCIDA'} (rutas en el detalle de la herramienta). "
                          f"{h['aviso_duplicados']}")
        if h["nivel"] == "OBLIGATORIA" and h["estado"] != "OK":
            avisos.append(f"Falta una herramienta obligatoria: {h['nombre']}.")
    if paquetes is not None and not any(paquetes.values()):
        avisos.append("El entorno .venv existe pero no tiene ninguno de los paquetes del catálogo.")
    return {"revisado": datetime.now().astimezone().isoformat(timespec="seconds"),
            "raiz": RAIZ, "herramientas": herramientas, "avisos": avisos,
            "ubicaciones": ubicaciones(cat, con_tamano), "proyectos": proyectos(), "claves": claves()}


def comando_instalacion(id_):
    """Comando (lista) que instalaría la herramienta, o None si es manual."""
    h = next((x for x in cargar_catalogo()["herramientas"] if x["id"] == id_), None)
    if not h:
        raise KeyError(id_)
    i = h["instalar"]
    if i["tipo"] == "winget":
        return ["winget", "install", "--id", i["id"], "-e", "--accept-source-agreements",
                "--accept-package-agreements"]
    if i["tipo"] == "crear_venv":
        return [sys.executable.replace("pythonw.exe", "python.exe"), "-m", "venv", ".venv"]
    if i["tipo"] == "pip":
        return [VENV_PY, "-m", "pip", "install", *i["args"]]
    if i["tipo"] == "venv_python":
        return [VENV_PY, *i["args"]]
    return None


def instalar(id_, al_escribir=print):
    """Ejecuta la instalación del catálogo mostrando la salida línea a línea. Devuelve el código."""
    cmd = comando_instalacion(id_)
    if not cmd:
        al_escribir("Esta herramienta se instala a mano; sigue la nota del panel.")
        return 1
    if cmd[0] == VENV_PY and not os.path.isfile(VENV_PY):
        al_escribir("Primero instala el entorno .venv.")
        return 1
    al_escribir("$ " + " ".join(cmd))
    p = subprocess.Popen(cmd, cwd=RAIZ, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace", creationflags=SIN_VENTANA)
    for linea in p.stdout:
        al_escribir(linea.rstrip())
    rc = p.wait()
    al_escribir(f"Terminado con código {rc}.")
    return rc


def _resumen(r):
    marca = {"OK": "OK   ", "FALTA": "FALTA", "ERROR": "ERROR", "NO_COMPROBABLE": "  ?  "}
    print(f"RuntimeVideos · diagnóstico · {r['revisado']}\n")
    for nivel in ("OBLIGATORIA", "RECOMENDADA", "OPCIONAL"):
        print(nivel)
        for h in (x for x in r["herramientas"] if x["nivel"] == nivel):
            extra = h["version"] or h["nota"] or ""
            print(f"  [{marca.get(h['estado'], h['estado'])}] {h['nombre']:30} {extra}")
    if r["avisos"]:
        print("\nAVISOS")
        for a in r["avisos"]:
            print("  - " + a)
    print("\nCLAVES API (solo fuentes, nunca valores)")
    for n, c in r["claves"].items():
        print(f"  {n:24} {'/'.join(c['fuentes']) or 'NO CONFIGURADA'}")
    print("\nPROYECTOS")
    for p in r["proyectos"]:
        print(f"  {p['project_id']:36} {p['fase_actual']:10} {p['estado']}")
    if not r["proyectos"]:
        print("  (ninguno)")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    res = revisar(con_tamano="--json" in sys.argv)
    if "--json" in sys.argv:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        _resumen(res)
