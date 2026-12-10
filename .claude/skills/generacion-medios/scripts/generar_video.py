#!/usr/bin/env python3
"""Generador de clips de video por API (BYOK) para RuntimeVideos. Solo biblioteca estándar.

Proveedores soportados (banco-skills/propios/limites-de-modelos-de-video.md, verificado 2026-12-10):
  ltx          → Lightricks LTX API v2 (https://api.ltx.io; LTX-2.5 Fast/Pro; pago por segundo)
  fal          → Fal.ai Queue API (agregador LTX, Wan, Kling, etc.; pago por uso)
  replicate    → Replicate HTTP REST API (agregador; pago por uso)
  pollinations → Pollinations.ai (GET /video/{prompt}; fair-use / créditos Pollen)

Subcomandos:
  listar   → muestra proveedores y estado de claves (nunca valores)
  estimar  → dry-run offline sobre 05_videos/plan_clips.json o un prompt directo
  generar  → lanza los trabajos asíncronos, espera el render, descarga FinalClips/fc_###.mp4 y verifica con FFprobe
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.parse

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)

import comun  # noqa: E402

PROVEEDORES = {
    "ltx": {
        "nombre": "Lightricks LTX API v2 (LTX-2.5)",
        "claves": ["LTX_API_KEY"],
        "modo_claves": "all",
        "pago": True,
        "max_prompt_chars": None,
        "nota_costo": "Pago por segundo (~$0,09–$0,30/s Fast; ~$0,12–$0,17/s Pro; referencia 2026-12-10). Indicar --modelo.",
    },
    "fal": {
        "nombre": "Fal.ai (Queue API)",
        "claves": ["FAL_KEY"],
        "modo_claves": "all",
        "pago": True,
        "max_prompt_chars": None,
        "nota_costo": "Pago por segundo/ejecución según modelo (sin cobro por 5xx ni espera). Indicar --modelo.",
    },
    "replicate": {
        "nombre": "Replicate",
        "claves": ["REPLICATE_API_TOKEN"],
        "modo_claves": "all",
        "pago": True,
        "max_prompt_chars": None,
        "nota_costo": "Pago por segundo de GPU o por unidad según modelo. Indicar --modelo.",
    },
    "pollinations": {
        "nombre": "Pollinations.ai",
        "claves": ["POLLINATIONS_API_KEY"],
        "modo_claves": "optional",
        "pago": False,
        "max_prompt_chars": 1000,
        "nota_costo": "Fair-use / créditos Pollen. Prompts cortos por ir en la URL (GET).",
    },
}

# Tarifas de referencia aproximadas USD/s para estimación LTX-2.5 ([EST], ver limites-de-modelos-de-video.md)
TARIFA_LTX_EST = {
    ("ltx-2-5-fast", "1280x720"): 0.09,
    ("ltx-2-5-fast", "1920x1080"): 0.13,
    ("ltx-2-5-fast", "2560x1440"): 0.19,
    ("ltx-2-5-fast", "3840x2160"): 0.30,
    ("ltx-2-5-pro", "1280x720"): 0.12,
    ("ltx-2-5-pro", "1920x1080"): 0.17,
}


def _resolver_modelo(proveedor, modelo_arg):
    if proveedor == "pollinations":
        return modelo_arg or ""
    if not modelo_arg:
        raise comun.ErrorGeneracion(
            f"El proveedor '{proveedor}' exige indicar --modelo explícitamente. "
            "Consulta banco-skills/propios/limites-de-modelos-de-video.md."
        )
    return modelo_arg


def _nombre_finalclip(clip_id):
    m = re.search(r"(\d+)$", clip_id or "")
    if not m:
        raise comun.ErrorGeneracion(f"ID de clip no válido: {clip_id}")
    return f"fc_{int(m.group(1)):03d}.mp4"


# ------------------------------------------------------------------ Adaptadores HTTP por proveedor
def _llamar_ltx(prompt, modelo, duracion=8, resolucion="1920x1080", imagen_ref=None,
                extra=None, intervalo_poll=5, timeout_poll=900):
    api_key, _ = comun.resolver_clave("LTX_API_KEY")
    hdrs = {"Authorization": f"Bearer {api_key}"}
    body = {
        "prompt": prompt,
        "model": modelo,
        "duration": int(round(duracion)),
        "resolution": resolucion,
    }
    if imagen_ref:
        endpoint = "image-to-video"
        body["image_uri"] = imagen_ref if imagen_ref.startswith(("http://", "https://")) else comun.archivo_a_data_uri(imagen_ref)
    else:
        endpoint = "text-to-video"
    if extra:
        body.update(extra)

    base = f"https://api.ltx.io/v2/{endpoint}"
    _st, job = comun.http_json("POST", base, headers=hdrs, payload=body, timeout=120)
    job_id = job.get("id") or job.get("job_id")
    if not job_id:
        raise comun.ErrorAPI(f"LTX API no devolvió un ID de trabajo: {job}")

    status_url = f"{base}/{job_id}"
    inicio = time.monotonic()
    while True:
        _st, est = comun.http_json("GET", status_url, headers=hdrs, timeout=60)
        estado = (est.get("status") or "").lower()
        if estado in ("completed", "succeeded"):
            res = est.get("result") or {}
            video_url = res.get("video_url") or est.get("video_url") or (est.get("output") or {}).get("video_url")
            if not video_url:
                raise comun.ErrorAPI(f"LTX API completó el trabajo {job_id} sin video_url: {est}")
            return video_url, {"job_id": job_id, "endpoint": endpoint}
        if estado in ("failed", "error", "canceled", "cancelled"):
            raise comun.ErrorAPI(f"LTX API falló en el trabajo {job_id}: {est}")
        if time.monotonic() - inicio > timeout_poll:
            raise comun.ErrorAPI(f"Tiempo de espera agotado ({timeout_poll}s) consultando LTX API ({job_id}).")
        time.sleep(intervalo_poll)


def _llamar_fal(prompt, modelo, duracion=None, aspecto=None, imagen_ref=None,
                extra=None, intervalo_poll=5, timeout_poll=900):
    fal_key, _ = comun.resolver_clave("FAL_KEY")
    hdrs = {"Authorization": f"Key {fal_key}"}
    body = {"prompt": prompt}
    if duracion is not None:
        body["duration"] = int(round(duracion))
    if aspecto:
        body["aspect_ratio"] = aspecto
    if imagen_ref:
        body["image_url"] = imagen_ref if imagen_ref.startswith(("http://", "https://")) else comun.archivo_a_data_uri(imagen_ref)
    if extra:
        body.update(extra)

    url_cola = f"https://queue.fal.run/{modelo.lstrip('/')}"
    _st, submit = comun.http_json("POST", url_cola, headers=hdrs, payload=body, timeout=120)
    status_url = submit.get("status_url")
    response_url = submit.get("response_url")
    if not status_url or not response_url:
        raise comun.ErrorAPI(f"Fal.ai no devolvió status_url/response_url: {submit}")

    inicio = time.monotonic()
    while True:
        _st, est = comun.http_json("GET", status_url, headers=hdrs, timeout=60)
        estado = (est.get("status") or "").upper()
        if estado == "COMPLETED":
            break
        if estado in ("FAILED", "ERROR", "CANCELLED"):
            raise comun.ErrorAPI(f"Fal.ai falló ({estado}): {est}")
        if time.monotonic() - inicio > timeout_poll:
            raise comun.ErrorAPI(f"Tiempo de espera agotado ({timeout_poll}s) consultando Fal.ai.")
        time.sleep(intervalo_poll)

    _st, resultado = comun.http_json("GET", response_url, headers=hdrs, timeout=120)
    video_obj = resultado.get("video") or ((resultado.get("videos") or [{}])[0])
    video_url = video_obj.get("url") if isinstance(video_obj, dict) else None
    if not video_url:
        raise comun.ErrorAPI(f"Fal.ai completó el trabajo pero no devolvió URL de video: {resultado}")
    return video_url, {"request_id": submit.get("request_id")}


def _llamar_replicate(prompt, modelo, duracion=None, aspecto=None, imagen_ref=None,
                      extra=None, intervalo_poll=5, timeout_poll=900):
    token, _ = comun.resolver_clave("REPLICATE_API_TOKEN")
    hdrs = {"Authorization": f"Bearer {token}"}
    inp = {"prompt": prompt}
    if duracion is not None:
        inp["duration"] = int(round(duracion))
    if aspecto:
        inp["aspect_ratio"] = aspecto
    if imagen_ref:
        inp["image"] = imagen_ref if imagen_ref.startswith(("http://", "https://")) else comun.archivo_a_data_uri(imagen_ref)
    if extra:
        inp.update(extra)

    if ":" in modelo:
        _owner_name, version = modelo.split(":", 1)
        url = "https://api.replicate.com/v1/predictions"
        payload = {"version": version, "input": inp}
    elif "/" in modelo:
        url = f"https://api.replicate.com/v1/models/{modelo}/predictions"
        payload = {"input": inp}
    else:
        url = "https://api.replicate.com/v1/predictions"
        payload = {"version": modelo, "input": inp}

    _st, pred = comun.http_json("POST", url, headers=hdrs, payload=payload, timeout=120)
    inicio = time.monotonic()
    while pred.get("status") not in ("succeeded", "failed", "canceled"):
        get_url = (pred.get("urls") or {}).get("get")
        if not get_url:
            raise comun.ErrorAPI(f"Replicate no devolvió urls.get para polling: {pred}")
        if time.monotonic() - inicio > timeout_poll:
            raise comun.ErrorAPI(f"Tiempo de espera agotado ({timeout_poll}s) consultando Replicate.")
        time.sleep(intervalo_poll)
        _st, pred = comun.http_json("GET", get_url, headers=hdrs, timeout=60)

    if pred.get("status") != "succeeded":
        raise comun.ErrorAPI(f"Replicate falló ({pred.get('status')}): {pred.get('error')}")
    output = pred.get("output")
    video_url = output[0] if isinstance(output, list) and output else output if isinstance(output, str) else None
    if not video_url:
        raise comun.ErrorAPI(f"Replicate no devolvió URL de video en output: {pred}")
    return video_url, {"prediction_id": pred.get("id")}


def _llamar_pollinations_bytes(prompt, modelo, sin_clave=False):
    if len(prompt) > 1000:
        raise comun.ErrorGeneracion(
            f"El prompt tiene {len(prompt)} caracteres; Pollinations usa GET por URL (máx. recomendado 1000)."
        )
    key, _ = comun.resolver_clave("POLLINATIONS_API_KEY", obligatoria=False)
    if not key and not sin_clave:
        raise comun.ErrorGeneracion(
            "No hay POLLINATIONS_API_KEY configurada. Configúrala en herramientas/panel/panel.pyw "
            "o añade --sin-clave para intentar fair-use sin clave."
        )
    encoded = urllib.parse.quote(prompt, safe="")
    qs = f"?{urllib.parse.urlencode({'model': modelo})}" if modelo else ""
    url = f"https://gen.pollinations.ai/video/{encoded}{qs}"
    hdrs = {"Authorization": f"Bearer {key}"} if key else {}
    _st, ctype, raw = comun.http_bytes("GET", url, headers=hdrs, timeout=300)
    if not raw or "text/html" in (ctype or "").lower():
        raise comun.ErrorAPI(f"Pollinations no devolvió un video válido (Content-Type: {ctype}).")
    return raw, {"model": modelo or "default", "content_type": ctype}


# ------------------------------------------------------------------ Recolección desde proyecto
def _cargar_tareas_proyecto(proyecto_dir, clip_filtro=None):
    vid_dir = os.path.join(proyecto_dir, "05_videos")
    plan = comun.leer_json(os.path.join(vid_dir, "plan_clips.json"))
    cfg_path = os.path.join(vid_dir, "configuracion.json")
    cfg = comun.leer_json(cfg_path) if os.path.isfile(cfg_path) else {}
    reg_path = os.path.join(proyecto_dir, "04_referencias", "registry.json")
    reg = comun.leer_json(reg_path) if os.path.isfile(reg_path) else {"references": []}
    mapa_refs = {r.get("reference_id"): r.get("file_path") for r in reg.get("references", [])}

    final_dir = os.path.join(proyecto_dir, "FinalClips")
    tareas = []
    for clip in sorted(plan.get("clips", []), key=lambda c: c.get("order", 0)):
        cid = clip["clip_id"]
        if clip_filtro and cid != clip_filtro:
            continue
        prompt_rel = clip["prompt_path"]
        prompt_abs = os.path.join(proyecto_dir, prompt_rel.replace("/", os.sep))
        prompt_txt = comun.extraer_prompt_clip(prompt_abs)
        destino = os.path.join(final_dir, _nombre_finalclip(cid))

        # Primera referencia disponible en disco (si existe) para image-to-video opcional
        ref_img = None
        for r in sorted(clip.get("references") or [], key=lambda x: x.get("priority", 99)):
            rel = mapa_refs.get(r.get("reference_id"))
            if rel:
                cand = os.path.join(proyecto_dir, rel.replace("/", os.sep))
                if os.path.isfile(cand):
                    ref_img = cand
                    break

        tareas.append({
            "clip_id": cid,
            "order": clip.get("order"),
            "duration_seconds": clip.get("duration_seconds"),
            "aspect_ratio": cfg.get("aspect_ratio"),
            "prompt": prompt_txt,
            "imagen_ref_sugerida": ref_img,
            "destino": destino,
            "existe": os.path.exists(destino),
        })
    return tareas


# ------------------------------------------------------------------ Subcomandos CLI
def cmd_listar(args):
    salida = {}
    for pid, spec in PROVEEDORES.items():
        est = comun.estado_claves(spec["claves"], modo=spec["modo_claves"])
        salida[pid] = {
            "nombre": spec["nombre"],
            "pago": spec["pago"],
            "max_prompt_chars": spec["max_prompt_chars"],
            "claves_listas": est["ok"],
            "claves": est["claves"],
            "nota_costo": spec["nota_costo"],
        }
    if args.json:
        print(json.dumps(salida, ensure_ascii=False, indent=2))
        return 0
    print("Proveedores de VIDEO (generacion-medios · BYOK)\n")
    for pid, info in salida.items():
        marca = "LISTA" if info["claves_listas"] else "FALTA CLAVE"
        costo = "PAGO/CREDITOS" if info["pago"] else "FAIR-USE/POLLEN"
        print(f"  {pid:14} [{marca:11}] [{costo:15}] {info['nombre']}")
        print(f"                 {info['nota_costo']}")
    return 0


def cmd_estimar(args):
    spec = PROVEEDORES[args.proveedor]
    modelo = args.modelo or ("default" if args.proveedor == "pollinations" else "PENDIENTE (--modelo requerido)")
    claves_est = comun.estado_claves(spec["claves"], modo=spec["modo_claves"])

    if args.proyecto:
        tareas = _cargar_tareas_proyecto(args.proyecto, clip_filtro=args.clip)
    else:
        prompt = args.prompt
        if args.prompt_archivo:
            with open(args.prompt_archivo, encoding="utf-8") as f:
                prompt = comun.extraer_bloque_codigo(f.read())
        if not prompt:
            raise comun.ErrorGeneracion("Indica --proyecto, --prompt o --prompt-archivo para estimar.")
        destino = args.salida or "FinalClips/fc_001.mp4"
        tareas = [{
            "clip_id": "MANUAL", "order": 1, "duration_seconds": args.duracion,
            "aspect_ratio": args.aspecto, "prompt": prompt, "imagen_ref_sugerida": args.imagen_ref,
            "destino": destino, "existe": os.path.exists(destino),
        }]

    alertas = []
    if not claves_est["ok"]:
        alertas.append(f"Faltan claves para {args.proveedor}: {spec['claves']}.")
    if spec["pago"]:
        alertas.append("Proveedor de pago o créditos: al ejecutar se exigirá --confirmo-costo.")

    limite = spec["max_prompt_chars"]
    segundos_pendientes = 0.0
    pendientes = 0
    items = []
    for t in tareas:
        dur = float(t["duration_seconds"] or args.duracion)
        largo = len(t["prompt"])
        excede = limite is not None and largo > limite
        if excede:
            alertas.append(f"{t['clip_id']}: prompt de {largo} chars excede el límite ({limite}) de {args.proveedor}.")
        if not t["existe"]:
            pendientes += 1
            segundos_pendientes += dur
        items.append({
            "clip_id": t["clip_id"],
            "duration_seconds": dur,
            "destino": t["destino"],
            "existe": t["existe"],
            "prompt_chars": largo,
            "excede_limite": excede,
            "imagen_ref_sugerida": t.get("imagen_ref_sugerida"),
        })

    estimacion = {"tipo": "DESCONOCIDO", "segundos_a_generar": round(segundos_pendientes, 2), "detalle": spec["nota_costo"]}
    if args.proveedor == "ltx":
        tarifa = TARIFA_LTX_EST.get((modelo, args.resolucion))
        if tarifa is not None:
            usd = round(tarifa * segundos_pendientes, 2)
            estimacion = {
                "tipo": "EST",
                "segundos_a_generar": round(segundos_pendientes, 2),
                "tarifa_usd_por_segundo": tarifa,
                "costo_estimado_usd": usd,
                "detalle": f"~${usd} USD ({round(segundos_pendientes, 2)} s × ~${tarifa}/s en {modelo} {args.resolucion}; confirmar tarifa actual en cuenta).",
            }

    resumen = {
        "proveedor": args.proveedor,
        "modelo": modelo,
        "resolucion": args.resolucion,
        "claves_listas": claves_est["ok"],
        "total_clips": len(items),
        "pendientes_de_generar": pendientes,
        "ya_existentes_protegidos": len(items) - pendientes,
        "estimacion_costo": estimacion,
        "alertas": alertas,
        "clips": items,
    }
    if args.json:
        print(json.dumps(resumen, ensure_ascii=False, indent=2))
        return 0
    print(f"Estimación VIDEO · proveedor={args.proveedor} · modelo={modelo}")
    print(f"  Claves listas: {'SÍ' if claves_est['ok'] else 'NO'}")
    print(f"  Clips: {len(items)} total · {pendientes} por generar ({round(segundos_pendientes, 2)} s) · {len(items) - pendientes} ya existentes")
    print(f"  Costo [{estimacion['tipo']}]: {estimacion['detalle']}")
    for a in alertas:
        print(f"  ⚠ {a}")
    return 0


def cmd_generar(args):
    spec = PROVEEDORES[args.proveedor]
    if not args.confirmo_privacidad:
        raise comun.ErrorGeneracion(
            "Falta --confirmo-privacidad. Revisa privacidad y anonimización antes de enviar material (AGENTS.md §5)."
        )
    if spec["pago"] and not args.confirmo_costo:
        raise comun.ErrorGeneracion(
            f"El proveedor '{args.proveedor}' consume créditos/facturación. Ejecuta primero 'estimar' "
            "y añade --confirmo-costo tras la aprobación explícita del usuario (AGENTS.md §4)."
        )
    modelo = _resolver_modelo(args.proveedor, args.modelo)
    extra = json.loads(args.extra_json) if args.extra_json else None

    if args.proyecto:
        tareas = _cargar_tareas_proyecto(args.proyecto, clip_filtro=args.clip)
        ruta_log = os.path.join(args.proyecto, "05_videos", "generacion_log.json")
    else:
        prompt = args.prompt
        if args.prompt_archivo:
            with open(args.prompt_archivo, encoding="utf-8") as f:
                prompt = comun.extraer_bloque_codigo(f.read())
        if not prompt or not args.salida:
            raise comun.ErrorGeneracion("En modo directo debes indicar --prompt (o --prompt-archivo) y --salida.")
        tareas = [{
            "clip_id": "MANUAL", "order": 1, "duration_seconds": args.duracion,
            "aspect_ratio": args.aspecto, "prompt": prompt, "imagen_ref_sugerida": args.imagen_ref,
            "destino": args.salida, "existe": os.path.exists(args.salida),
        }]
        ruta_log = None

    resultados = []
    for t in tareas:
        destino = t["destino"]
        if os.path.exists(destino) and not args.sobrescribir:
            resultados.append({"clip_id": t["clip_id"], "destino": destino, "estado": "OMITIDO_EXISTE"})
            continue

        dur = float(t["duration_seconds"] or args.duracion)
        aspecto = args.aspecto or t.get("aspect_ratio")
        img_ref = args.imagen_ref or (t.get("imagen_ref_sugerida") if args.usar_ref_proyecto else None)

        if args.proveedor == "pollinations":
            raw, meta = _llamar_pollinations_bytes(t["prompt"], modelo, sin_clave=args.sin_clave)
            comun.guardar_bytes(raw, destino, sobrescribir=args.sobrescribir)
        else:
            if args.proveedor == "ltx":
                video_url, meta = _llamar_ltx(
                    t["prompt"], modelo, duracion=dur, resolucion=args.resolucion,
                    imagen_ref=img_ref, extra=extra, intervalo_poll=args.intervalo_poll,
                    timeout_poll=args.timeout_poll,
                )
            elif args.proveedor == "fal":
                video_url, meta = _llamar_fal(
                    t["prompt"], modelo, duracion=dur, aspecto=aspecto,
                    imagen_ref=img_ref, extra=extra, intervalo_poll=args.intervalo_poll,
                    timeout_poll=args.timeout_poll,
                )
            elif args.proveedor == "replicate":
                video_url, meta = _llamar_replicate(
                    t["prompt"], modelo, duracion=dur, aspecto=aspecto,
                    imagen_ref=img_ref, extra=extra, intervalo_poll=args.intervalo_poll,
                    timeout_poll=args.timeout_poll,
                )
            else:
                raise comun.ErrorGeneracion(f"Proveedor no soportado: {args.proveedor}")
            comun.descargar_url(video_url, destino, sobrescribir=args.sobrescribir)

        med = comun.verificar_ffprobe(destino)
        entrada = {
            "tipo": "video",
            "clip_id": t["clip_id"],
            "proveedor": args.proveedor,
            "modelo": modelo or "default",
            "archivo": destino,
            "duracion_pedida_s": dur,
            "imagen_ref": img_ref,
            "meta": meta,
            "verificacion_ffprobe": med,
            "estado": "OK" if med.get("ok") else "ERROR_VERIFICACION",
        }
        if ruta_log:
            comun.registrar_log(ruta_log, entrada)
        resultados.append(entrada)

    if args.json:
        print(json.dumps(resultados, ensure_ascii=False, indent=2))
    else:
        for r in resultados:
            med = r.get("verificacion_ffprobe") or {}
            det = (f"{med.get('width')}x{med.get('height')} · {med.get('duration_s')}s · "
                   f"audio={'sí' if med.get('has_audio') else 'no'}") if med.get("ok") else med.get("error", "")
            print(f"[{r['estado']}] {r['clip_id']} → {r.get('archivo') or r.get('destino')} {det}")
        print("\nNota: los clips generados son contenido generado con IA (AGENTS.md §5).")
    return 0


def construir_parser():
    p = argparse.ArgumentParser(description="Generación de clips de video por API (BYOK).")
    sub = p.add_subparsers(dest="comando", required=True)

    p_lis = sub.add_parser("listar", help="Lista proveedores de video y estado de claves.")
    p_lis.add_argument("--json", action="store_true")
    p_lis.set_defaults(func=cmd_listar)

    for nombre, fn in (("estimar", cmd_estimar), ("generar", cmd_generar)):
        sp = sub.add_parser(nombre, help=f"{nombre.capitalize()} generación de clips de video.")
        sp.add_argument("--proveedor", required=True, choices=sorted(PROVEEDORES))
        sp.add_argument("--modelo", default=None)
        sp.add_argument("--proyecto", default=None, help="Carpeta runtimeVideosProjects/rtvp_<slug>")
        sp.add_argument("--clip", default=None, help="Filtrar un clip concreto (p. ej. CLIP_001)")
        sp.add_argument("--prompt", default=None)
        sp.add_argument("--prompt-archivo", default=None)
        sp.add_argument("--salida", default=None)
        sp.add_argument("--imagen-ref", default=None, help="Imagen inicial (URL o ruta local) para image-to-video")
        sp.add_argument("--usar-ref-proyecto", action="store_true",
                        help="Adjunta automáticamente la referencia prioritaria del clip en el proyecto")
        sp.add_argument("--duracion", type=float, default=8.0)
        sp.add_argument("--resolucion", default="1920x1080")
        sp.add_argument("--aspecto", default=None, help="p. ej. 9:16 o 16:9")
        sp.add_argument("--extra-json", default=None, help="JSON adicional para parámetros propios del modelo")
        sp.add_argument("--sin-clave", action="store_true", help="Solo Pollinations: fair-use sin clave")
        sp.add_argument("--sobrescribir", action="store_true")
        sp.add_argument("--intervalo-poll", type=int, default=5)
        sp.add_argument("--timeout-poll", type=int, default=900)
        sp.add_argument("--json", action="store_true")
        if nombre == "generar":
            sp.add_argument("--confirmo-privacidad", action="store_true")
            sp.add_argument("--confirmo-costo", action="store_true")
        sp.set_defaults(func=fn)
    return p


def main(argv=None):
    comun.configurar_salida_utf8()
    args = construir_parser().parse_args(argv)
    try:
        return args.func(args)
    except comun.ErrorGeneracion as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
