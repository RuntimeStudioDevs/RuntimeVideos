#!/usr/bin/env python3
"""Prepara una referencia (imagen o video) para el análisis con criterio común (skill analisis-visual).

Hace de forma determinista todo lo que no necesita mirar la imagen:
  1. copia el original a originales/ (el archivo de entrada nunca se modifica) y calcula su SHA-256;
  2. mide con medir_referencia.py (luz, contraste, color, nitidez, paleta);
  3. en video: detecta cortes de plano, saca 1 fotograma por plano, arma hojas de contactos,
     extrae el audio, mide la sonoridad (EBU R128) y transcribe voz y letras con Whisper local;
  4. escribe preparacion/VREF_###.json y pre-rellena fichas/VREF_###.json con los campos [MED].

Requiere FFmpeg/FFprobe en el PATH y la biblioteca estándar. La transcripción usa el .venv del
proyecto (faster-whisper) si está instalado; si no, la ficha marca voz y letras como no disponibles.

Uso:
  python -I preparar_referencia.py <archivo> --vref VREF_001 --dest <carpeta 00_referencia>
         [--umbral-escena 0.30] [--detalle 2,5] [--sin-transcripcion] [--idioma es]
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True  # no dejar __pycache__ en la skill
sys.path.insert(0, HERE)
import ficha_lib as fl  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
VENV_PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe") if os.name == "nt" else os.path.join(ROOT, ".venv", "bin", "python")
WHISPER_MODELS = os.path.join(ROOT, "herramientas", "modelos", "whisper")
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v", ".gif"}
THUMB = 480          # lado mayor de los fotogramas de la hoja de contactos
SHEET_MAX = 24       # fotogramas por hoja de contactos


def run(cmd, check=True):
    p = subprocess.run(cmd, capture_output=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd[:3])}…: {p.stderr.decode('utf-8', 'replace')[-600:]}")
    return p


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(path, base):
    return os.path.relpath(path, base).replace("\\", "/")


def copy_original(src, dest, vref, digest):
    odir = os.path.join(dest, "originales")
    os.makedirs(odir, exist_ok=True)
    target = os.path.join(odir, os.path.basename(src))
    if os.path.abspath(target) == os.path.abspath(src):
        return target
    if os.path.exists(target):
        if sha256(target) == digest:
            return target
        target = os.path.join(odir, f"{vref}_{os.path.basename(src)}")
    shutil.copy2(src, target)
    if sha256(target) != digest:
        raise RuntimeError("La copia no coincide con el original (SHA-256)")
    return target


def measure(path, out):
    p = run([sys.executable, "-I", os.path.join(HERE, "medir_referencia.py"), path, "--out", out])
    return json.loads(p.stdout.decode("utf-8"))


def detect_cuts(video, threshold):
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-an",
             "-vf", f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"])
    err = p.stderr.decode("utf-8", "replace")
    return sorted({round(float(m), 3) for m in re.findall(r"Parsed_showinfo.*?pts_time:([0-9.]+)", err)})


def shots_from_cuts(cuts, duration):
    bounds = [0.0] + [c for c in cuts if 0.05 < c < duration - 0.05] + [duration]
    shots = []
    for i in range(len(bounds) - 1):
        a, b = bounds[i], bounds[i + 1]
        shots.append({"shot": i + 1, "start": round(a, 3), "end": round(b, 3), "duration": round(b - a, 3)})
    return shots


def grab(video, t, out, full=False):
    vf = [] if full else [f"scale=w={THUMB}:h={THUMB}:force_original_aspect_ratio=decrease:force_divisible_by=2"]
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1"]
    if vf:
        cmd += ["-vf", ",".join(vf), "-q:v", "3"]
    run(cmd + [out])


def contact_sheets(frames_dir, n, vertical):
    cols = 6 if vertical else 4
    sheets = []
    for k, start in enumerate(range(1, n + 1, SHEET_MAX), 1):
        count = min(SHEET_MAX, n - start + 1)
        c = min(cols, count)
        r = math.ceil(count / c)
        out = os.path.join(frames_dir, f"hoja_{k:02d}.jpg")
        run(["ffmpeg", "-v", "error", "-y", "-start_number", str(start), "-i", os.path.join(frames_dir, "kf_%03d.jpg"),
             "-frames:v", str(count), "-vf", f"tile={c}x{r}:padding=4:color=white", "-q:v", "3", out])
        if not os.path.exists(out):
            raise RuntimeError(f"No se generó la hoja de contactos {out}")
        sheets.append({"path": out, "first_keyframe": start, "last_keyframe": start + count - 1, "grid": f"{c}x{r}"})
    return sheets


def loudness(video):
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vn", "-af", "ebur128", "-f", "null", "-"])
    vals = re.findall(r"I:\s+(-?[0-9.]+) LUFS", p.stderr.decode("utf-8", "replace"))
    return float(vals[-1]) if vals else None


def transcribe(wav, language):
    if not os.path.exists(VENV_PY):
        return {"status": "NOT_AVAILABLE", "language": None, "model": None, "segments": [],
                "note": "No existe el entorno .venv del proyecto (ver herramientas/requirements.txt)."}
    cmd = [VENV_PY, os.path.join(HERE, "transcribir_audio.py"), wav, "--models", WHISPER_MODELS]
    if language:
        cmd += ["--language", language]
    p = run(cmd, check=False)
    if p.returncode != 0:
        return {"status": "NOT_AVAILABLE", "language": None, "model": None, "segments": [],
                "note": "Falló la transcripción: " + p.stderr.decode("utf-8", "replace")[-300:]}
    return json.loads(p.stdout.decode("utf-8"))


def video_aggregate(dest, shots, sheets, n_colors=8):
    """Mediciones representativas de todo el video: mediana por plano (1 fotograma clave por plano)
    y paleta de la hoja de contactos. medir_referencia.py, en video, solo usa el fotograma central."""
    import statistics
    import medir_referencia as mr
    per = []
    for s in shots:
        buf = mr.frames_rgb(os.path.join(dest, s["keyframe"]), False, 1, 1, mr.SIZE)[0]
        st = mr.stats_frame(buf)
        g, gw, gh = mr.gray(os.path.join(dest, s["keyframe"]), False, 1, 1)
        st["_sharp"] = mr.sharpness(g, gw, gh)
        per.append(st)

    def med(fn):
        vals = [fn(p) for p in per]
        vals = [v for v in vals if v is not None]
        return round(statistics.median(vals), 4) if vals else None

    cols = mr.palette_colors(sheets[0]["path"], n_colors)
    allpx = [px for p in per for px in p["_px"]]
    splits = [p["temperature"]["split_toning"] for p in per]
    return {
        "luma_p50": med(lambda p: p["luma"]["p50"]),
        "contrast_range_p5_p95": med(lambda p: p["contrast"]["range_p5_p95"]),
        "saturation_mean": med(lambda p: p["saturation"]["mean"]),
        "temp_r_minus_b_mids": med(lambda p: p["temperature"]["mids"]["r_minus_b"]),
        "split_toning": sum(splits) * 2 > len(splits),
        "sharpness_edge_energy": med(lambda p: p["_sharp"]),
        "vignette_drop": med(lambda p: (p["vignette"] or {}).get("corner_vs_center_drop")),
        "palette": mr.palette_share(allpx, cols),
    }


def orientation(media):
    return {"vertical": "VERTICAL", "horizontal": "HORIZONTAL"}.get(media["orientation"], "SQUARE")


def prefill_sheet(vref, is_video, media, meas, agg, shots, lufs, speech, prep_rel, thresholds):
    schema = fl.load_schema()
    dur = media.get("duration_seconds")
    shot_count = len(shots) if is_video else None
    avg = round(dur / shot_count, 3) if is_video and dur and shot_count else None
    vign = meas.get("vignette") or {}
    if agg is None:  # imagen: medición directa
        agg = {
            "luma_p50": meas["luma"]["p50"],
            "contrast_range_p5_p95": meas["contrast"]["range_p5_p95"],
            "saturation_mean": meas["saturation"]["mean"],
            "temp_r_minus_b_mids": meas["temperature"]["mids"]["r_minus_b"],
            "split_toning": meas["temperature"].get("split_toning"),
            "sharpness_edge_energy": meas.get("sharpness_edge_energy"),
            "vignette_drop": vign.get("corner_vs_center_drop"),
            "palette": meas.get("palette") or [],
        }
    sheet = {
        "schema_version": "1.0",
        "document_type": "reference_sheet",
        "vref_id": vref,
        "media_type": "VIDEO" if is_video else "IMAGE",
        "engine": "SCRIPT",
        "engine_model": None,
        "criteria_version": thresholds["criteria_version"],
        "created_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "prep_path": prep_rel,
        "technical": {
            "width": media["width"], "height": media["height"], "aspect_ratio": media["aspect_ratio"],
            "orientation": orientation(media), "fps": media.get("fps") if is_video else None,
            "duration_s": dur if is_video else None, "has_audio": bool(media.get("has_audio")) and is_video,
        },
        "measured": {
            **{k: v for k, v in agg.items() if k != "palette"},
            "shot_count": shot_count,
            "avg_shot_s": avg,
            "cuts_per_min": round(60 * (shot_count - 1) / dur, 2) if is_video and dur and shot_count else None,
            "lufs_integrated": lufs,
        },
    }
    for sname, sec in fl.sections(schema):
        sheet[sname] = {f: fl.empty_field(spec, is_video) for f, spec in sec["properties"].items()}
    if is_video and media.get("has_audio") is False:
        for f in sheet["audio"]:
            sheet["audio"][f] = {"value": "NO_APLICA", "evidence": "MED", "note": "El video no tiene pista de audio."}
    pal = agg["palette"]
    if pal:
        sheet["color"]["palette"] = {
            "value": [{"hex": c["hex"], "role": "DOMINANT" if i == 0 else ("SECONDARY" if i < 3 else "ACCENT"),
                       "share_pct": c["share_pct"]} for i, c in enumerate(pal[:6])],
            "evidence": "MED",
            "note": ("Cuantización sobre la hoja de contactos (todos los planos)" if is_video else "Cuantización de medir_referencia.py")
                    + "; roles por proporción. Revisar acentos pequeños.",
        }
    fl.apply_auto(sheet, thresholds)
    if is_video and media.get("has_audio") is False:
        sheet["audio"]["loudness"] = {"value": "NO_APLICA", "evidence": "MED", "note": "Sin pista de audio."}
    sheet["speech"] = speech
    sheet["confidence"] = {"overall": "LOW", "limitations": ["Ficha pre-rellenada por el script: faltan los campos observados por el motor."]}
    sheet = {k: sheet[k] for k in schema["properties"] if k in sheet}
    errors = fl.validate(sheet, schema)
    if errors:
        raise RuntimeError("La ficha pre-rellenada no cumple el esquema:\n" + "\n".join(errors[:20]))
    return sheet


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--vref", required=True)
    ap.add_argument("--dest", required=True, help="Carpeta de trabajo (p. ej. runtimeVideosProjects/rtvp_x/00_referencia)")
    ap.add_argument("--umbral-escena", type=float)
    ap.add_argument("--detalle", default="", help="Planos (1, 2…) de los que extraer un fotograma a resolución completa")
    ap.add_argument("--sin-transcripcion", action="store_true")
    ap.add_argument("--idioma")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not re.fullmatch(r"VREF_[0-9]{3}", a.vref):
        sys.exit("--vref debe tener la forma VREF_###")
    if not os.path.isfile(a.path):
        sys.exit(f"No existe: {a.path}")
    thresholds = fl.load_thresholds()
    dest = os.path.abspath(a.dest)
    digest = sha256(a.path)
    copy = copy_original(a.path, dest, a.vref, digest)
    meas_path = os.path.join(dest, "mediciones", f"{a.vref}.json")
    meas = measure(copy, meas_path)
    media = meas["media"]
    is_video = meas["type"] == "VIDEO"
    frames_dir = os.path.join(dest, "fotogramas", a.vref)
    os.makedirs(frames_dir, exist_ok=True)

    shots, sheets, details, lufs, wav = [], [], [], None, None
    speech = {"status": "NO_APLICA", "language": None, "model": None, "segments": [], "note": "Imagen fija."}
    if is_video:
        threshold = a.umbral_escena if a.umbral_escena is not None else thresholds["scene_threshold"]
        dur = media["duration_seconds"]
        shots = shots_from_cuts(detect_cuts(copy, threshold), dur)
        for s in shots:
            t = s["start"] + s["duration"] / 2
            kf = os.path.join(frames_dir, f"kf_{s['shot']:03d}.jpg")
            grab(copy, t, kf)
            s["keyframe"] = rel(kf, dest)
            s["keyframe_t"] = round(t, 3)
        sheets = contact_sheets(frames_dir, len(shots), media["orientation"] == "vertical")
        for n in [int(x) for x in a.detalle.split(",") if x.strip()]:
            if 1 <= n <= len(shots):
                out = os.path.join(frames_dir, f"detalle_{n:03d}.png")
                grab(copy, shots[n - 1]["keyframe_t"], out, full=True)
                details.append(rel(out, dest))
        if media.get("has_audio"):
            adir = os.path.join(dest, "audio")
            os.makedirs(adir, exist_ok=True)
            wav = os.path.join(adir, f"{a.vref}.wav")
            run(["ffmpeg", "-v", "error", "-y", "-i", copy, "-vn", "-ac", "1", "-ar", "16000", wav])
            lufs = loudness(copy)
            speech = ({"status": "NOT_AVAILABLE", "language": None, "model": None, "segments": [],
                       "note": "Transcripción omitida (--sin-transcripcion)."}
                      if a.sin_transcripcion else transcribe(wav, a.idioma))
        else:
            speech = {"status": "NO_APLICA", "language": None, "model": None, "segments": [], "note": "El video no tiene pista de audio."}
        engine_images = [rel(s["path"], dest) for s in sheets]
    else:
        prev = os.path.join(frames_dir, "imagen_analisis.jpg")
        run(["ffmpeg", "-v", "error", "-y", "-i", copy, "-frames:v", "1",
             "-vf", "scale=w=1536:h=1536:force_original_aspect_ratio=decrease:force_divisible_by=2", "-q:v", "2", prev])
        engine_images = [rel(prev, dest)]

    prep_path = os.path.join(dest, "preparacion", f"{a.vref}.json")
    prep_rel = rel(prep_path, dest)
    agg = video_aggregate(dest, shots, sheets) if is_video else None
    sheet = prefill_sheet(a.vref, is_video, media, meas, agg, shots, lufs, speech, prep_rel, thresholds)
    prep = {
        "document_type": "reference_preparation",
        "vref_id": a.vref,
        "type": meas["type"],
        "source_path": os.path.abspath(a.path),
        "copy_path": rel(copy, dest),
        "sha256": digest,
        "created_at": sheet["created_at"],
        "criteria_version": thresholds["criteria_version"],
        "measurements_path": rel(meas_path, dest),
        "measured_aggregation": "mediana de los fotogramas clave (1 por plano); paleta de la hoja de contactos" if is_video
                                else "medición directa de la imagen",
        "scene_threshold": (a.umbral_escena if a.umbral_escena is not None else thresholds["scene_threshold"]) if is_video else None,
        "shots": shots,
        "contact_sheets": [{**s, "path": rel(s["path"], dest)} for s in sheets],
        "detail_frames": details,
        "audio_path": rel(wav, dest) if wav else None,
        "lufs_integrated": lufs,
        "speech_status": speech["status"],
        "engine_images": engine_images,
        "sheet_path": f"fichas/{a.vref}.json",
        "tools": {"ffmpeg": run(["ffmpeg", "-version"]).stdout.decode("utf-8", "replace").splitlines()[0]},
    }
    fl.write_json(prep_path, prep)
    fl.write_json(os.path.join(dest, "fichas", f"{a.vref}.json"), sheet)
    auto = {f"{s}.{f}": sheet[s][f]["value"] for s, f in (k.split(".") for k in thresholds["rules"])}
    print(json.dumps({"vref_id": a.vref, "type": meas["type"], "shots": len(shots),
                      "contact_sheets": prep["contact_sheets"] and [s["path"] for s in prep["contact_sheets"]],
                      "engine_images": engine_images, "speech": speech["status"], "lufs": lufs,
                      "auto_fields": auto, "preparation": prep_rel, "sheet": prep["sheet_path"]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
