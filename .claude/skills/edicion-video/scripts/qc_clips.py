#!/usr/bin/env python3
"""Control de calidad automático de clips (skill edicion-video). Solo biblioteca estándar + FFmpeg.

Mide cada clip en UNA pasada de FFmpeg (freezedetect, blackdetect, scdet, signalstats,
blurdetect) y propone hallazgos con los umbrales de esquemas/criterio-qc-clips.json. Nunca
modifica los clips: solo lee FinalClips/ y escribe el informe.

  python -I qc_clips.py --proyecto runtimeVideosProjects/rtvp_<slug> [--aspecto 9:16] [--con-audio] [--estatico CLIP_004 ...]
  python -I qc_clips.py <clip.mp4> [...] --salida informe.json [--duracion 10]

Sin --duracion, la duración esperada de cada clip sale de 05_videos/plan_clips.json (si existe).
Salida por defecto: <proyecto>/06_edicion/qc/qc_clips.json (esquema: esquemas/qc-clips.schema.json).

Diseño inspirado en shot-qc de mojomast/open-higgsfield-skills (MIT, Copyright (c) 2026 Kyle
Durepos); código propio y umbrales recalibrados (ver criterio-qc-clips.json).
"""
import argparse
import glob
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from datetime import datetime

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
CRITERIO = os.path.join(HERE, "..", "esquemas", "criterio-qc-clips.json")
PATRON = re.compile(r"^fc_(\d{3})\.(mp4|mov|mkv|webm)$", re.I)
SIN_VENTANA = 0x08000000 if os.name == "nt" else 0


def ahora():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def ejecutar(cmd, cwd=None):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          cwd=cwd, creationflags=SIN_VENTANA)


def sondear(ruta):
    r = ejecutar(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", ruta])
    if r.returncode != 0:
        return None
    d = json.loads(r.stdout or "{}")
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v:
        return None
    num, _, den = (v.get("avg_frame_rate") or "0/1").partition("/")
    fps = float(num) / float(den) if float(den or 0) else None
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    w, h = int(v["width"]), int(v["height"])
    if abs(rot) in (90, 270):
        w, h = h, w
    return {"duration_seconds": round(float(d.get("format", {}).get("duration", 0) or 0), 3),
            "width": w, "height": h, "fps": round(fps, 3) if fps else None, "has_audio": a is not None}


def medir(ruta):
    """Una pasada de FFmpeg. Devuelve medidas por fotograma y eventos de congelado/negro."""
    tmp = tempfile.mkdtemp(prefix="qc_clips_")
    try:
        # El archivo de metadatos va relativo a cwd: una ruta con «C:» rompe la sintaxis del filtro.
        vf = ("freezedetect=n=0.003:d=0.5,blackdetect=d=0.1:pix_th=0.10,scdet=t=100,"
              "signalstats,blurdetect,metadata=mode=print:file=m.txt")
        r = ejecutar(["ffmpeg", "-hide_banner", "-nostats", "-v", "info", "-i", os.path.abspath(ruta),
                      "-an", "-vf", vf, "-f", "null", "-"], cwd=tmp)
        texto = open(os.path.join(tmp, "m.txt"), encoding="utf-8", errors="replace").read() \
            if os.path.isfile(os.path.join(tmp, "m.txt")) else ""
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    fotogramas = []
    for bloque in texto.split("frame:")[1:]:
        def g(clave):
            m = re.search(re.escape(clave) + r"=(-?[\d.]+)", bloque)
            return float(m.group(1)) if m else None
        t = re.search(r"pts_time:([\d.]+)", bloque)
        fotogramas.append({"t": float(t.group(1)) if t else None, "scd": g("lavfi.scd.score"),
                           "yavg": g("lavfi.signalstats.YAVG"), "ymin": g("lavfi.signalstats.YMIN"),
                           "ymax": g("lavfi.signalstats.YMAX"), "blur": g("lavfi.blur")})
    err = r.stderr
    congelados = [{"start": float(s), "duration": float(d)} for s, d in zip(
        re.findall(r"freeze_start: ([\d.]+)", err), re.findall(r"freeze_duration: ([\d.]+)", err))]
    inicio_sin_fin = re.findall(r"freeze_start: ([\d.]+)", err)[len(congelados):]
    for s in inicio_sin_fin:  # congelado hasta el final del clip: FFmpeg no imprime duración
        congelados.append({"start": float(s), "duration": None})
    negros = [{"start": float(s), "duration": float(d)} for s, d in
              re.findall(r"black_start:([\d.]+) black_end:[\d.]+ black_duration:([\d.]+)", err)]
    errores = [l for l in err.splitlines() if re.search(r"\berror\b|corrupt|invalid", l, re.I)]
    return {"ok": r.returncode == 0 and bool(fotogramas), "frames": fotogramas, "freezes": congelados,
            "blacks": negros, "decode_errors": errores[:5]}


def p(valores, q):
    v = sorted(valores)
    return v[min(len(v) - 1, int(q * len(v)))] if v else None


def evaluar(ruta, crit, esperado, opciones):
    R = crit["rules"]
    info = sondear(ruta)
    item = {"file_path": ruta, "clip_id": None, "expected_duration_seconds": esperado.get("duration"),
            "plan_event_count": esperado.get("events"), "measured": None, "findings": [],
            "technical_issues": [], "proposed_status": "UNUSABLE"}
    m = PATRON.match(os.path.basename(ruta))
    if m:
        item["clip_id"] = f"CLIP_{m.group(1)}"
    hallazgos = item["findings"]

    def hallar(tipo, sev, desc, evidencia, rango=None):
        hallazgos.append({"type": tipo, "severity": sev, "description": desc, "evidence": evidencia,
                          "time_range": rango})

    if not info:
        hallar("DECODE", "CRITICAL", "FFprobe no puede leer el video.", "ffprobe devolvió error")
        item["technical_issues"].append("No se puede leer con FFprobe")
        return item
    med = medir(ruta)
    fr = med["frames"]
    if not med["ok"]:
        hallar("DECODE", "CRITICAL", "El clip no se decodifica completo.", "; ".join(med["decode_errors"]) or "ffmpeg falló")
        item["technical_issues"].append("Error de decodificación")
        item["measured"] = {**info, "frames": len(fr)}
        return item

    umbral_corte = R["internal_cut"]["threshold"]
    cortes = [{"time_seconds": round(f["t"], 3), "score": round(f["scd"], 2)}
              for f in fr if f["scd"] is not None and f["t"] is not None and f["scd"] > umbral_corte]
    idx_corte = {i for i, f in enumerate(fr) if f["scd"] is not None and f["scd"] > umbral_corte}
    saltos = [abs(fr[i]["yavg"] - fr[i - 1]["yavg"]) for i in range(1, len(fr))
              if i not in idx_corte and fr[i]["yavg"] is not None and fr[i - 1]["yavg"] is not None]
    blur = [f["blur"] for f in fr if f["blur"] is not None]
    ymax = [f["ymax"] for f in fr if f["ymax"] is not None]
    ymin = [f["ymin"] for f in fr if f["ymin"] is not None]
    dur = info["duration_seconds"]
    limites = [0.0] + [c["time_seconds"] for c in cortes] + [dur]
    medidas = {
        **info, "frames": len(fr),
        "freezes": med["freezes"], "blacks": med["blacks"], "internal_cuts": cortes,
        "scenes": [{"in_seconds": round(a, 3), "out_seconds": round(b, 3)} for a, b in zip(limites, limites[1:]) if b > a],
        "flicker_p95": round(p(saltos, 0.95), 3) if saltos else None,
        "blur_median": round(statistics.median(blur), 3) if blur else None,
        "clipped_high_percent": round(100 * sum(v >= 250 for v in ymax) / len(ymax), 2) if ymax else None,
        "clipped_low_percent": round(100 * sum(v <= 5 for v in ymin) / len(ymin), 2) if ymin else None,
    }
    item["measured"] = medidas

    # Duración y aspecto
    if esperado.get("duration"):
        desv = abs(dur - esperado["duration"]) / esperado["duration"]
        if desv > R["duration"]["tolerance_ratio"]:
            hallar("DURATION", R["duration"]["severity"], f"Dura {dur:.2f} s; el plan espera {esperado['duration']} s.",
                   f"ffprobe duration={dur} (tolerancia ±{R['duration']['tolerance_ratio']:.0%})")
    if opciones.get("aspect"):
        aw, ah = opciones["aspect"]
        real, objetivo = info["width"] / info["height"], aw / ah
        if abs(real - objetivo) / objetivo > R["aspect"]["tolerance_ratio"]:
            hallar("ASPECT", R["aspect"]["severity"], f"Es {info['width']}x{info['height']}; se esperaba {aw}:{ah}.",
                   f"ancho/alto={real:.3f}, objetivo={objetivo:.3f}")
    if opciones.get("with_audio") and not info["has_audio"]:
        hallar("AUDIO", R["audio"]["severity"], "El clip no tiene pista de audio y el plan la espera.", "ffprobe: sin stream de audio")

    # Congelados y negros
    if not (item["clip_id"] and item["clip_id"] in opciones.get("static", ())):
        for c in med["freezes"]:
            fin = c["start"] + c["duration"] if c["duration"] is not None else dur
            # Un tramo negro también es imagen fija: si el congelado cae dentro de él, se informa solo como negro.
            if any(b["start"] - 0.1 <= c["start"] and fin <= b["start"] + b["duration"] + 0.6 for b in med["blacks"]):
                continue
            hallar("FREEZE", R["freeze"]["severity"], f"Imagen congelada desde {c['start']:.2f} s.",
                   f"freezedetect (n=0.003, d=0.5): {c}", {"in_seconds": round(c["start"], 3), "out_seconds": round(fin, 3)})
    for c in med["blacks"]:
        hallar("BLACK", R["black"]["severity"], f"Fotogramas negros desde {c['start']:.2f} s.",
               f"blackdetect: {c}", {"in_seconds": round(c["start"], 3), "out_seconds": round(c["start"] + c["duration"], 3)})

    # Cortes internos (información para la edición, no defecto en sí)
    if cortes:
        eventos = esperado.get("events")
        ctx = (f" El plan asigna {eventos} eventos a este clip: los cortes pueden ser intencionales."
               if eventos and eventos > 1 else " El plan no prevé varios eventos: revisa si el generador partió el plano.")
        hallar("INTERNAL_CUT", R["internal_cut"]["severity"],
               f"{len(cortes)} corte(s) interno(s) en " + ", ".join(f"{c['time_seconds']:.2f} s" for c in cortes) + "." + ctx,
               "scdet score: " + ", ".join(str(c["score"]) for c in cortes) + f" (umbral {umbral_corte})")

    # Parpadeo, nitidez, recorte
    if medidas["flicker_p95"] is not None and medidas["flicker_p95"] > R["flicker"]["threshold"]:
        hallar("FLICKER", R["flicker"]["severity"], "Parpadeo de luminancia entre fotogramas.",
               f"p95 del salto de YAVG={medidas['flicker_p95']} (umbral {R['flicker']['threshold']})")
    if medidas["blur_median"] is not None and medidas["blur_median"] > R["soft"]["threshold"]:
        hallar("SOFT", R["soft"]["severity"], "Imagen blanda o desenfocada (revisar a ojo: puede ser intencional).",
               f"mediana blurdetect={medidas['blur_median']} (umbral {R['soft']['threshold']})")
    for clave, nombre in (("clipped_high_percent", "altas luces quemadas"), ("clipped_low_percent", "sombras aplastadas")):
        if medidas[clave] is not None and medidas[clave] >= R["clipping"]["threshold_percent"]:
            hallar("CLIPPING", R["clipping"]["severity"], f"{nombre.capitalize()} en {medidas[clave]} % de los fotogramas.",
                   f"{clave}={medidas[clave]} (umbral {R['clipping']['threshold_percent']} %)")

    item["technical_issues"] = [f"[QC {crit['criteria_version']}] {h['severity']} {h['type']}: {h['description']}"
                                for h in hallazgos if h["type"] != "INTERNAL_CUT"]
    sev = {h["severity"] for h in hallazgos}
    item["proposed_status"] = "UNUSABLE" if "CRITICAL" in sev else "ISSUES" if "MAJOR" in sev else "VALID"
    return item


def plan_esperado(proyecto):
    ruta = os.path.join(proyecto, "05_videos", "plan_clips.json")
    try:
        with open(ruta, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return {}
    return {c["clip_id"]: {"duration": c.get("duration_seconds"), "events": len(c.get("event_ids") or []) or None}
            for c in d.get("clips", []) if c.get("clip_id")}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Control de calidad automático de clips (solo FFmpeg).")
    ap.add_argument("clips", nargs="*", help="Clips sueltos (si no se usa --proyecto)")
    ap.add_argument("--proyecto", help="Carpeta runtimeVideosProjects/rtvp_<slug>: analiza FinalClips/fc_###.*")
    ap.add_argument("--salida", help="Informe JSON (por defecto <proyecto>/06_edicion/qc/qc_clips.json)")
    ap.add_argument("--duracion", type=float, help="Duración esperada en segundos para todos los clips")
    ap.add_argument("--aspecto", help="Proporción esperada, p. ej. 9:16 o 16:9")
    ap.add_argument("--con-audio", action="store_true", help="Marca los clips sin pista de audio")
    ap.add_argument("--estatico", nargs="*", default=[], help="CLIP_### que son planos fijos a propósito (no se marcan congelados)")
    a = ap.parse_args()

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        sys.exit("Faltan ffmpeg o ffprobe en el PATH (comprueba con herramientas/panel/doctor.py).")
    with open(CRITERIO, encoding="utf-8") as f:
        crit = json.load(f)

    plan, rutas, ignorados = {}, list(a.clips), []
    if a.proyecto:
        plan = plan_esperado(a.proyecto)
        carpeta = os.path.join(a.proyecto, "FinalClips")
        for r in sorted(glob.glob(os.path.join(carpeta, "*"))):
            if os.path.isfile(r):
                (rutas if PATRON.match(os.path.basename(r)) else ignorados).append(r)
    if not rutas:
        sys.exit("No hay clips que revisar (FinalClips/fc_###.mp4|mov|mkv|webm o rutas sueltas).")
    salida = a.salida or (os.path.join(a.proyecto, "06_edicion", "qc", "qc_clips.json") if a.proyecto else None)
    if not salida:
        sys.exit("Indica --salida cuando analizas clips sueltos.")
    fin_clips = os.path.abspath(os.path.join(a.proyecto, "FinalClips")) if a.proyecto else None
    if fin_clips and os.path.abspath(salida).startswith(fin_clips + os.sep):
        sys.exit("El informe no puede escribirse dentro de FinalClips/ (los originales no se tocan).")

    aspecto = None
    if a.aspecto:
        w, _, h = a.aspecto.partition(":")
        aspecto = (float(w), float(h))
    opciones = {"aspect": aspecto, "with_audio": a.con_audio, "static": set(a.estatico)}
    version_ff = ejecutar(["ffmpeg", "-version"]).stdout.splitlines()[0]

    clips = []
    for r in rutas:
        m = PATRON.match(os.path.basename(r))
        esp = dict(plan.get(f"CLIP_{m.group(1)}", {})) if m else {}
        if a.duracion:
            esp["duration"] = a.duracion
        item = evaluar(r, crit, esp, opciones)
        if a.proyecto:
            item["file_path"] = os.path.relpath(r, a.proyecto).replace(os.sep, "/")
        clips.append(item)
        resumen = ", ".join(f"{h['severity']} {h['type']}" for h in item["findings"]) or "sin hallazgos"
        print(f"{os.path.basename(r):14} {item['proposed_status']:8} {resumen}")

    informe = {
        "schema_version": "1.0.0", "document_type": "clip_qc",
        "project_id": os.path.basename(os.path.normpath(a.proyecto)) if a.proyecto else None,
        "criteria_version": crit["criteria_version"], "criteria_approved": not crit["approved"].startswith("BORRADOR"),
        "generated_at": ahora(), "ffmpeg_version": version_ff,
        "ignored_files": [os.path.basename(x) for x in ignorados], "clips": clips,
    }
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    with open(salida, "w", encoding="utf-8", newline="\n") as f:
        json.dump(informe, f, ensure_ascii=False, indent=2)
        f.write("\n")
    if ignorados:
        print("Ignorados (no cumplen fc_###):", ", ".join(informe["ignored_files"]))
    print(f"Informe: {salida}")


if __name__ == "__main__":
    main()
