#!/usr/bin/env python3
"""Mediciones objetivas de una imagen o video de referencia (skill analisis-visual).

Requiere solo FFmpeg/FFprobe en el PATH y la biblioteca estándar de Python.
No modifica el archivo de entrada.

Uso:
  python -I medir_referencia.py <archivo> [--out salida.json] [--colors 8] [--every 1.0] [--max-frames 60]
"""
import argparse
import colorsys
import json
import math
import os
import subprocess
import sys

SIZE = 96          # lado de la imagen reducida para estadísticas
SHARP_W = 256      # ancho para la estimación de nitidez
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v", ".gif"}


def run(cmd):
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "replace")[-800:])
    return p.stdout


def probe(path):
    out = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path])
    data = json.loads(out)
    v = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if v is None:
        raise RuntimeError("No se encontró una pista de imagen/video")
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(float(sd["rotation"]))
    if abs(rot) in (90, 270):
        w, h = h, w
    g = math.gcd(w, h) or 1
    fps = None
    if v.get("avg_frame_rate") and v["avg_frame_rate"] != "0/0":
        n, d = v["avg_frame_rate"].split("/")
        fps = round(float(n) / float(d), 3) if float(d) else None
    dur = v.get("duration") or data.get("format", {}).get("duration")
    return {
        "width": w,
        "height": h,
        "aspect_ratio": f"{w // g}:{h // g}",
        "aspect_decimal": round(w / h, 4) if h else None,
        "orientation": "vertical" if h > w else ("horizontal" if w > h else "cuadrada"),
        "codec": v.get("codec_name"),
        "pix_fmt": v.get("pix_fmt"),
        "color_space": v.get("color_space"),
        "color_primaries": v.get("color_primaries"),
        "color_transfer": v.get("color_transfer"),
        "fps": fps,
        "duration_seconds": round(float(dur), 3) if dur else None,
        "has_audio": a is not None,
        "tags": data.get("format", {}).get("tags", {}),
    }


def frames_rgb(path, is_video, every, max_frames, width, height=None):
    vf = []
    if is_video:
        vf.append(f"fps=1/{every}")
    vf.append(f"scale={width}:{height if height else width}:flags=area")
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf", ",".join(vf)]
    cmd += ["-frames:v", str(max_frames if is_video else 1), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = run(cmd)
    fsz = width * (height if height else width) * 3
    return [raw[i:i + fsz] for i in range(0, len(raw) - fsz + 1, fsz)]


def gray(path, is_video, every, max_frames):
    vf = ([f"fps=1/{every}"] if is_video else []) + [f"scale={SHARP_W}:-2:flags=area", "format=gray"]
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf", ",".join(vf),
           "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    raw = run(cmd)
    h = len(raw) // SHARP_W
    return raw, SHARP_W, h


def palette_colors(path, n):
    vf = f"scale=256:-2:flags=area,palettegen=max_colors={n}:reserve_transparent=0:stats_mode=full"
    raw = run(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-frames:v", "1",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    cols = []
    for i in range(0, len(raw), 3):
        c = tuple(raw[i:i + 3])
        if c not in cols:
            cols.append(c)
    return cols


def luma(r, g, b):
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0


def pct(sorted_vals, p):
    if not sorted_vals:
        return None
    k = (len(sorted_vals) - 1) * p
    f = math.floor(k)
    c = min(f + 1, len(sorted_vals) - 1)
    return sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f)


def stats_frame(buf):
    px = [(buf[i], buf[i + 1], buf[i + 2]) for i in range(0, len(buf), 3)]
    ys, sats = [], []
    zone = {"shadows": [], "mids": [], "highs": []}
    grid = [[[] for _ in range(3)] for _ in range(3)]
    for idx, (r, g, b) in enumerate(px):
        y = luma(r, g, b)
        s = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)[1]
        ys.append(y)
        sats.append(s)
        z = "shadows" if y < 0.33 else ("mids" if y < 0.66 else "highs")
        zone[z].append((r, g, b, s))
        row, col = (idx // SIZE) * 3 // SIZE, (idx % SIZE) * 3 // SIZE
        grid[row][col].append(y)
    ys_sorted = sorted(ys)
    mean_y = sum(ys) / len(ys)
    sd = math.sqrt(sum((y - mean_y) ** 2 for y in ys) / len(ys))

    def zstats(lst):
        if not lst:
            return {"pixel_pct": 0, "r_minus_b": None, "g_minus_m": None, "saturation": None, "reading": None}
        r = sum(p[0] for p in lst) / len(lst)
        g = sum(p[1] for p in lst) / len(lst)
        b = sum(p[2] for p in lst) / len(lst)
        rb = (r - b) / 255
        gm = (g - (r + b) / 2) / 255
        reading = "cálida" if rb > 0.03 else ("fría" if rb < -0.03 else "neutra")
        tint = " con dominante verde" if gm > 0.03 else (" con dominante magenta" if gm < -0.03 else "")
        return {"pixel_pct": round(100 * len(lst) / len(px), 1), "r_minus_b": round(rb, 3),
                "g_minus_m": round(gm, 3), "saturation": round(sum(p[3] for p in lst) / len(lst), 3),
                "reading": reading + tint}

    zones_t = {k: zstats(v) for k, v in zone.items()}
    grid_m = [[round(sum(c) / len(c), 3) if c else None for c in row] for row in grid]
    center = grid_m[1][1] or 0
    corners = [grid_m[0][0], grid_m[0][2], grid_m[2][0], grid_m[2][2]]
    corners = [c for c in corners if c is not None]
    vign = None
    if center and corners:
        drop = 1 - (sum(corners) / len(corners)) / center
        vign = {"corner_vs_center_drop": round(drop, 3), "likely_vignette": drop > 0.15}
    return {
        "luma": {
            "mean": round(mean_y, 3),
            "p1": round(pct(ys_sorted, 0.01), 3), "p5": round(pct(ys_sorted, 0.05), 3),
            "p50": round(pct(ys_sorted, 0.50), 3), "p95": round(pct(ys_sorted, 0.95), 3),
            "p99": round(pct(ys_sorted, 0.99), 3),
            "key": "baja (low-key)" if pct(ys_sorted, 0.5) < 0.30 else ("alta (high-key)" if pct(ys_sorted, 0.5) > 0.65 else "media"),
            "lifted_blacks": pct(ys_sorted, 0.01) > 0.06,
            "clipped_highlights": pct(ys_sorted, 0.99) >= 0.98,
        },
        "contrast": {"std": round(sd, 3), "range_p5_p95": round(pct(ys_sorted, 0.95) - pct(ys_sorted, 0.05), 3)},
        "saturation": {"mean": round(sum(sats) / len(sats), 3),
                       "shadows": zones_t["shadows"]["saturation"], "mids": zones_t["mids"]["saturation"],
                       "highs": zones_t["highs"]["saturation"]},
        "temperature": {**zones_t,
                        "split_toning": bool(zones_t["shadows"]["r_minus_b"] is not None and zones_t["highs"]["r_minus_b"] is not None
                                             and zones_t["shadows"]["r_minus_b"] * zones_t["highs"]["r_minus_b"] < 0
                                             and abs(zones_t["shadows"]["r_minus_b"] - zones_t["highs"]["r_minus_b"]) > 0.06),
                        "note": "Lectura relativa (R-B); no es una medida en kelvin."},
        "zones_3x3_luma": grid_m,
        "vignette": vign,
        "_px": px,
    }


def palette_share(px, cols):
    counts = [0] * len(cols)
    for p in px:
        best = min(range(len(cols)), key=lambda i: (p[0] - cols[i][0]) ** 2 + (p[1] - cols[i][1]) ** 2 + (p[2] - cols[i][2]) ** 2)
        counts[best] += 1
    out = []
    for c, n in sorted(zip(cols, counts), key=lambda t: -t[1]):
        share = 100 * n / len(px)
        if share >= 0.5:
            h, s, v = colorsys.rgb_to_hsv(c[0] / 255, c[1] / 255, c[2] / 255)
            out.append({"hex": "#%02X%02X%02X" % c, "rgb": list(c), "share_pct": round(share, 1),
                        "hue_deg": round(h * 360), "saturation": round(s, 2), "value": round(v, 2)})
    return out


def sharpness(buf, w, h):
    if h < 3:
        return None
    tot = 0
    n = 0
    for y in range(1, h - 1):
        row = y * w
        for x in range(1, w - 1):
            i = row + x
            gx = buf[i + 1] - buf[i - 1]
            gy = buf[i + w] - buf[i - w]
            tot += abs(gx) + abs(gy)
            n += 1
    return round(tot / n / 255, 4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--out")
    ap.add_argument("--colors", type=int, default=8)
    ap.add_argument("--every", type=float, default=1.0)
    ap.add_argument("--max-frames", type=int, default=60)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.isfile(a.path):
        sys.exit(f"No existe: {a.path}")
    media = probe(a.path)
    is_video = os.path.splitext(a.path)[1].lower() in VIDEO_EXT and (media["duration_seconds"] or 0) > 0.2
    frames = frames_rgb(a.path, is_video, a.every, a.max_frames, SIZE)
    if not frames:
        sys.exit("No se pudieron leer fotogramas")
    per = [stats_frame(f) for f in frames]
    allpx = [p for s in per for p in s["_px"]]
    rep = per[len(per) // 2]
    cols = palette_colors(a.path, a.colors)
    gbuf, gw, gh = gray(a.path, is_video, a.every, a.max_frames)
    result = {
        "file": os.path.basename(a.path),
        "type": "VIDEO" if is_video else "IMAGE",
        "media": media,
        "frames_measured": len(per),
        "luma": rep["luma"] if not is_video else {**rep["luma"], "mean": round(sum(s["luma"]["mean"] for s in per) / len(per), 3)},
        "contrast": rep["contrast"],
        "saturation": rep["saturation"],
        "temperature": rep["temperature"],
        "zones_3x3_luma": rep["zones_3x3_luma"],
        "vignette": rep["vignette"],
        "palette": palette_share(allpx, cols),
        "sharpness_edge_energy": sharpness(gbuf, gw, gh),
        "notes": [
            "Mediciones sobre una versión reducida; sirven para comparar y orientar, no como valores absolutos.",
            "En video, luma/contraste/saturación/temperatura corresponden al fotograma central; ver timeline.",
            "La paleta es una cuantización: los acentos pequeños pueden no aparecer.",
        ],
    }
    if is_video:
        result["timeline"] = [{"t": round(i * a.every, 2), "luma_mean": s["luma"]["mean"],
                               "saturation_mean": s["saturation"]["mean"],
                               "r_minus_b_mids": s["temperature"]["mids"]["r_minus_b"]} for i, s in enumerate(per)]
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text)
    print(text)


if __name__ == "__main__":
    main()
