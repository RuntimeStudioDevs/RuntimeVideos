"""Herramienta local de segmentación, delineado de silueta y postproducción selectiva con OpenCV.

Uso con el entorno .venv del repositorio:
  .venv\\Scripts\\python.exe herramientas/vision_local/segmentar_sujeto.py delinear --help
  .venv\\Scripts\\python.exe herramientas/vision_local/segmentar_sujeto.py aplicar-filtro --help

No modifica nunca el archivo de entrada original.
"""
import argparse
import os
import sys
import cv2
import numpy as np


def _parse_size(s):
    if not s:
        return None
    w, h = s.lower().split("x")
    return (int(w), int(h))


def _parse_rect(s):
    x, y, w, h = [int(v.strip()) for v in s.split(",")]
    return (x, y, w, h)


def _parse_circles(s):
    """Formato: x,y,r;x2,y2,r2"""
    if not s:
        return []
    out = []
    for item in s.split(";"):
        item = item.strip()
        if not item:
            continue
        x, y, r = [int(v.strip()) for v in item.split(",")]
        out.append((x, y, r))
    return out


def _read_img(path):
    data = np.fromfile(path, dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        sys.exit(f"ERROR: No se pudo leer la imagen: {path}")
    return img


def _write_img(path, img, quality=92):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    ext = os.path.splitext(path)[1].lower() or ".png"
    params = [cv2.IMWRITE_JPEG_QUALITY, quality] if ext in (".jpg", ".jpeg") else []
    ok, buf = cv2.imencode(ext, img, params)
    if not ok:
        sys.exit(f"ERROR: No se pudo codificar la salida: {path}")
    tmp = path + ".tmp"
    buf.tofile(tmp)
    os.replace(tmp, path)


def _generate_mono_grain(h, w, sigma, grain_scale=1.0, seed=42):
    """Genera ruido monocromático (mismo valor en B, G, R) con tamaño de grano configurable."""
    if sigma <= 0:
        return np.zeros((h, w, 1), dtype=np.float32)
    rng = np.random.default_rng(seed)
    gh = max(8, int(round(h * grain_scale)))
    gw = max(8, int(round(w * grain_scale)))
    noise = rng.normal(0.0, sigma, (gh, gw)).astype(np.float32)
    if gh != h or gw != w:
        noise = cv2.resize(noise, (w, h), interpolation=cv2.INTER_LINEAR)
    return noise[:, :, None]


def cmd_delinear(args):
    img = _read_img(args.imagen)
    work_size = _parse_size(args.escala)
    if work_size:
        img = cv2.resize(img, work_size, interpolation=cv2.INTER_AREA)
    h, w = img.shape[:2]
    rx, ry, rw, rh = _parse_rect(args.rect)
    rx = max(0, min(rx, w - 2))
    ry = max(0, min(ry, h - 2))
    rw = max(2, min(rw, w - rx))
    rh = max(2, min(rh, h - ry))

    mask = np.zeros((h, w), np.uint8)
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)

    # Inicialización: si hay foto base (--fondo), usamos la diferencia dentro del rectángulo
    # como pistas de primer plano/fondo para GrabCut; si no, GrabCut estándar por rectángulo.
    has_manual_seeds = bool(args.fg or args.bg)
    if args.fondo:
        base = _read_img(args.fondo)
        base = cv2.resize(base, (w, h), interpolation=cv2.INTER_AREA)
        g1 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
        g2 = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY).astype(np.float32)
        diff = cv2.GaussianBlur(np.abs(g1 - g2), (9, 9), 0)
        roi = diff[ry:ry + rh, rx:rx + rw]
        p_high = np.percentile(roi, 72)
        p_low = np.percentile(roi, 22)
        mask[:, :] = cv2.GC_BGD
        mask[ry:ry + rh, rx:rx + rw] = cv2.GC_PR_BGD
        pr_fg = (diff >= max(10.0, p_low * 1.4))
        sure_fg = (diff >= max(24.0, p_high))
        roi_mask = mask[ry:ry + rh, rx:rx + rw]
        roi_mask[pr_fg[ry:ry + rh, rx:rx + rw]] = cv2.GC_PR_FGD
        roi_mask[sure_fg[ry:ry + rh, rx:rx + rw]] = cv2.GC_FGD
        mode = cv2.GC_INIT_WITH_MASK
    else:
        cv2.grabCut(img, mask, (rx, ry, rw, rh), bgd_model, fgd_model, max(1, args.iter // 2), cv2.GC_INIT_WITH_RECT)
        mode = cv2.GC_INIT_WITH_MASK

    # Aplicar semillas opcionales de primer plano / fondo
    for cx, cy, cr in _parse_circles(args.fg):
        cv2.circle(mask, (cx, cy), cr, int(cv2.GC_FGD), -1)
    for cx, cy, cr in _parse_circles(args.bg):
        cv2.circle(mask, (cx, cy), cr, int(cv2.GC_BGD), -1)

    if args.fondo or has_manual_seeds:
        cv2.grabCut(img, mask, (rx, ry, rw, rh), bgd_model, fgd_model, args.iter, mode)

    bin_mask = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    # Restringir estrictamente al rectángulo solicitado
    rect_clip = np.zeros_like(bin_mask)
    rect_clip[ry:ry + rh, rx:rx + rw] = 255
    bin_mask = cv2.bitwise_and(bin_mask, rect_clip)

    # Limpieza morfológica: rellenar huecos internos y conservar componente(s) relevantes
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    bin_mask = cv2.morphologyEx(bin_mask, cv2.MORPH_CLOSE, k_close)
    bin_mask = cv2.morphologyEx(bin_mask, cv2.MORPH_OPEN, k_open)

    # Mantener el componente conectado principal (y cualquier otro >= 8% del principal, p. ej. cola)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(bin_mask, connectivity=8)
    if num_labels > 1:
        areas = stats[1:, cv2.CC_STAT_AREA]
        max_area = int(areas.max())
        cleaned = np.zeros_like(bin_mask)
        for idx in range(1, num_labels):
            if stats[idx, cv2.CC_STAT_AREA] >= max(150, int(max_area * args.min_comp)):
                cleaned[labels == idx] = 255
        bin_mask = cleaned

    if args.dilatar > 0:
        kd = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (args.dilatar * 2 + 1, args.dilatar * 2 + 1))
        bin_mask = cv2.dilate(bin_mask, kd)
    elif args.dilatar < 0:
        ke = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (abs(args.dilatar) * 2 + 1, abs(args.dilatar) * 2 + 1))
        bin_mask = cv2.erode(bin_mask, ke)

    _write_img(args.mascara, bin_mask)

    # Dibujar contorno rojo pegado a la silueta del sujeto
    preview = img.copy()
    contours, _ = cv2.findContours(bin_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(preview, contours, -1, (0, 0, 255), args.grosor, lineType=cv2.LINE_AA)
    _write_img(args.preview, preview, quality=92)

    fg_pct = (bin_mask > 0).mean() * 100.0
    print(f"OK delinear: {w}x{h} | contornos={len(contours)} | area_sujeto={fg_pct:.2f}%")
    print(f"  mascara: {args.mascara}")
    print(f"  preview: {args.preview}")


def cmd_aplicar_filtro(args):
    if os.path.abspath(args.imagen) == os.path.abspath(args.salida):
        sys.exit("ERROR: --salida no puede sobrescribir --imagen (original protegido).")

    img = _read_img(args.imagen)
    work_size = _parse_size(args.escala_trabajo)
    if work_size:
        img = cv2.resize(img, work_size, interpolation=cv2.INTER_AREA)
    h, w = img.shape[:2]

    mask = _read_img(args.mascara)
    mask_gray = cv2.cvtColor(mask, cv2.COLOR_BGR2GRAY)
    if mask_gray.shape[:2] != (h, w):
        mask_gray = cv2.resize(mask_gray, (w, h), interpolation=cv2.INTER_LINEAR)

    # Suavizar el borde de la máscara (feather) para fusión invisible
    alpha = mask_gray.astype(np.float32) / 255.0
    if args.feather > 0:
        k = args.feather * 2 + 1
        alpha = cv2.GaussianBlur(alpha, (k, k), 0)
    alpha3 = alpha[:, :, None]

    # Procesar copia del sujeto: degradación óptica + blur + grano del sujeto
    subj = img.astype(np.float32)
    if 0.1 <= args.baja_calidad < 1.0:
        sw = max(16, int(round(w * args.baja_calidad)))
        sh = max(16, int(round(h * args.baja_calidad)))
        tmp = cv2.resize(subj, (sw, sh), interpolation=cv2.INTER_AREA)
        subj = cv2.resize(tmp, (w, h), interpolation=cv2.INTER_LINEAR)
    if args.blur > 0:
        subj = cv2.GaussianBlur(subj, (0, 0), sigmaX=args.blur)
    if args.grano_sujeto > 0:
        subj = subj + _generate_mono_grain(h, w, args.grano_sujeto, args.escala_grano, seed=args.seed)

    # Mezclar sujeto procesado sobre la base usando la máscara suavizada
    blended = img.astype(np.float32) * (1.0 - alpha3) + subj * alpha3

    # Ajustes globales opcionales (saturación, contraste, brillo, grano global unificado)
    if args.saturacion != 1.0:
        gray = cv2.cvtColor(np.clip(blended, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[:, :, None]
        blended = gray * (1.0 - args.saturacion) + blended * args.saturacion
    if args.contraste != 1.0 or args.brillo != 0.0:
        blended = (blended - 127.5) * args.contraste + 127.5 + args.brillo
    if args.grano_global > 0:
        blended = blended + _generate_mono_grain(h, w, args.grano_global, args.escala_grano_global, seed=args.seed + 7)

    out = np.clip(blended, 0, 255).astype(np.uint8)
    out_size = _parse_size(args.salida_tam)
    if out_size and out_size != (w, h):
        out = cv2.resize(out, out_size, interpolation=cv2.INTER_LINEAR)

    _write_img(args.salida, out, quality=args.calidad)
    print(f"OK aplicar-filtro: {out.shape[1]}x{out.shape[0]} -> {args.salida}")


def main():
    ap = argparse.ArgumentParser(description="Segmentación local y filtros selectivos con OpenCV.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("delinear", help="Segmenta un sujeto con GrabCut y dibuja su silueta roja temporal.")
    p1.add_argument("--imagen", required=True, help="Imagen de entrada.")
    p1.add_argument("--rect", required=True, help="Rectángulo contenedor x,y,w,h (en escala de trabajo).")
    p1.add_argument("--mascara", required=True, help="Ruta PNG de salida para la máscara binaria.")
    p1.add_argument("--preview", required=True, help="Ruta de salida para la vista previa con contorno rojo.")
    p1.add_argument("--fondo", default=None, help="Opcional: foto base original para guiar la segmentación por diferencia.")
    p1.add_argument("--escala", default=None, help="Opcional: tamaño de trabajo WxH (ej. 1200x900).")
    p1.add_argument("--fg", default=None, help="Opcional: círculos de primer plano seguro x,y,r;x2,y2,r2.")
    p1.add_argument("--bg", default=None, help="Opcional: círculos de fondo seguro x,y,r;x2,y2,r2.")
    p1.add_argument("--iter", type=int, default=8, help="Iteraciones de GrabCut (default: 8).")
    p1.add_argument("--min-comp", type=float, default=0.05, help="Fracción mínima de área para conservar componentes secundarios.")
    p1.add_argument("--dilatar", type=int, default=0, help="Dilatación (+) o erosión (-) en px sobre la máscara.")
    p1.add_argument("--grosor", type=int, default=3, help="Grosor del contorno rojo en la vista previa.")

    p2 = sub.add_parser("aplicar-filtro", help="Aplica degradación óptica y grano selectivo usando la máscara.")
    p2.add_argument("--imagen", required=True, help="Imagen base (nunca se modifica).")
    p2.add_argument("--mascara", required=True, help="Máscara PNG generada por delinear.")
    p2.add_argument("--salida", required=True, help="Imagen de salida.")
    p2.add_argument("--escala-trabajo", default=None, help="Opcional: tamaño de trabajo WxH.")
    p2.add_argument("--salida-tam", default=None, help="Opcional: tamaño final WxH.")
    p2.add_argument("--feather", type=int, default=5, help="Suavizado de borde de máscara en px (default: 5).")
    p2.add_argument("--baja-calidad", type=float, default=0.60, help="Factor de reducción óptica del sujeto (0.1..1.0).")
    p2.add_argument("--blur", type=float, default=0.65, help="Sigma de GaussianBlur sobre el sujeto.")
    p2.add_argument("--grano-sujeto", type=float, default=14.0, help="Desviación estándar de grano monocromo en el sujeto.")
    p2.add_argument("--escala-grano", type=float, default=0.75, help="Escala del grano del sujeto (<1 = grano más grueso).")
    p2.add_argument("--grano-global", type=float, default=12.0, help="Grano monocromo global unificado en toda la foto.")
    p2.add_argument("--escala-grano-global", type=float, default=0.90, help="Escala del grano global.")
    p2.add_argument("--saturacion", type=float, default=1.0, help="Multiplicador de saturación global (0=B&N, 1=igual).")
    p2.add_argument("--contraste", type=float, default=1.0, help="Multiplicador de contraste global.")
    p2.add_argument("--brillo", type=float, default=0.0, help="Desplazamiento de brillo global (-50..50).")
    p2.add_argument("--calidad", type=int, default=92, help="Calidad JPEG (1..100).")
    p2.add_argument("--seed", type=int, default=42, help="Semilla fija para reproducibilidad.")

    args = ap.parse_args()
    if args.cmd == "delinear":
        cmd_delinear(args)
    elif args.cmd == "aplicar-filtro":
        cmd_aplicar_filtro(args)


if __name__ == "__main__":
    main()
