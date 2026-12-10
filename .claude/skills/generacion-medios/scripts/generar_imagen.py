#!/usr/bin/env python3
"""Generador de imágenes de referencia por API (BYOK) para RuntimeVideos. Solo biblioteca estándar.

Proveedores soportados (banco-skills/propios/limites-de-modelos-de-imagen.md, verificado 2026-12-10):
  cloudflare   → Cloudflare Workers AI (@cf/black-forest-labs/flux-1-schnell; 10.000 Neurons/día gratis)
  gemini       → Google AI Studio / Gemini API (generación nativa de imagen; requiere facturación)
  fal          → Fal.ai Queue API (agregador FLUX y otros; pago por uso)
  replicate    → Replicate HTTP REST API (agregador; pago por uso)
  pollinations → Pollinations.ai (GET /image/{prompt}; fair-use / créditos Pollen)

Subcomandos:
  listar       → muestra proveedores, estado de claves (nunca valores) y modo recomendado
  estimar      → dry-run offline: analiza prompts, límites, modo adaptativo y consumo estimado
  generar      → ejecuta la generación (exige --confirmo-privacidad y --confirmo-costo en pago)
  montar-hoja  → ensambla vistas individuales en una hoja de contactos usando FFmpeg (filtro tile)
"""
import argparse
import base64
import json
import math
import os
import subprocess
import sys
import time
import urllib.parse

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)

import comun  # noqa: E402

PROVEEDORES = {
    "cloudflare": {
        "nombre": "Cloudflare Workers AI",
        "claves": ["CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID"],
        "modo_claves": "all",
        "pago": False,
        "modelo_defecto": "@cf/black-forest-labs/flux-1-schnell",
        "max_prompt_chars": 2048,
        "modo_recomendado": "vistas",
        "nota_costo": "10.000 Neurons/día gratis (4,80/tile 512×512 + 9,60/step; excedente $0,011/1.000 Neurons)",
    },
    "gemini": {
        "nombre": "Google AI Studio (Gemini API — imagen nativa)",
        "claves": ["GOOGLE_API_KEY", "GEMINI_API_KEY"],
        "modo_claves": "any",
        "pago": True,
        "modelo_defecto": None,
        "max_prompt_chars": None,
        "modo_recomendado": "grid",
        "nota_costo": "Requiere facturación vinculada (límite gratis = 0). Indicar --modelo (p. ej. gemini-3.1-flash-image).",
    },
    "fal": {
        "nombre": "Fal.ai (Queue API)",
        "claves": ["FAL_KEY"],
        "modo_claves": "all",
        "pago": True,
        "modelo_defecto": None,
        "max_prompt_chars": None,
        "modo_recomendado": "grid",
        "nota_costo": "Pago por uso (por imagen o megapíxel según modelo). Indicar --modelo (p. ej. fal-ai/flux/dev).",
    },
    "replicate": {
        "nombre": "Replicate",
        "claves": ["REPLICATE_API_TOKEN"],
        "modo_claves": "all",
        "pago": True,
        "modelo_defecto": None,
        "max_prompt_chars": None,
        "modo_recomendado": "grid",
        "nota_costo": "Pago por segundo de GPU o tarifa por imagen. Indicar --modelo (p. ej. black-forest-labs/flux-schnell).",
    },
    "pollinations": {
        "nombre": "Pollinations.ai",
        "claves": ["POLLINATIONS_API_KEY"],
        "modo_claves": "optional",
        "pago": False,
        "modelo_defecto": "flux",
        "max_prompt_chars": 1000,
        "modo_recomendado": "vistas",
        "nota_costo": "Fair-use gratuito / créditos Pollen. Prompts cortos por ir en la URL (GET).",
    },
}

EXTS_IMAGEN = {".png", ".jpg", ".jpeg", ".webp"}


# ------------------------------------------------------------------ Estimación de consumo
def estimar_neurons_cloudflare(ancho, alto, steps):
    tiles = max(1, math.ceil(ancho / 512) * math.ceil(alto / 512))
    return round(4.80 * tiles + 9.60 * steps, 2)


def _resolver_modelo(proveedor, modelo_arg):
    spec = PROVEEDORES[proveedor]
    modelo = modelo_arg or spec["modelo_defecto"]
    if not modelo:
        raise comun.ErrorGeneracion(
            f"El proveedor '{proveedor}' exige indicar --modelo explícitamente. "
            "Consulta banco-skills/propios/limites-de-modelos-de-imagen.md."
        )
    return modelo


# ------------------------------------------------------------------ Adaptadores HTTP por proveedor
def _llamar_cloudflare(prompt, modelo, steps=4, seed=None, ancho=None, alto=None):
    token, _ = comun.resolver_clave("CLOUDFLARE_API_TOKEN")
    account_id, _ = comun.resolver_clave("CLOUDFLARE_ACCOUNT_ID")
    if len(prompt) > 2048:
        raise comun.ErrorGeneracion(
            f"El prompt tiene {len(prompt)} caracteres y Cloudflare flux-1-schnell admite máximo 2048. "
            "Usa --modo vistas para generar vistas individuales cortas."
        )
    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{modelo}"
    body = {"prompt": prompt, "steps": min(max(int(steps), 1), 8)}
    if seed is not None:
        body["seed"] = int(seed)
    if ancho and alto and "flux-1-schnell" not in modelo:
        body["width"] = int(ancho)
        body["height"] = int(alto)
    _st, data = comun.http_json(
        "POST", url, headers={"Authorization": f"Bearer {token}"}, payload=body, timeout=180
    )
    if not data.get("success", True):
        raise comun.ErrorAPI(f"Cloudflare devolvió error: {data.get('errors')}")
    res = data.get("result") or {}
    img_b64 = res.get("image")
    if not img_b64:
        raise comun.ErrorAPI("Cloudflare no devolvió 'result.image' en la respuesta.")
    raw = base64.b64decode(img_b64)
    return raw, "image/jpeg", {"steps": body["steps"], "seed": seed}


def _llamar_gemini(prompt, modelo, imagen_ref=None):
    api_key, _fuente, _nombre = comun.resolver_primera_clave(["GOOGLE_API_KEY", "GEMINI_API_KEY"])
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
    parts = [{"text": prompt}]
    if imagen_ref:
        mime, b64 = comun.archivo_a_base64(imagen_ref)
        parts.append({"inlineData": {"mimeType": mime, "data": b64}})
    body = {
        "contents": [{"parts": parts}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
    }
    _st, data = comun.http_json(
        "POST", url, headers={"x-goog-api-key": api_key}, payload=body, timeout=180
    )
    for cand in data.get("candidates") or []:
        content = cand.get("content") or {}
        for part in content.get("parts") or []:
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                raw = base64.b64decode(inline["data"])
                mime = inline.get("mimeType") or inline.get("mime_type") or "image/png"
                return raw, mime, {"model": modelo}
    raise comun.ErrorAPI("Gemini no devolvió ninguna parte con imagen (inlineData).")


def _llamar_fal(prompt, modelo, ancho=None, alto=None, seed=None, imagen_ref=None,
                extra=None, intervalo_poll=3, timeout_poll=300):
    fal_key, _ = comun.resolver_clave("FAL_KEY")
    hdrs = {"Authorization": f"Key {fal_key}"}
    body = {"prompt": prompt}
    if ancho and alto:
        body["image_size"] = {"width": int(ancho), "height": int(alto)}
    if seed is not None:
        body["seed"] = int(seed)
    if imagen_ref:
        body["image_url"] = imagen_ref if imagen_ref.startswith(("http://", "https://")) else comun.archivo_a_data_uri(imagen_ref)
    if extra:
        body.update(extra)

    url_cola = f"https://queue.fal.run/{modelo.lstrip('/')}"
    _st, submit = comun.http_json("POST", url_cola, headers=hdrs, payload=body, timeout=120)
    status_url = submit.get("status_url")
    response_url = submit.get("response_url")
    if not status_url or not response_url:
        # Algunos endpoints pueden responder directamente con images
        imgs = submit.get("images") or ([submit["image"]] if submit.get("image") else [])
        if imgs and imgs[0].get("url"):
            _s, ctype, raw = comun.http_bytes("GET", imgs[0]["url"], timeout=180)
            return raw, ctype, {"request_id": submit.get("request_id")}
        raise comun.ErrorAPI(f"Fal.ai no devolvió status_url/response_url: {submit}")

    inicio = time.monotonic()
    while True:
        _st, est = comun.http_json("GET", status_url, headers=hdrs, timeout=60)
        estado = (est.get("status") or "").upper()
        if estado == "COMPLETED":
            break
        if estado in ("FAILED", "ERROR", "CANCELLED"):
            raise comun.ErrorAPI(f"Trabajo de Fal.ai terminó con estado {estado}: {est}")
        if time.monotonic() - inicio > timeout_poll:
            raise comun.ErrorAPI(f"Tiempo de espera agotado ({timeout_poll}s) consultando Fal.ai.")
        time.sleep(intervalo_poll)

    _st, resultado = comun.http_json("GET", response_url, headers=hdrs, timeout=120)
    imgs = resultado.get("images") or ([resultado["image"]] if resultado.get("image") else [])
    if not imgs or not imgs[0].get("url"):
        raise comun.ErrorAPI(f"Fal.ai completó el trabajo pero no devolvió URL de imagen: {resultado}")
    _s, ctype, raw = comun.http_bytes("GET", imgs[0]["url"], timeout=180)
    return raw, ctype, {"request_id": submit.get("request_id"), "seed": resultado.get("seed")}


def _llamar_replicate(prompt, modelo, seed=None, imagen_ref=None, extra=None,
                      intervalo_poll=3, timeout_poll=300):
    token, _ = comun.resolver_clave("REPLICATE_API_TOKEN")
    hdrs = {"Authorization": f"Bearer {token}", "Prefer": "wait=60"}
    inp = {"prompt": prompt}
    if seed is not None:
        inp["seed"] = int(seed)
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

    _st, pred = comun.http_json("POST", url, headers=hdrs, payload=payload, timeout=90)
    inicio = time.monotonic()
    poll_hdrs = {"Authorization": f"Bearer {token}"}
    while pred.get("status") not in ("succeeded", "failed", "canceled"):
        get_url = (pred.get("urls") or {}).get("get")
        if not get_url:
            raise comun.ErrorAPI(f"Replicate no devolvió urls.get para polling: {pred}")
        if time.monotonic() - inicio > timeout_poll:
            raise comun.ErrorAPI(f"Tiempo de espera agotado ({timeout_poll}s) consultando Replicate.")
        time.sleep(intervalo_poll)
        _st, pred = comun.http_json("GET", get_url, headers=poll_hdrs, timeout=60)

    if pred.get("status") != "succeeded":
        raise comun.ErrorAPI(f"Replicate falló ({pred.get('status')}): {pred.get('error')}")
    output = pred.get("output")
    url_out = output[0] if isinstance(output, list) and output else output if isinstance(output, str) else None
    if not url_out:
        raise comun.ErrorAPI(f"Replicate no devolvió URL de imagen en output: {pred}")
    _s, ctype, raw = comun.http_bytes("GET", url_out, timeout=180)
    return raw, ctype, {"prediction_id": pred.get("id")}


def _llamar_pollinations(prompt, modelo, ancho=1024, alto=1024, seed=None, sin_clave=False):
    if len(prompt) > 1000:
        raise comun.ErrorGeneracion(
            f"El prompt tiene {len(prompt)} caracteres; Pollinations usa GET por URL (máx. recomendado 1000). "
            "Usa --modo vistas para prompts cortos."
        )
    key, _ = comun.resolver_clave("POLLINATIONS_API_KEY", obligatoria=False)
    if not key and not sin_clave:
        raise comun.ErrorGeneracion(
            "No hay POLLINATIONS_API_KEY configurada. Configúrala en herramientas/panel/panel.pyw "
            "o añade --sin-clave para intentar el modo básico sin clave."
        )
    params = {"model": modelo, "width": int(ancho), "height": int(alto), "nologo": "true"}
    if seed is not None:
        params["seed"] = int(seed)
    encoded = urllib.parse.quote(prompt, safe="")
    url = f"https://gen.pollinations.ai/image/{encoded}?{urllib.parse.urlencode(params)}"
    hdrs = {"Authorization": f"Bearer {key}"} if key else {}
    _st, ctype, raw = comun.http_bytes("GET", url, headers=hdrs, timeout=180)
    if not raw or "text/html" in (ctype or "").lower():
        raise comun.ErrorAPI(f"Pollinations no devolvió una imagen válida (Content-Type: {ctype}).")
    return raw, ctype, {"model": modelo, "width": ancho, "height": alto, "seed": seed}


def ejecutar_proveedor(proveedor, prompt, modelo, args):
    extra = json.loads(args.extra_json) if getattr(args, "extra_json", None) else None
    if proveedor == "cloudflare":
        return _llamar_cloudflare(prompt, modelo, steps=args.steps, seed=args.seed, ancho=args.ancho, alto=args.alto)
    if proveedor == "gemini":
        return _llamar_gemini(prompt, modelo, imagen_ref=args.imagen_ref)
    if proveedor == "fal":
        return _llamar_fal(prompt, modelo, ancho=args.ancho, alto=args.alto, seed=args.seed,
                           imagen_ref=args.imagen_ref, extra=extra, timeout_poll=args.timeout_poll)
    if proveedor == "replicate":
        return _llamar_replicate(prompt, modelo, seed=args.seed, imagen_ref=args.imagen_ref,
                                 extra=extra, timeout_poll=args.timeout_poll)
    if proveedor == "pollinations":
        return _llamar_pollinations(prompt, modelo, ancho=args.ancho, alto=args.alto,
                                    seed=args.seed, sin_clave=args.sin_clave)
    raise comun.ErrorGeneracion(f"Proveedor no soportado: {proveedor}")


# ------------------------------------------------------------------ Recolección de tareas desde proyecto
def _cargar_tareas_proyecto(proyecto_dir, proveedor, ref_filtro=None, modo=None):
    ref_dir = os.path.join(proyecto_dir, "04_referencias")
    registry = comun.leer_json(os.path.join(ref_dir, "registry.json"))
    spec = PROVEEDORES[proveedor]
    modo_efectivo = modo or spec["modo_recomendado"]
    prompts_md_path = os.path.join(ref_dir, "prompts_imagenes.md")
    prompts_grid = comun.extraer_prompts_imagenes(prompts_md_path) if os.path.isfile(prompts_md_path) else {}
    plan_path = os.path.join(ref_dir, "plan_grids.json")
    inv_path = os.path.join(ref_dir, "inventario.json")
    plan_grids = comun.leer_json(plan_path) if os.path.isfile(plan_path) else None
    inventario = comun.leer_json(inv_path) if os.path.isfile(inv_path) else None

    tareas = []
    for ref in registry.get("references", []):
        rid = ref.get("reference_id")
        gid = ref.get("grid_id")
        if ref_filtro and rid != ref_filtro and gid != ref_filtro:
            continue
        if not ref_filtro and ref.get("status") in ("REGISTERED", "VALIDATED"):
            continue
        esperado = ref.get("expected_file_name") or f"{rid}.jpg"
        if modo_efectivo == "vistas" and plan_grids:
            vistas = comun.construir_prompts_vistas_individuales(plan_grids, gid, inventario=inventario)
            for idx, v in enumerate(vistas, 1):
                destino = os.path.join(ref_dir, "imagenes", "vistas", rid, f"v{idx:02d}_{v['cell']}.jpg")
                tareas.append({
                    "reference_id": rid,
                    "grid_id": gid,
                    "cell": v["cell"],
                    "modo": "vistas",
                    "prompt": v["prompt"],
                    "destino": destino,
                    "existe": os.path.exists(destino),
                })
        else:
            prompt = prompts_grid.get(gid) or prompts_grid.get(rid)
            if not prompt:
                raise comun.ErrorGeneracion(
                    f"No se encontró prompt para {rid}/{gid} en {prompts_md_path}."
                )
            destino = os.path.join(ref_dir, "imagenes", esperado)
            tareas.append({
                "reference_id": rid,
                "grid_id": gid,
                "cell": None,
                "modo": "grid",
                "prompt": prompt,
                "destino": destino,
                "existe": os.path.exists(destino),
            })
    return tareas, modo_efectivo


# ------------------------------------------------------------------ Subcomandos CLI
def cmd_listar(args):
    salida = {}
    for pid, spec in PROVEEDORES.items():
        est = comun.estado_claves(spec["claves"], modo=spec["modo_claves"])
        salida[pid] = {
            "nombre": spec["nombre"],
            "pago": spec["pago"],
            "modelo_defecto": spec["modelo_defecto"],
            "max_prompt_chars": spec["max_prompt_chars"],
            "modo_recomendado": spec["modo_recomendado"],
            "claves_listas": est["ok"],
            "claves": est["claves"],
            "nota_costo": spec["nota_costo"],
        }
    if args.json:
        print(json.dumps(salida, ensure_ascii=False, indent=2))
        return 0
    print("Proveedores de IMAGEN (generacion-medios · BYOK)\n")
    for pid, info in salida.items():
        marca = "LISTA" if info["claves_listas"] else "FALTA CLAVE"
        costo = "PAGO/CREDITOS" if info["pago"] else "GRATIS/FAIR-USE"
        print(f"  {pid:14} [{marca:11}] [{costo:15}] modo={info['modo_recomendado']:6} {info['nombre']}")
        print(f"                 {info['nota_costo']}")
    return 0


def cmd_estimar(args):
    spec = PROVEEDORES[args.proveedor]
    modelo = args.modelo or spec["modelo_defecto"] or "PENDIENTE (--modelo requerido)"
    claves_est = comun.estado_claves(spec["claves"], modo=spec["modo_claves"])
    modo_efectivo = args.modo or spec["modo_recomendado"]
    if args.proyecto:
        tareas, modo_efectivo = _cargar_tareas_proyecto(args.proyecto, args.proveedor, ref_filtro=args.ref, modo=args.modo)
    else:
        prompt = args.prompt
        if args.prompt_archivo:
            with open(args.prompt_archivo, encoding="utf-8") as f:
                prompt = comun.extraer_bloque_codigo(f.read())
        if not prompt:
            raise comun.ErrorGeneracion("Indica --proyecto, --prompt o --prompt-archivo para estimar.")
        destino = args.salida or "salida.jpg"
        tareas = [{
            "reference_id": "MANUAL", "grid_id": None, "cell": None, "modo": modo_efectivo,
            "prompt": prompt, "destino": destino, "existe": os.path.exists(destino),
        }]

    limite = spec["max_prompt_chars"]
    alertas = []
    if not claves_est["ok"]:
        alertas.append(f"Faltan claves para {args.proveedor}: {spec['claves']}.")
    if spec["pago"]:
        alertas.append("Proveedor de pago o créditos: al ejecutar se exigirá --confirmo-costo.")

    items = []
    por_generar = 0
    for t in tareas:
        largo = len(t["prompt"])
        excede = limite is not None and largo > limite
        if excede:
            alertas.append(
                f"{t['reference_id']} ({t['cell'] or 'grid'}): prompt de {largo} chars excede el límite ({limite}) de {args.proveedor}."
            )
        if not t["existe"]:
            por_generar += 1
        items.append({
            "reference_id": t["reference_id"],
            "cell": t["cell"],
            "destino": t["destino"],
            "existe": t["existe"],
            "prompt_chars": largo,
            "excede_limite": excede,
        })

    estimacion = {"tipo": "DESCONOCIDO", "detalle": spec["nota_costo"]}
    if args.proveedor == "cloudflare":
        por_img = estimar_neurons_cloudflare(args.ancho, args.alto, args.steps)
        total = round(por_img * por_generar, 2)
        estimacion = {
            "tipo": "EST",
            "neurons_por_imagen": por_img,
            "neurons_total": total,
            "porcentaje_cuota_diaria": round((total / 10000.0) * 100.0, 2),
            "detalle": f"~{por_img} Neurons/imagen ({args.ancho}x{args.alto}, {args.steps} steps); total ~{total}/10.000 gratis diarios.",
        }

    resumen = {
        "proveedor": args.proveedor,
        "modelo": modelo,
        "modo": modo_efectivo,
        "claves_listas": claves_est["ok"],
        "total_items": len(items),
        "pendientes_de_generar": por_generar,
        "ya_existentes_protegidos": len(items) - por_generar,
        "estimacion_consumo": estimacion,
        "alertas": alertas,
        "items": items,
    }
    if args.json:
        print(json.dumps(resumen, ensure_ascii=False, indent=2))
        return 0
    print(f"Estimación IMAGEN · proveedor={args.proveedor} · modelo={modelo} · modo={modo_efectivo}")
    print(f"  Claves listas: {'SÍ' if claves_est['ok'] else 'NO'}")
    print(f"  Elementos: {len(items)} total · {por_generar} por generar · {len(items) - por_generar} ya existentes")
    print(f"  Consumo [{estimacion['tipo']}]: {estimacion['detalle']}")
    for a in alertas:
        print(f"  ⚠ {a}")
    return 0


def cmd_generar(args):
    spec = PROVEEDORES[args.proveedor]
    if not args.confirmo_privacidad:
        raise comun.ErrorGeneracion(
            "Falta --confirmo-privacidad. Recuerda revisar privacidad y anonimizar datos sensibles antes de enviar prompts (AGENTS.md §5)."
        )
    if spec["pago"] and not args.confirmo_costo:
        raise comun.ErrorGeneracion(
            f"El proveedor '{args.proveedor}' consume créditos/facturación. Ejecuta primero 'estimar' "
            "y añade --confirmo-costo tras la aprobación explícita del usuario (AGENTS.md §4)."
        )
    modelo = _resolver_modelo(args.proveedor, args.modelo)

    if args.proyecto:
        tareas, modo_efectivo = _cargar_tareas_proyecto(args.proyecto, args.proveedor, ref_filtro=args.ref, modo=args.modo)
        ruta_log = os.path.join(args.proyecto, "04_referencias", "generacion_log.json")
    else:
        prompt = args.prompt
        if args.prompt_archivo:
            with open(args.prompt_archivo, encoding="utf-8") as f:
                prompt = comun.extraer_bloque_codigo(f.read())
        if not prompt or not args.salida:
            raise comun.ErrorGeneracion("En modo directo debes indicar --prompt (o --prompt-archivo) y --salida.")
        modo_efectivo = args.modo or spec["modo_recomendado"]
        tareas = [{
            "reference_id": "MANUAL", "grid_id": None, "cell": None, "modo": modo_efectivo,
            "prompt": prompt, "destino": args.salida, "existe": os.path.exists(args.salida),
        }]
        ruta_log = None

    resultados = []
    for t in tareas:
        destino = t["destino"]
        if os.path.exists(destino) and not args.sobrescribir:
            resultados.append({"reference_id": t["reference_id"], "destino": destino, "estado": "OMITIDO_EXISTE"})
            continue
        raw, ctype, meta = ejecutar_proveedor(args.proveedor, t["prompt"], modelo, args)
        comun.guardar_bytes(raw, destino, sobrescribir=args.sobrescribir)
        med = comun.verificar_ffprobe(destino)
        entrada = {
            "tipo": "imagen",
            "reference_id": t["reference_id"],
            "grid_id": t["grid_id"],
            "cell": t["cell"],
            "modo": modo_efectivo,
            "proveedor": args.proveedor,
            "modelo": modelo,
            "archivo": destino,
            "content_type": ctype,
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
            dims = f"{med.get('width')}x{med.get('height')}" if med.get("ok") else med.get("error", "")
            print(f"[{r['estado']}] {r['reference_id']} → {r['archivo'] if 'archivo' in r else r['destino']} {dims}")
        print("\nNota: las imágenes generadas son contenido generado con IA (AGENTS.md §5).")
    return 0


def cmd_montar_hoja(args):
    """Ensambla vistas individuales en una hoja de contactos usando FFmpeg (filtro tile)."""
    comun.comprobar_destino_disponible(args.salida, sobrescribir=args.sobrescribir)
    if not os.path.isdir(args.carpeta):
        raise comun.ErrorGeneracion(f"No existe la carpeta de vistas: {args.carpeta}")
    archivos = sorted(
        os.path.join(args.carpeta, f) for f in os.listdir(args.carpeta)
        if os.path.splitext(f)[1].lower() in EXTS_IMAGEN
    )
    if not archivos:
        raise comun.ErrorGeneracion(f"No hay imágenes (.png/.jpg/.webp) en {args.carpeta}")

    cols = max(1, int(args.cols))
    rows = max(1, math.ceil(len(archivos) / cols))
    lado = max(64, int(args.lado))
    os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)

    cmd = ["ffmpeg", "-y" if args.sobrescribir else "-n", "-hide_banner", "-loglevel", "error"]
    for a in archivos:
        cmd += ["-i", a]
    filtros = []
    etiquetas = []
    for i in range(len(archivos)):
        filtros.append(
            f"[{i}:v]scale={lado}:{lado}:force_original_aspect_ratio=decrease,"
            f"pad={lado}:{lado}:(ow-iw)/2:(oh-ih)/2:color={args.fondo},setsar=1[v{i}]"
        )
        etiquetas.append(f"[v{i}]")
    filtros.append(f"{''.join(etiquetas)}concat=n={len(archivos)}:v=1:a=0,tile={cols}x{rows}:padding=8:margin=8:color={args.fondo}[out]")
    cmd += ["-filter_complex", ";".join(filtros), "-map", "[out]", "-frames:v", "1", args.salida]

    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=120, creationflags=comun.SIN_VENTANA)
    if r.returncode != 0:
        raise comun.ErrorGeneracion(f"FFmpeg falló montando la hoja: {r.stderr.strip()}")
    med = comun.verificar_ffprobe(args.salida)
    info = {
        "archivo": args.salida,
        "vistas_usadas": len(archivos),
        "layout": f"{cols}x{rows}",
        "verificacion_ffprobe": med,
    }
    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print(f"[OK] Hoja montada ({len(archivos)} vistas, {cols}x{rows}) → {args.salida} [{med.get('width')}x{med.get('height')}]")
    return 0


def construir_parser():
    p = argparse.ArgumentParser(description="Generación de imágenes de referencia por API (BYOK).")
    sub = p.add_subparsers(dest="comando", required=True)

    p_lis = sub.add_parser("listar", help="Lista proveedores, claves y modos.")
    p_lis.add_argument("--json", action="store_true")
    p_lis.set_defaults(func=cmd_listar)

    for nombre, fn in (("estimar", cmd_estimar), ("generar", cmd_generar)):
        sp = sub.add_parser(nombre, help=f"{nombre.capitalize()} generación de imágenes.")
        sp.add_argument("--proveedor", required=True, choices=sorted(PROVEEDORES))
        sp.add_argument("--modelo", default=None)
        sp.add_argument("--proyecto", default=None, help="Carpeta runtimeVideosProjects/rtvp_<slug>")
        sp.add_argument("--ref", default=None, help="Filtrar por REFERENCE_### o GRID_###")
        sp.add_argument("--modo", choices=["grid", "vistas"], default=None)
        sp.add_argument("--prompt", default=None)
        sp.add_argument("--prompt-archivo", default=None)
        sp.add_argument("--salida", default=None)
        sp.add_argument("--imagen-ref", default=None, help="Imagen de entrada opcional (si el modelo lo admite)")
        sp.add_argument("--steps", type=int, default=4)
        sp.add_argument("--ancho", type=int, default=1024)
        sp.add_argument("--alto", type=int, default=1024)
        sp.add_argument("--seed", type=int, default=None)
        sp.add_argument("--extra-json", default=None, help="JSON extra para Fal/Replicate")
        sp.add_argument("--sin-clave", action="store_true", help="Solo Pollinations: intentar fair-use sin clave")
        sp.add_argument("--sobrescribir", action="store_true")
        sp.add_argument("--timeout-poll", type=int, default=300)
        sp.add_argument("--json", action="store_true")
        if nombre == "generar":
            sp.add_argument("--confirmo-privacidad", action="store_true")
            sp.add_argument("--confirmo-costo", action="store_true")
        sp.set_defaults(func=fn)

    p_m = sub.add_parser("montar-hoja", help="Une vistas individuales en una hoja de contactos con FFmpeg.")
    p_m.add_argument("--carpeta", required=True)
    p_m.add_argument("--salida", required=True)
    p_m.add_argument("--cols", type=int, default=4)
    p_m.add_argument("--lado", type=int, default=512)
    p_m.add_argument("--fondo", default="0x202020")
    p_m.add_argument("--sobrescribir", action="store_true")
    p_m.add_argument("--json", action="store_true")
    p_m.set_defaults(func=cmd_montar_hoja)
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
