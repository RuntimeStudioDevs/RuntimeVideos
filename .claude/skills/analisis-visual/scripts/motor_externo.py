#!/usr/bin/env python3
"""Motores externos de la ficha común (skill analisis-visual). Solo biblioteca estándar.

Todos los motores reciben el MISMO prompt (generado desde el esquema de la ficha) y su respuesta
se fusiona en la ficha pre-rellenada por preparar_referencia.py, se valida y se guarda aparte:

  prompt   → escribe el prompt para pegarlo a mano en Gemini u otra IA (motor GEMINI_MANUAL)
  importar → fusiona y valida una respuesta JSON pegada por el usuario (GEMINI_MANUAL)
  gemini   → llama a la Gemini API (generateContent; video por File API o hojas de contactos)
  groq     → llama a la Groq API (chat/completions; máximo 3 imágenes: hojas de contactos)

Datos de cada API: banco-skills/propios/limites-de-modelos-de-analisis.md (verificado 2026-12-10).
Las claves (GOOGLE_API_KEY o GEMINI_API_KEY; GROQ_API_KEY) se leen en este orden: Administrador de
credenciales de Windows, configuracion/claves.json cifrado con DPAPI (ambos los escribe el panel
herramientas/panel/panel.pyw) y variable de entorno. Nunca se escriben ni se imprimen. Las llamadas exigen --confirmo-privacidad: el agente debe haber
recordado al usuario la cuenta corporativa y la anonimización antes de enviar nada.

Uso:
  python -I motor_externo.py prompt   --dest <00_referencia> --vref VREF_001
  python -I motor_externo.py importar --dest <00_referencia> --vref VREF_001 --respuesta pegada.json
  python -I motor_externo.py gemini   --dest <00_referencia> --vref VREF_001 --modelo <id> --confirmo-privacidad [--video] [--fps 2]
  python -I motor_externo.py groq     --dest <00_referencia> --vref VREF_001 --modelo <id> --confirmo-privacidad
"""
import argparse
import base64
import copy
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True  # no dejar __pycache__ en la skill
sys.path.insert(0, HERE)
import ficha_lib as fl  # noqa: E402

GEMINI_BASE = "https://generativelanguage.googleapis.com"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MAX_IMAGES = 3
ENGINE = {"importar": "GEMINI_MANUAL", "gemini": "GEMINI_API", "groq": "GROQ_API"}


# ------------------------------------------------------------------ prompt
def build_prompt(sheet, prep, schema):
    is_video = sheet["media_type"] == "VIDEO"
    L = [
        "You are a visual and audiovisual analyst. Fill in a FIXED analysis sheet for one reference "
        f"({'video' if is_video else 'image'}). Every reference is analysed with exactly the same fields and "
        "scales, so follow the allowed values strictly.",
        "",
        "Rules:",
        "- Reply with ONE JSON object only (no markdown, no comments).",
        "- Top-level keys: the section names below plus \"confidence\". Each field is an object "
        "{\"value\": ..., \"evidence\": \"OBS|INF|EST\", \"note\": \"short justification\"}.",
        "- OBS = directly visible/audible; INF = reasoned inference (say the clue in note); EST = numeric estimate.",
        "- If something cannot be determined, use value \"DESCONOCIDO\" with evidence \"NONE\". Never guess.",
        "- If a field does not apply (e.g. audio in a still image), use \"NO_APLICA\" with evidence \"NONE\".",
        "- Do not identify real people (describe appearance only). Do not name brands, logos, songs or artists: describe them generically.",
        "- Narrative fields describe STRUCTURE abstractly (hook type, beats, arc); do not retell the plot or quote dialogue.",
        "- Fields marked [AUTO] are already measured by software: copy the given value unchanged.",
        "- confidence = {\"overall\": \"HIGH|MEDIUM|LOW\", \"limitations\": [\"...\"]}.",
        "",
        "Measured data (software, trust these numbers):",
        json.dumps({"technical": sheet["technical"], "measured": sheet["measured"]}, ensure_ascii=False),
    ]
    if is_video and prep.get("shots"):
        L += ["", "Shots detected (start-end seconds); contact sheets show one frame per shot, left to right, top to bottom:"]
        L += [f"  shot {s['shot']}: {s['start']}-{s['end']}" for s in prep["shots"]]
    sp = sheet.get("speech") or {}
    if sp.get("segments"):
        L += ["", f"Speech/lyrics transcript (automatic, Whisper, language {sp.get('language')}; may contain errors):"]
        L += [f"  [{s['start']}-{s['end']}] {s['text']}" for s in sp["segments"]]
    elif is_video:
        L += ["", f"Speech transcript status: {sp.get('status')}."]
    L += ["", "Sections and fields (allowed values):"]
    for sname, sec in fl.sections(schema):
        L.append(f"\n\"{sname}\" — {sec['title']}:")
        for fname, spec in sec["properties"].items():
            k = spec["x-kind"]
            auto = sheet[sname][fname] if spec.get("x-auto") else None
            if auto and auto["evidence"] == "MED":
                desc = f"[AUTO] use exactly {json.dumps(auto['value'])}"
            elif k == "enum":
                desc = "one of " + "|".join(spec["x-values"])
            elif k == "enum_list":
                desc = "array of " + "|".join(spec["x-values"])
            elif k == "text":
                desc = "string"
            elif k == "text_list":
                desc = "array of strings"
            elif k == "number":
                desc = "number"
            elif k == "palette":
                desc = "array of {\"hex\":\"#RRGGBB\",\"role\":\"DOMINANT|SECONDARY|ACCENT\",\"share_pct\":number|null}"
            elif k == "timed_text":
                desc = "array of {\"start\":s,\"end\":s,\"text\":\"...\"} (text read on screen; no brands)"
            elif k == "beats":
                desc = "array of {\"start\":s,\"end\":s,\"function\":\"HOOK|SETUP|ESCALATION|TWIST|CLIMAX|PAYOFF|RESOLUTION|CTA|LOOP_POINT\",\"description\":\"abstract\"}"
            if spec.get("x-video-only") and not is_video:
                desc = "\"NO_APLICA\" (still image)"
            L.append(f"  - {fname} ({spec['title']}): {desc}")
    return "\n".join(L)


# ------------------------------------------------------------------ fusión
def parse_json_text(text):
    t = text.strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", t, re.S)
    if m:
        t = m.group(1).strip()
    start, end = t.find("{"), t.rfind("}")
    if start < 0 or end < 0:
        raise ValueError("La respuesta no contiene un objeto JSON")
    return json.loads(t[start:end + 1])


def merge(base, answer, schema, engine, model):
    sheet = copy.deepcopy(base)
    kept = []
    for sname, fname, spec in fl.fields(schema):
        got = (answer.get(sname) or {}).get(fname)
        if got is None:
            continue
        cur = sheet[sname][fname]
        if spec.get("x-auto") and cur["evidence"] == "MED":
            if isinstance(got, dict) and got.get("value") != cur["value"]:
                kept.append(f"{sname}.{fname}: el motor dijo {got.get('value')!r}; se mantiene la medición {cur['value']!r}")
            continue
        if cur.get("evidence") == "MED" and cur["value"] == fl.NOT_APPLICABLE:
            continue  # p. ej. audio de un video sin pista de audio
        if isinstance(got, dict) and "value" in got:
            field = {"value": got["value"], "evidence": got.get("evidence", "NONE")}
            if got.get("note"):
                field["note"] = str(got["note"])
            if field["value"] in fl.SPECIAL:
                field["evidence"] = "NONE"
            sheet[sname][fname] = field
    conf = answer.get("confidence")
    if isinstance(conf, dict):
        sheet["confidence"] = {"overall": conf.get("overall", "LOW"), "limitations": list(conf.get("limitations") or [])}
    sheet["confidence"]["limitations"] += [f"Conflicto con medición: {k}" for k in kept]
    sheet["engine"] = engine
    sheet["engine_model"] = model
    return sheet


def save_result(dest, vref, engine, sheet, raw, schema):
    tag = engine.lower()
    raw_path = os.path.join(dest, "respuestas", f"{vref}.{tag}.raw.txt")
    os.makedirs(os.path.dirname(raw_path), exist_ok=True)
    with open(raw_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(raw)
    errs = fl.validate(sheet, schema)
    out = os.path.join(dest, "fichas", f"{vref}.{tag}.json")
    if errs:
        bad = out.replace(".json", ".INVALIDA.json")
        fl.write_json(bad, sheet)
        print(json.dumps({"ok": False, "raw": raw_path, "invalid_sheet": bad, "errors": errs[:30]}, ensure_ascii=False, indent=2))
        sys.exit(2)
    fl.write_json(out, sheet)
    print(json.dumps({"ok": True, "sheet": out, "raw": raw_path, "engine": engine, "model": sheet["engine_model"]}, ensure_ascii=False, indent=2))


# ------------------------------------------------------------------ HTTP
def http(method, url, headers, body=None, want_headers=False, timeout=300):
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
            return (data, dict(r.headers)) if want_headers else data
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:800]
        sys.exit(f"Error HTTP {e.code} de la API: {detail}")
    except urllib.error.URLError as e:
        sys.exit(f"No se pudo conectar con la API: {e.reason}")


def b64(path):
    with open(path, "rb") as fh:
        return base64.b64encode(fh.read()).decode("ascii")


def mime(path):
    return mimetypes.guess_type(path)[0] or "application/octet-stream"


def key_from_env(names):
    """Clave API: credenciales de Windows → JSON cifrado → variable de entorno (herramientas/panel)."""
    raiz = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
    try:
        sys.path.insert(0, os.path.join(raiz, "herramientas", "panel"))
        import credenciales  # noqa: E402
        valor, _fuente, _nombre = credenciales.resolver_primera(names)
    except ImportError:
        valor = next((os.environ[n] for n in names if os.environ.get(n)), None)
    if valor:
        return valor
    sys.exit(f"Falta la clave {' o '.join(names)}: guárdala con el panel (herramientas/panel/panel.pyw) o en una "
             "variable de entorno, nunca en archivos del proyecto. Sin clave, usa otro motor (Claude solo o "
             "Gemini manual).")


def gemini_upload(path, key):
    size = os.path.getsize(path)
    _, h = http("POST", f"{GEMINI_BASE}/upload/v1beta/files", {
        "x-goog-api-key": key, "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
        "X-Goog-Upload-Header-Content-Length": str(size), "X-Goog-Upload-Header-Content-Type": mime(path),
        "Content-Type": "application/json"},
        json.dumps({"file": {"display_name": os.path.basename(path)}}).encode(), want_headers=True)
    upload_url = {k.lower(): v for k, v in h.items()}.get("x-goog-upload-url")
    if not upload_url:
        sys.exit("La File API no devolvió x-goog-upload-url")
    with open(path, "rb") as fh:
        data = fh.read()
    info = json.loads(http("POST", upload_url, {"Content-Length": str(size), "X-Goog-Upload-Offset": "0",
                                                "X-Goog-Upload-Command": "upload, finalize"}, data))
    f = info.get("file", info)
    # Estados tras la subida: DESCONOCIDO en la doc consultada. Se espera mientras diga PROCESSING.
    for _ in range(60):
        if f.get("state") not in ("PROCESSING", "STATE_PROCESSING"):
            break
        time.sleep(3)
        f = json.loads(http("GET", f"{GEMINI_BASE}/v1beta/{f['name']}", {"x-goog-api-key": key}))
    if f.get("state") in ("FAILED", "STATE_FAILED"):
        sys.exit("La File API marcó el video como fallido")
    return f["uri"], f.get("mimeType", mime(path))


def call_gemini(a, prompt, prep, dest):
    key = key_from_env(["GOOGLE_API_KEY", "GEMINI_API_KEY"])
    parts = []
    if a.video:
        if prep["type"] != "VIDEO":
            sys.exit("--video solo aplica a referencias de video")
        uri, mt = gemini_upload(os.path.join(dest, prep["copy_path"]), key)
        part = {"fileData": {"fileUri": uri, "mimeType": mt}}
        if a.fps:
            part["videoMetadata"] = {"fps": a.fps}
        parts.append(part)
    for p in prep["engine_images"]:
        full = os.path.join(dest, p)
        parts.append({"inlineData": {"mimeType": mime(full), "data": b64(full)}})
    parts.append({"text": prompt})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
    raw = http("POST", f"{GEMINI_BASE}/v1beta/models/{a.modelo}:generateContent",
               {"x-goog-api-key": key, "Content-Type": "application/json"}, json.dumps(body).encode()).decode("utf-8")
    data = json.loads(raw)
    try:
        text = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
    except (KeyError, IndexError):
        sys.exit("Respuesta de Gemini sin contenido: " + raw[:600])
    return text, raw


def call_groq(a, prompt, prep, dest):
    key = key_from_env(["GROQ_API_KEY"])
    imgs = prep["engine_images"][:GROQ_MAX_IMAGES]
    content = [{"type": "text", "text": prompt}]
    for p in imgs:
        full = os.path.join(dest, p)
        content.append({"type": "image_url", "image_url": {"url": f"data:{mime(full)};base64,{b64(full)}"}})
    body = {"model": a.modelo, "temperature": 0, "response_format": {"type": "json_object"},
            "messages": [{"role": "user", "content": content}]}
    raw = http("POST", GROQ_URL, {"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
               json.dumps(body).encode()).decode("utf-8")
    data = json.loads(raw)
    try:
        text = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError):
        sys.exit("Respuesta de Groq sin contenido: " + raw[:600])
    return text, raw, len(prep["engine_images"]) - len(imgs)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["prompt", "importar", "gemini", "groq"])
    ap.add_argument("--dest", required=True)
    ap.add_argument("--vref", required=True)
    ap.add_argument("--modelo")
    ap.add_argument("--respuesta")
    ap.add_argument("--video", action="store_true", help="Gemini: enviar el video completo (File API) además de las hojas")
    ap.add_argument("--fps", type=float)
    ap.add_argument("--confirmo-privacidad", action="store_true")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    dest = os.path.abspath(a.dest)
    schema = fl.load_schema()
    base = fl.load_json(os.path.join(dest, "fichas", f"{a.vref}.json"))
    prep = fl.load_json(os.path.join(dest, "preparacion", f"{a.vref}.json"))
    prompt = build_prompt(base, prep, schema)

    if a.accion == "prompt":
        out = os.path.join(dest, "prompts", f"{a.vref}.prompt.txt")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(prompt)
        print(json.dumps({"prompt": out, "adjuntar": prep["engine_images"] + ([prep["copy_path"]] if prep["type"] == "VIDEO" else [])},
                         ensure_ascii=False, indent=2))
        return
    if a.accion == "importar":
        if not a.respuesta:
            sys.exit("Falta --respuesta <archivo con la respuesta pegada>")
        with open(a.respuesta, encoding="utf-8") as fh:
            raw = fh.read()
        sheet = merge(base, parse_json_text(raw), schema, ENGINE["importar"], a.modelo)
        save_result(dest, a.vref, ENGINE["importar"], sheet, raw, schema)
        return
    if not a.modelo:
        sys.exit("Falta --modelo: elige uno de banco-skills/propios/limites-de-modelos-de-analisis.md")
    if not a.confirmo_privacidad:
        sys.exit("Falta --confirmo-privacidad: da antes el aviso corporativo de AGENTS.md §5 (una línea) y vuelve a ejecutar con la opción.")
    skipped = 0
    if a.accion == "gemini":
        text, raw = call_gemini(a, prompt, prep, dest)
    else:
        text, raw, skipped = call_groq(a, prompt, prep, dest)
    sheet = merge(base, parse_json_text(text), schema, ENGINE[a.accion], a.modelo)
    if skipped:
        sheet["confidence"]["limitations"].append(f"Groq admite {GROQ_MAX_IMAGES} imágenes: {skipped} hojas de contactos no se enviaron.")
    save_result(dest, a.vref, ENGINE[a.accion], sheet, raw, schema)


if __name__ == "__main__":
    main()
