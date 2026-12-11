"""Generación de imágenes por lotes en Gemini web (Edge + Playwright), sin gastar tokens de IA.

Flujo: cola JSON -> varias pestañas generan en paralelo -> un hilo guardador renombra, mueve y
verifica cada imagen -> registro JSONL. Si se corta, se vuelve a lanzar y retoma lo pendiente.

Requisitos: Edge abierto con el perfil dedicado y sesión iniciada por el usuario:
  msedge.exe --remote-debugging-port=9333 --user-data-dir=%LOCALAPPDATA%\\RuntimeVideos\\edge_gemini

Comandos:
  cola     --proyecto P [--referencia IMG] [--hojas BOARD_CHAR_01,...] [--celdas C02,C03] [--excluir BOARD_CHAR_01_C01]
           Crea P/04_referencias/cola_gemini.json desde prompts_boards.md (no sobrescribe sin --rehacer).
  ejecutar --proyecto P [--pestanas 2] [--max N] [--timeout 300] [--cuenta 1]
           Procesa los trabajos PENDIENTE/ERROR. Nunca sobrescribe: si el destino existe, añade _v2, _v3…
  estado   --proyecto P
"""
import argparse, base64, io, json, os, queue, re, subprocess, sys, threading, time
from datetime import datetime

PUERTO = "9333"
CUENTA = "0"  # índice de la cuenta de Google en Gemini (/u/<n>/); se fija con --cuenta
EDITOR = "div.ql-editor[contenteditable=true]"
# Proporción por hoja: la de la maestra (3:4) para cuerpo entero, 1:1 para cabeza y detalles.
RATIO = {"BOARD_CHAR_01": "3:4", "BOARD_CHAR_02": "1:1", "BOARD_CHAR_03": "1:1", "BOARD_CHAR_04": "3:4", "BOARD_CHAR_05": "3:4"}
# Nombres de botones en varias variantes de idioma de Gemini (es-ES, es-419, en)
HERRAMIENTAS = re.compile(r"^(Subidas|Cargas) y herramientas|^Upload.*tools|^Tools", re.I)
CREAR_IMAGEN = re.compile(r"^(Crear imagen|Create image)", re.I)
SUBIR_TXT = re.compile(r"^(Subir archivos|Upload files)", re.I)  # aparece duplicado: la copia pulsable es la última
DESCARGAR = re.compile(r"(Descargar imagen (a|en) tamaño completo|Download full.size)", re.I)
ENVIAR = re.compile(r"^(Enviar mensaje|Send message)", re.I)
ERRORES_GEMINI = ["encountered an error", "encontré un error", "se produjo un error", "me está costando", "me esta costando", "puedo ayudarte con otra cosa", "having a hard time", "help with something else",
                  "no puedo crear", "no puedo generar", "can't create", "can't generate", "límite", "limit", "inténtalo más tarde", "try again later"]

def ahora(): return datetime.now().astimezone().isoformat(timespec="seconds")
def rutas(p):
    r = os.path.join(p, "04_referencias")
    return r, os.path.join(r, "cola_gemini.json"), os.path.join(r, "registro_gemini.jsonl")
def leer(f): return json.load(io.open(f, encoding="utf-8"))
def escribir(f, d):
    tmp = f + ".tmp"; json.dump(d, io.open(tmp, "w", encoding="utf-8"), indent=2, ensure_ascii=False); os.replace(tmp, f)

# ---------------------------------------------------------------- cola
def cmd_cola(a):
    ref_dir, fcola, _ = rutas(a.proyecto)
    if os.path.exists(fcola) and not a.rehacer: sys.exit(f"Ya existe {fcola}. Usa --rehacer para regenerarla.")
    md = io.open(os.path.join(ref_dir, "prompts_boards.md"), encoding="utf-8").read()
    hojas = set(a.hojas.split(",")) if a.hojas else None
    celdas = set(a.celdas.split(",")) if a.celdas else None
    excluir = set(a.excluir.split(",")) if a.excluir else set()
    trabajos = []
    for h in re.finditer(r"^## (BOARD_CHAR_\d\d)", md, re.M):
        hid = h.group(1)
        if hojas and hid not in hojas: continue
        s = h.end(); e = md.find("\n## BOARD", s); seg = md[s:(e if e > 0 else len(md))]
        vistas = seg[:seg.index("### Modo hoja")]
        for m in re.finditer(r"\*\*(C\d\d) · ([^*]+)\*\*\n\n```text\n(.*?)```", vistas, re.S):
            cid = m.group(1)
            if celdas and cid not in celdas: continue
            if f"{hid}_{cid}" in excluir: continue
            trabajos.append({"id": f"{hid}_{cid}", "hoja": hid, "celda": cid, "titulo": m.group(2).strip(),
                "ratio": RATIO.get(hid, "3:4"), "prompt": m.group(3).strip(),
                "referencia": os.path.abspath(a.referencia) if a.referencia else None,
                "destino": os.path.join("04_referencias", hid, cid), "estado": "PENDIENTE", "intentos": 0})
    if a.referencia and not os.path.isfile(a.referencia): sys.exit(f"No existe la referencia {a.referencia}")
    escribir(fcola, {"creada": ahora(), "fuente": "04_referencias/prompts_boards.md", "trabajos": trabajos})
    print(f"cola: {len(trabajos)} trabajos -> {fcola}")

# ---------------------------------------------------------------- guardador (hilo, sin navegador)
def dims(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f],
                       capture_output=True, text=True).stdout.strip().split(",")
    return (int(o[0]), int(o[1])) if len(o) == 2 and o[0].isdigit() else (0, 0)

def guardador(proyecto, entrada, cola, lock, freg):
    while True:
        item = entrada.get()
        if item is None: return
        t, datos = item
        ext = ".png" if datos[:8] == b"\x89PNG\r\n\x1a\n" else ".jpg" if datos[:3] == b"\xff\xd8\xff" else ".webp" if datos[8:12] == b"WEBP" else ".bin"
        base = os.path.join(proyecto, t["destino"]); os.makedirs(os.path.dirname(base), exist_ok=True)
        dest, n = base + ext, 1
        while os.path.exists(dest): n += 1; dest = f"{base}_v{n}{ext}"
        io.open(dest + ".part", "wb").write(datos); os.replace(dest + ".part", dest)
        w, h = dims(dest); rw, rh = map(int, t["ratio"].split(":"))
        ok_ratio = h > 0 and abs(w / h - rw / rh) <= 0.02
        rel = os.path.relpath(dest, proyecto).replace("\\", "/")
        with lock:
            t.update({"estado": "GUARDADA", "archivo": rel, "ancho": w, "alto": h, "ratio_ok": ok_ratio, "guardada": ahora()})
            escribir(cola["_f"], {k: v for k, v in cola.items() if k != "_f"})
            io.open(freg, "a", encoding="utf-8").write(json.dumps({"t": ahora(), "id": t["id"], "archivo": rel, "w": w, "h": h, "ratio_ok": ok_ratio}, ensure_ascii=False) + "\n")
        print(f"  [guardada] {t['id']} -> {rel} {w}x{h}" + ("" if ok_ratio else f"  AVISO: no es {t['ratio']}"), flush=True)

# ---------------------------------------------------------------- navegador
IMGS = r"""() => [...document.querySelectorAll('model-response img')].filter(i=>i.complete && i.naturalWidth>=400).map(i=>i.src)"""
BYTES = r"""async (src) => {
  const img = [...document.querySelectorAll('model-response img')].find(i => i.src === src);
  try { const b = await (await fetch(src)).arrayBuffer(); let s=''; const u=new Uint8Array(b);
        for (let i=0;i<u.length;i+=32768) s+=String.fromCharCode.apply(null,u.subarray(i,i+32768)); return btoa(s); }
  catch (e) { const c=document.createElement('canvas'); c.width=img.naturalWidth; c.height=img.naturalHeight;
        c.getContext('2d').drawImage(img,0,0); return c.toDataURL('image/png').split(',')[1]; } }"""

def menu(pg, boton, opcion, rol="menuitemradio"):
    pg.get_by_role("button", name=boton).first.click(); pg.wait_for_timeout(600)
    pg.get_by_role(rol, name=opcion, exact=True).first.click(); pg.wait_for_timeout(500)

def enviar(pg, t):
    pg.goto(f"https://gemini.google.com/u/{CUENTA}/app"); pg.wait_for_selector(EDITOR, timeout=30000); pg.wait_for_timeout(1500)
    # Primero la referencia: en algunas cuentas, con «Crear imagen» activo el menú ya no ofrece «Subir archivos».
    if t.get("referencia"):
        pg.get_by_role("button", name=HERRAMIENTAS).first.click(); pg.wait_for_timeout(700)
        with pg.expect_file_chooser(timeout=15000) as fc:
            pg.get_by_role("menuitem", name=SUBIR_TXT).last.click()
        fc.value.set_files(t["referencia"]); pg.wait_for_timeout(4000)
    pg.get_by_role("button", name=HERRAMIENTAS).first.click(); pg.wait_for_timeout(700)
    pg.get_by_role("menuitemcheckbox", name=CREAR_IMAGEN).first.click(); pg.wait_for_timeout(1000)
    antes = set(pg.evaluate(IMGS))
    ed = pg.locator(EDITOR); ed.click(); ed.fill(t["prompt"]); pg.wait_for_timeout(800); ed.click()
    menu(pg, "Relación de aspecto", t["ratio"]); ed.click()
    menu(pg, "Formato", "Imagen"); ed.click()
    pg.get_by_role("button", name=ENVIAR).first.click()
    return antes

DESCARGAS = None  # carpeta temporal donde Edge deja las descargas (se fija en cmd_ejecutar)

def descargar_completa(pg, src):
    """Pulsa «Descargar imagen a tamaño completo» y devuelve los bytes del archivo; None si no llega en 90 s."""
    if not DESCARGAS: return None
    try:
        img = pg.locator("model-response img").last
        img.hover(); pg.wait_for_timeout(800)
        antes = set(os.listdir(DESCARGAS))
        pg.get_by_role("button", name=DESCARGAR).last.click(timeout=10000)
        fin = time.time() + 90
        while time.time() < fin:
            pg.wait_for_timeout(1000)
            nuevos = [x for x in set(os.listdir(DESCARGAS)) - antes if not x.endswith((".crdownload", ".tmp"))]
            if nuevos:
                ruta = os.path.join(DESCARGAS, nuevos[0]); pg.wait_for_timeout(1000)
                datos = io.open(ruta, "rb").read(); os.remove(ruta); return datos
    except Exception as e:
        print(f"  (descarga completa no disponible: {str(e).splitlines()[0][:80]}; uso la copia de la página)", flush=True)
    return None

def revisar(pg, antes):
    """None = sigue generando; bytes = lista; str = error de Gemini."""
    nuevas = [s for s in pg.evaluate(IMGS) if s not in antes]
    if nuevas:
        pg.wait_for_timeout(2500)
        completa = descargar_completa(pg, nuevas[-1])
        return completa if completa else base64.b64decode(pg.evaluate(BYTES, nuevas[-1]))
    if pg.locator("model-response").count():
        txt = pg.locator("model-response").last.inner_text().lower()
        if len(txt) > 20 and any(k in txt for k in ERRORES_GEMINI) and not pg.get_by_role("button", name=re.compile("Detener|Stop")).count():
            return txt[:200]
    return None

def cmd_ejecutar(a):
    global CUENTA; CUENTA = str(a.cuenta)
    from playwright.sync_api import sync_playwright
    _, fcola, freg = rutas(a.proyecto)
    cola = leer(fcola); cola["_f"] = fcola
    pend = [t for t in cola["trabajos"] if t["estado"] in ("PENDIENTE", "ERROR", "ENVIADA")]
    if a.max: pend = pend[:a.max]
    print(f"pendientes: {len(pend)} | pestañas: {a.pestanas}", flush=True)
    if not pend: return
    lock = threading.Lock(); entrada = queue.Queue()
    hilo = threading.Thread(target=guardador, args=(a.proyecto, entrada, cola, lock, freg), daemon=True); hilo.start()
    def marcar(t, **kw):
        with lock: t.update(kw); escribir(fcola, {k: v for k, v in cola.items() if k != "_f"})
    with sync_playwright() as p:
        br = p.chromium.connect_over_cdp(f"http://127.0.0.1:{PUERTO}"); ctx = br.contexts[0]
        global DESCARGAS
        DESCARGAS = os.path.join(os.path.abspath(a.proyecto), "04_referencias", "_descargas_tmp"); os.makedirs(DESCARGAS, exist_ok=True)
        br.new_browser_cdp_session().send("Browser.setDownloadBehavior", {"behavior": "allowAndName", "downloadPath": DESCARGAS, "eventsEnabled": True})
        slots = [{"pg": ctx.new_page(), "t": None} for _ in range(a.pestanas)]
        fallos_seguidos = 0
        try:
            while pend or any(s["t"] for s in slots):
                for s in slots:
                    if s["t"] is None and pend:
                        t = pend.pop(0)
                        try:
                            s["antes"] = enviar(s["pg"], t); s["t"] = t; s["t0"] = time.time()
                            marcar(t, estado="ENVIADA", intentos=t["intentos"] + 1, enviada=ahora())
                            print(f"[enviada] {t['id']} ({t['ratio']})", flush=True)
                        except Exception as e:
                            marcar(t, estado="ERROR", error=f"envio: {str(e)[:150]}"); print(f"[error envio] {t['id']}: {str(e)[:120]}", flush=True)
                            fallos_seguidos += 1
                    elif s["t"] is not None:
                        t = s["t"]
                        try: r = revisar(s["pg"], s["antes"])
                        except Exception as e: r = f"revision: {e}"
                        if isinstance(r, bytes):
                            marcar(t, estado="DESCARGADA", segundos=round(time.time() - s["t0"]), chat=s["pg"].url.split("?")[0]); entrada.put((t, r)); s["t"] = None; fallos_seguidos = 0
                            print(f"[lista] {t['id']} en {round(time.time() - s['t0'])} s", flush=True)
                        elif isinstance(r, str) or time.time() - s["t0"] > a.timeout:
                            motivo = r if isinstance(r, str) else "tiempo agotado"
                            marcar(t, estado="ERROR", error=motivo); s["t"] = None; fallos_seguidos += 1
                            print(f"[error] {t['id']}: {motivo[:120]}", flush=True)
                if fallos_seguidos >= 3:
                    print("PARADA: 3 fallos seguidos (posible límite diario de Gemini o cambio de la web).", flush=True); break
                time.sleep(3)
        finally:
            entrada.put(None); hilo.join(timeout=60)
            for s in slots:
                try: s["pg"].close()
                except Exception: pass
    cmd_estado(a)

def cmd_estado(a):
    _, fcola, _ = rutas(a.proyecto); c = leer(fcola); cnt = {}
    for t in c["trabajos"]: cnt[t["estado"]] = cnt.get(t["estado"], 0) + 1
    print("estado:", cnt)
    for t in c["trabajos"]:
        if t["estado"] == "ERROR": print("  ERROR", t["id"], "-", t.get("error", "")[:100])
        if t.get("ratio_ok") is False: print("  RATIO", t["id"], t.get("ancho"), "x", t.get("alto"), "esperado", t["ratio"])

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("cola"); c.add_argument("--proyecto", required=True); c.add_argument("--referencia"); c.add_argument("--hojas"); c.add_argument("--celdas"); c.add_argument("--rehacer", action="store_true"); c.add_argument("--excluir", help="IDs a omitir, p. ej. BOARD_CHAR_01_C01")
    e = sp.add_parser("ejecutar"); e.add_argument("--proyecto", required=True); e.add_argument("--pestanas", type=int, default=2); e.add_argument("--max", type=int); e.add_argument("--timeout", type=int, default=300); e.add_argument("--cuenta", type=int, default=0, help="cuenta de Google en Gemini: 0 la primera, 1 la segunda…")
    s = sp.add_parser("estado"); s.add_argument("--proyecto", required=True)
    a = ap.parse_args(); {"cola": cmd_cola, "ejecutar": cmd_ejecutar, "estado": cmd_estado}[a.cmd](a)
